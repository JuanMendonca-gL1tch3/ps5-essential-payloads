"""Utility functions for PS5 Manager."""
import hashlib
import json
import os
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

def safe_unzip(zip_path: Union[str, Path], dest_dir: Union[str, Path]) -> bool:
    """
    Extract ZIP file with zip-slip protection.

    Args:
        zip_path: Path to ZIP file
        dest_dir: Destination directory

    Returns:
        bool: True if extraction succeeded, False otherwise
    """
    try:
        dest_dir = Path(dest_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            for member in zip_ref.infolist():
                # Skip directories
                if member.filename.endswith('/'):
                    continue

                # Extract relative path
                relative_path = Path(member.filename)

                # Check for zip-slip vulnerability
                if '..' in relative_path.parts:
                    return False

                # Construct full path
                full_path = dest_dir / relative_path

                # Ensure parent directory exists
                full_path.parent.mkdir(parents=True, exist_ok=True)

                # Extract file
                zip_ref.extract(member, dest_dir)

        return True

    except (zipfile.BadZipFile, OSError):
        return False

def verify_sha256(file_path: Union[str, Path], expected_hash: str) -> bool:
    """
    Verify SHA256 hash of a file.

    Args:
        file_path: Path to file
        expected_hash: Expected SHA256 hash (hex string)

    Returns:
        bool: True if hash matches, False otherwise
    """
    try:
        sha256_hash = hashlib.sha256()

        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)

        return sha256_hash.hexdigest().lower() == expected_hash.lower()

    except OSError:
        return False

def get_file_hash(file_path: Union[str, Path]) -> Optional[str]:
    """
    Calculate SHA256 hash of a file.

    Args:
        file_path: Path to file

    Returns:
        str: SHA256 hash or None if file doesn't exist
    """
    try:
        sha256_hash = hashlib.sha256()

        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)

        return sha256_hash.hexdigest()

    except OSError:
        return None

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        str: Formatted size (e.g., "1.2 MB")
    """
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size = float(size_bytes)

    while size >= 1024.0 and i < len(size_names) - 1:
        size /= 1024.0
        i += 1

    return f"{size:.1f} {size_names[i]}"

def ensure_directory(path: Union[str, Path]) -> bool:
    """
    Ensure directory exists, create if necessary.

    Args:
        path: Directory path

    Returns:
        bool: True if directory exists or was created, False otherwise
    """
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return True
    except OSError:
        return False

def read_json(file_path: Union[str, Path], default: Any = None) -> Any:
    """
    Read JSON file with error handling.

    Args:
        file_path: Path to JSON file
        default: Default value if file doesn't exist or is invalid

    Returns:
        Parsed JSON data or default value
    """
    try:
        with open(file_path, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default

def write_json(file_path: Union[str, Path], data: Any, indent: int = 2) -> bool:
    """
    Write JSON file with error handling.

    Args:
        file_path: Path to JSON file
        data: Data to write
        indent: JSON indentation

    Returns:
        bool: True if write succeeded, False otherwise
    """
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
        return True
    except OSError:
        return False

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for filesystem compatibility.

    Args:
        filename: Original filename

    Returns:
        str: Sanitized filename
    """
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    # Remove leading/trailing whitespace and dots
    filename = filename.strip('. ')

    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext

    return filename

def get_file_info(file_path: Union[str, Path]) -> Dict[str, Union[str, int, bool]]:
    """
    Get file information.

    Args:
        file_path: Path to file

    Returns:
        Dict with file info: name, size, extension, exists
    """
    path = Path(file_path)
    return {
        "name": path.name,
        "size": path.stat().st_size if path.exists() else 0,
        "extension": path.suffix.lower(),
        "exists": path.exists(),
        "is_file": path.is_file(),
        "is_dir": path.is_dir()
    }

def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    Recursively merge two dictionaries.

    Args:
        dict1: First dictionary
        dict2: Second dictionary (values override dict1)

    Returns:
        Merged dictionary
    """
    result = dict1.copy()

    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value

    return result

class ProgressTracker:
    """Simple progress tracker for long operations."""

    def __init__(self, total: int = 0):
        self.total = total
        self.current = 0
        self.callbacks = []

    def add_callback(self, callback):
        """Add progress callback."""
        self.callbacks.append(callback)

    def update(self, increment: int = 1):
        """Update progress."""
        self.current = min(self.current + increment, self.total)
        self._notify_callbacks()

    def set_total(self, total: int):
        """Set total value."""
        self.total = total
        self._notify_callbacks()

    def get_progress(self) -> float:
        """Get progress percentage."""
        if self.total == 0:
            return 0.0
        return (self.current / self.total) * 100

    def _notify_callbacks(self):
        """Notify all callbacks."""
        progress = self.get_progress()
        for callback in self.callbacks:
            try:
                callback(progress)
            except Exception:
                pass  # Ignore callback errors