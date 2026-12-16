
"""
Jaksor - Temporary File Cleanup

Provides safe creation and removal of temporary files.
"""

import os
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
TEMP_DIR = PROJECT_ROOT / "temp"


def initialize_temp_dir() -> Path:
    """Create and return Jaksor's temporary directory."""
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    return TEMP_DIR.resolve()


def create_temp_file(suffix: str = "") -> Path:
    """
    Create an empty temporary file inside Jaksor's temp directory.

    Returns:
        Path: Absolute path of the created file.
    """
    temp_dir = initialize_temp_dir()

    file_descriptor, file_path = tempfile.mkstemp(
        suffix=suffix,
        dir=temp_dir,
    )

    # Close the descriptor; the caller can open the file normally.
    os.close(file_descriptor)

    return Path(file_path)


def delete_temp_file(file_path: Path) -> bool:
    """
    Delete a file only if it is inside Jaksor's temp directory.

    Returns:
        bool: True if deleted, False if the file did not exist.
    """
    temp_dir = initialize_temp_dir()
    target = Path(file_path).resolve()

    if target == temp_dir:
        raise ValueError("Cannot delete the temporary directory itself.")
    
    try:
        target.relative_to(temp_dir)
    except ValueError:
        raise ValueError("Cannot delete files outside Jaksor's temp directory.")

    if not target.is_file():
        return False

    target.unlink()
    return True
