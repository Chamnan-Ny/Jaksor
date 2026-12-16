
from pathlib import Path

import pytest

from src.jaksor.utils.cleanup import (
    initialize_temp_dir,
    create_temp_file,
    delete_temp_file,
)


def test_initialize_temp_dir():
    temp_dir = initialize_temp_dir()

    assert temp_dir.exists()
    assert temp_dir.is_dir()


def test_create_temp_file():
    file_path = create_temp_file(".txt")

    try:
        assert file_path.exists()
        assert file_path.is_file()
        assert file_path.suffix == ".txt"
    finally:
        delete_temp_file(file_path)


def test_delete_temp_file():
    file_path = create_temp_file(".txt")

    assert delete_temp_file(file_path)
    assert not file_path.exists()


def test_delete_missing_file():
    file_path = create_temp_file(".txt")
    delete_temp_file(file_path)

    assert delete_temp_file(file_path) is False


def test_reject_file_outside_temp_directory(tmp_path):
    outside_file = tmp_path / "important.txt"
    outside_file.write_text("Do not delete")

    with pytest.raises(ValueError):
        delete_temp_file(outside_file)

    assert outside_file.exists()

def test_reject_temp_directory():
    temp_dir = initialize_temp_dir()

    with pytest.raises(ValueError):
        delete_temp_file(temp_dir)

    assert temp_dir.exists()
