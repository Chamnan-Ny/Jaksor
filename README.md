# Jaksor 🔐

**A Python-based file encryption system integrated with a Telegram bot.**

## 📖 About the Project

Jaksor is a file encryption system designed to help users protect their files using a master password.

The system uses **Argon2id** to generate a secure encryption key from the user's password and **AES-256-GCM** to encrypt files and protect their integrity.

Users can interact with Jaksor through Telegram to submit files for encryption and receive the encrypted files.

This project demonstrates the practical use of modern cryptographic algorithms, secure file handling, and Python programming.

## 🎯 Project Objectives

- Protect files using modern encryption techniques.
- Use password-based key derivation with Argon2id.
- Encrypt files using AES-256-GCM.
- Integrate file encryption with a Telegram bot.
- Demonstrate practical applications of cryptography.

## ✨ Features

- **Password-Based Security:** Uses a master password to derive an encryption key.
- **Argon2id:** Helps protect against password-guessing attacks.
- **AES-256-GCM:** Provides file confidentiality and integrity protection.
- **Telegram Integration:** Allows users to interact with the system through a Telegram bot.
- **Encrypted File Output:** Produces encrypted files that require the correct password for decryption.

*Features will be updated as development progresses.*

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Telegram Bot API | User interaction |
| Argon2id | Password-based key derivation |
| AES-256-GCM | File encryption and integrity |
| `cryptography` | Cryptographic operations |
| `python-telegram-bot` | Telegram bot integration |
| `python-dotenv` | Environment configuration |
| `pytest` | Software testing |

## ⚙️ Project Structure

```text
Jaksor/
│
├── src/
│   └── jaksor/
│       ├── __init__.py
│       ├── bot.py
│       ├── config.py
│       │
│       ├── crypto/
│       │   ├── __init__.py
│       │   ├── kdf.py
│       │   ├── cipher.py
│       │   └── file_io.py
│       │
│       └── utils/
│           ├── __init__.py
│           └── cleanup.py
│
├── tests/
│   ├── __init__.py
│   ├── test_kdf.py
│   ├── test_cipher.py
│   └── test_file_io.py
│
├── temp/
│   └── .gitkeep
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Jaksor.git
cd Jaksor
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your Telegram bot token:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
```

Keep your real `.env` file private. Never upload your bot token to GitHub.

## 💻 Usage

The intended workflow is:

1. Start the Jaksor Telegram bot.
2. Send a file to the bot.
3. Provide the master password through the designated secure input method.
4. The system derives an encryption key using Argon2id.
5. The file is encrypted using AES-256-GCM.
6. Receive the encrypted file.

**Note:** Usage instructions and commands will be updated when the application is implemented.

## 🔐 Security

Jaksor is designed with the following security principles:

- Use a secure password-based key derivation function.
- Generate a random salt for each encryption operation.
- Use a unique random nonce for each AES-GCM encryption.
- Protect encrypted data against unauthorized modification.
- Avoid exposing passwords and secret keys in source code.
- Keep temporary files and sensitive configuration out of GitHub.

## 📚 Learning Objectives

This project helps demonstrate understanding of:

- Symmetric encryption
- Password-based key derivation
- Authenticated encryption
- Cryptographic salts and nonces
- Secure file handling
- Telegram bot integration
- Python software development

## ⚠️ Disclaimer

Jaksor is an educational cryptography project developed for academic purposes. It demonstrates file encryption and secure data handling concepts. It should not be considered a professionally audited file protection product.

## 👨‍💻 Project Information

**Project Name:** Jaksor  
**Category:** Cryptography / File Encryption  
**Language:** Python  
**Purpose:** Academic Project