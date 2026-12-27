"""
PS5 Manager Core Module

This module provides shared functionality for both desktop and Android versions.
All core logic is UI-agnostic and can be imported by any frontend.
"""

from .config import config, Config
from .network import port_scanner, payload_sender, PortScanner, PayloadSender, PORTS_SETUP, get_port_info
from .github import github_api, asset_downloader, GitHubAPI, AssetDownloader
from .repos import repos_manager, ReposManager, Component
from .utils import (
    safe_unzip, verify_sha256, get_file_hash, format_file_size,
    ensure_directory, read_json, write_json, sanitize_filename,
    get_file_info, merge_dicts, ProgressTracker
)
from .discovery import scene_discovery, SceneDiscovery, ToolScore

__version__ = "2.0.0"
__all__ = [
    # Configuration
    "config", "Config",

    # Network
    "port_scanner", "payload_sender", "PortScanner", "PayloadSender",
    "PORTS_SETUP", "get_port_info",

    # GitHub
    "github_api", "asset_downloader", "GitHubAPI", "AssetDownloader",

    # Repositories
    "repos_manager", "ReposManager", "Component",

    # Utilities
    "safe_unzip", "verify_sha256", "get_file_hash", "format_file_size",
    "ensure_directory", "read_json", "write_json", "sanitize_filename",
    "get_file_info", "merge_dicts", "ProgressTracker",

    # Discovery
    "scene_discovery", "SceneDiscovery", "ToolScore"
]