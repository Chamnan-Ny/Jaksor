
"""
Jaksor - Telegram Bot

Initializes the Telegram bot and handles the /start command.
"""

import logging

from telegram.ext import MessageHandler, filters

from .utils.cleanup import create_temp_file, delete_temp_file

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from .config import Config, load_config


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

    # Check whether the user is authorized.
    if user.id not in config.allowed_user_ids:
        await message.reply_text(
            "Sorry, you are not authorized to use Jaksor."
        )
        logger.warning("Unauthorized user attempted to access the bot.")
        return

    await message.reply_text(
        "Welcome to Jaksor! 🔐\n\n"
        "Your file encryption assistant is ready."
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

    # Reject files larger than our configured limit.
    if document.file_size is not None and document.file_size > MAX_FILE_SIZE:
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

        logger.info("Document received from authorized user %s", user.id)

        await message.reply_text(
            "File received successfully! 📁\n"
            "It has been saved temporarily."
        )

    except Exception:
        logger.exception("Failed to receive document.")

        # Remove incomplete temporary files.
        delete_temp_file(temp_path)

        await message.reply_text(
            "Sorry, something went wrong while receiving your file."
        )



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

    # Register the /start command.
    application.add_handler(
        CommandHandler("start", start)
    )
    application.add_handler(
    MessageHandler(filters.Document.ALL, receive_document)
    )

    logger.info("Jaksor Telegram bot is starting...")

    # Start receiving Telegram updates.
    application.run_polling()


if __name__ == "__main__":
    main()

