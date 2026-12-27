"""Configuration management for PS5 Manager."""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

PASTA = Path(__file__).resolve().parent.parent
ARQ_CONFIG = PASTA / "config.json"

class Config:
    """Manages PS5 Manager configuration."""

    def __init__(self):
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        """Load configuration from file or return defaults."""
        try:
            with open(ARQ_CONFIG, encoding="utf-8-sig") as f:
                return json.load(f)
        except (OSError, ValueError):
            # Default configuration
            return {
                "ip": "192.168.0.17",
                "firmware": "14.00",
                "github_token": None,
                "repos_path": str(PASTA / "repos.json"),
                "cache_path": str(PASTA / "cache"),
                "payloads_path": str(PASTA / "payloads"),
                "first_boot": True
            }

    def save(self) -> None:
        """Save configuration to file."""
        try:
            with open(ARQ_CONFIG, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass  # Read-only filesystem: continue without saving

    def get_ip(self) -> str:
        """Get PS5 IP address."""
        return self.data.get("ip", "192.168.0.17")

    def set_ip(self, ip: str) -> None:
        """Set PS5 IP address."""
        self.data["ip"] = ip.strip()
        self.save()

    def get_firmware(self) -> str:
        """Get PS5 firmware version."""
        return self.data.get("firmware", "14.00")

    def set_firmware(self, firmware: str) -> None:
        """Set PS5 firmware version."""
        self.data["firmware"] = firmware.strip()
        self.save()

    def get_github_token(self) -> Optional[str]:
        """Get GitHub token for API access."""
        return self.data.get("github_token")

    def set_github_token(self, token: str) -> None:
        """Set GitHub token."""
        self.data["github_token"] = token.strip() if token.strip() else None
        self.save()

    def get_repos_path(self) -> str:
        """Get path to repos.json file."""
        return self.data.get("repos_path", str(PASTA / "repos.json"))

    def get_cache_path(self) -> str:
        """Get cache directory path."""
        return self.data.get("cache_path", str(PASTA / "cache"))

    def get_payloads_path(self) -> str:
        """Get payloads directory path."""
        return self.data.get("payloads_path", str(PASTA / "payloads"))

    def is_first_boot(self) -> bool:
        """Check if this is the first boot."""
        return self.data.get("first_boot", True)

    def set_first_boot(self, first_boot: bool) -> None:
        """Set first boot flag."""
        self.data["first_boot"] = first_boot
        self.save()

    def get_fw_range(self) -> tuple:
        """Get firmware version range (min, max)."""
        return ("14.00", "14.42")

    def is_fw_compatible(self, fw: str) -> bool:
        """Check if firmware is within supported range."""
        try:
            min_fw, max_fw = self.get_fw_range()
            fw_num = tuple(map(int, fw.split(".")))
            min_num = tuple(map(int, min_fw.split(".")))
            max_num = tuple(map(int, max_fw.split(".")))
            return min_num <= fw_num <= max_num
        except (ValueError, AttributeError):
            return False

# Global config instance
config = Config()