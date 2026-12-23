
"""
Jaksor - Telegram Bot

Handles user authorization, file uploads,
encryption, decryption, and help commands.
"""

import logging
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .utils.cleanup import create_temp_file, delete_temp_file
from .config import Config, load_config
from .crypto.file_io import encrypt_file, decrypt_file


# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB
logger = logging.getLogger(__name__)


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Handle the /start command and check user authorization."""

    user = update.effective_user
    message = update.effective_message

    if user is None or message is None:
        return

    config: Config = context.application.bot_data["config"]

    if user.id not in config.allowed_user_ids:
        await message.reply_text(
            "Sorry, you are not authorized to use Jaksor."
        )
        logger.warning("Unauthorized user attempted to access the bot.")
        return

    await message.reply_text(
        "Welcome to Jaksor! \n\n"
        "Your file encryption assistant is ready.\n\n"
        "Use /help to see available commands and instructions."
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Display instructions for using Jaksor."""

    user = update.effective_user
    message = update.effective_message

    if user is None or message is None:
        return

    config: Config = context.application.bot_data["config"]

    if user.id not in config.allowed_user_ids:
        await message.reply_text(
            "Sorry, you are not authorized to use Jaksor."
        )
        return

    help_text = (
        " JAKSOR - FILE ENCRYPTION BOT\n\n"

        "Welcome! Jaksor helps you encrypt and decrypt "
        "files using modern cryptographic techniques.\n\n"

        "+ AVAILABLE COMMANDS\n"
        "/start - Start the bot\n"
        "/help - Display this help message\n"
        "/decrypt - Activate decryption mode\n\n"

        "+ HOW TO ENCRYPT A FILE\n"
        "1. Upload your file to the bot.\n"
        "2. Send your master password when prompted.\n"
        "3. Receive your encrypted .enc file.\n\n"

        " HOW TO DECRYPT A FILE\n"
        "1. Send /decrypt.\n"
        "2. Upload your encrypted .enc file.\n"
        "3. Send the correct master password.\n"
        "4. Receive your original file.\n\n"

        "*** IMPORTANT NOTES ***\n"
        "• Maximum file size: 20 MB.\n"
        "• Only authorized users can use this bot.\n"
        "• Keep your master password safe.\n"
        "• Telegram bot chats are not end-to-end encrypted.\n\n"

        " Security powered by Argon2id and AES-256-GCM."
    )

    await message.reply_text(help_text)


async def decrypt_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Start a file decryption session."""

    user = update.effective_user
    message = update.effective_message

    if user is None or message is None:
        return

    config: Config = context.application.bot_data["config"]

    if user.id not in config.allowed_user_ids:
        await message.reply_text(
            "Sorry, you are not authorized to use Jaksor."
        )
        return

    # Clear any previous encryption or decryption session.
    context.user_data.pop("pending_file", None)
    context.user_data.pop("original_filename", None)
    context.user_data.pop("operation", None)

    context.user_data["operation"] = "decrypt"

    await message.reply_text(
        "Decryption mode activated.\n\n"
        "Please upload the encrypted .enc file you want to decrypt."
    )


async def receive_document(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Receive and temporarily save a document from an authorized user."""

    user = update.effective_user
    message = update.effective_message

    if user is None or message is None or message.document is None:
        return

    config: Config = context.application.bot_data["config"]

    # Verify authorization for every uploaded document.
    if user.id not in config.allowed_user_ids:
        await message.reply_text(
            "Sorry, you are not authorized to upload files."
        )
        logger.warning("Unauthorized file upload attempt.")
        return

    document = message.document
    operation = context.user_data.get("operation", "encrypt")

    if operation == "decrypt":
        if (
            not document.file_name
            or not document.file_name.lower().endswith(".enc")
        ):
            await message.reply_text(
                "Please upload a valid encrypted .enc file."
            )
            return

    # Reject files larger than our configured limit.
    if (
        document.file_size is not None
        and document.file_size > MAX_FILE_SIZE
    ):
        await message.reply_text(
            "File is too large. The maximum size is 20 MB."
        )
        return

    # Create a uniquely named temporary file.
    temp_path = create_temp_file(".upload")

    try:
        telegram_file = await context.bot.get_file(document.file_id)

        await telegram_file.download_to_drive(
            custom_path=temp_path
        )

        # Remember the uploaded file and selected operation.
        context.user_data["pending_file"] = str(temp_path)
        context.user_data["original_filename"] = (
            document.file_name or "uploaded_file"
        )
        context.user_data["operation"] = operation

        logger.info(
            "Document received from authorized user %s",
            user.id,
        )

        if operation == "decrypt":
            await message.reply_text(
                "Encrypted file received successfully!\n\n"
                "Please send your master password to decrypt this file.\n\n"
                "Warning: Sending passwords through Telegram chat is not secure."
            )
        else:
            await message.reply_text(
                "File received successfully!\n\n"
                "Please send your master password to encrypt this file.\n\n"
                "Warning: Sending passwords through Telegram chat is not secure."
            )

    except Exception:
        logger.exception("Failed to receive document.")

        # Remove incomplete temporary files.
        delete_temp_file(temp_path)

        await message.reply_text(
            "Sorry, something went wrong while receiving your file."
        )


async def receive_password(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Encrypt or decrypt the pending upload using the user's password."""

    user = update.effective_user
    message = update.effective_message
    chat = update.effective_chat

    if not user or not message or not chat:
        return

    logger.info("Password handler triggered for user %s", user.id)

    config: Config = context.application.bot_data["config"]

    if user.id not in config.allowed_user_ids:
        await message.reply_text(
            "You are not authorized to use this bot."
        )
        return

    pending_file = context.user_data.get("pending_file")
    original_filename = context.user_data.get("original_filename")

    if not pending_file:
        await message.reply_text("Please upload a file first.")
        return

    password = message.text

    if not password:
        return

    # Best-effort deletion of the password message.
    try:
        await message.delete()
    except Exception:
        logger.warning("Could not delete the password message.")

    operation = context.user_data.get("operation", "encrypt")
    output_path = None

    try:
        if operation == "decrypt":
            output_path = create_temp_file(".decrypted")
            decrypt_file(pending_file, output_path, password)
        else:
            output_path = create_temp_file(".enc")
            encrypt_file(pending_file, output_path, password)

        safe_filename = Path(
            original_filename or "uploaded_file"
        ).name

        if operation == "decrypt":
            output_filename = safe_filename.removesuffix(".enc")
            caption = "Your file has been decrypted successfully."
        else:
            output_filename = f"{safe_filename}.enc"
            caption = "Your file has been encrypted successfully."

        with open(output_path, "rb") as output_file:
            await context.bot.send_document(
                chat_id=chat.id,
                document=output_file,
                filename=output_filename,
                caption=caption,
            )

    except Exception:
        logger.exception("File encryption or delivery failed.")

        await context.bot.send_message(
            chat_id=chat.id,
            text=(
                "Sorry, encryption or decryption failed. "
                "Please check your password and try again."
            ),
        )

    finally:
        # Remove temporary files and clear this user's session.
        delete_temp_file(Path(pending_file))

        if output_path:
            delete_temp_file(output_path)

        context.user_data.pop("pending_file", None)
        context.user_data.pop("original_filename", None)
        context.user_data.pop("operation", None)


def main() -> None:
    """Load configuration and start the Telegram bot."""

    try:
        config = load_config()
    except ValueError as error:
        logger.error("Configuration error: %s", error)
        return

    # Create the Telegram application.
    application = (
        Application.builder()
        .token(config.telegram_bot_token)
        .build()
    )

    # Make configuration available to handlers.
    application.bot_data["config"] = config

    # Register bot commands.
    application.add_handler(
        CommandHandler("start", start)
    )
    application.add_handler(
        CommandHandler("help", help_command)
    )
    application.add_handler(
        CommandHandler("decrypt", decrypt_command)
    )

    # Register document and text handlers.
    application.add_handler(
        MessageHandler(
            filters.Document.ALL,
            receive_document,
        )
    )
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            receive_password,
        )
    )

    logger.info("Jaksor Telegram bot is starting...")

    # Start receiving Telegram updates.
    application.run_polling()


if __name__ == "__main__":
    main()
