"""GitHub API client for PS5 Manager."""
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import threading
from .config import config

class GitHubAPI:
    """GitHub API client with rate limiting and caching."""

    def __init__(self):
        self.token = config.get_github_token()
        self.headers = {
            "User-Agent": "PS5-Manager-UI",
            "Accept": "application/vnd.github+json"
        }
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"

        # Rate limiting
        self.rate_limit_remaining = 60
        self.rate_limit_reset = datetime.now()
        self.lock = threading.Lock()

        # Cache
        self.cache_dir = Path(config.get_cache_path()) / "github"
        self.cache_dir.mkdir(exist_ok=True)
        self.cache = {}
        self._load_cache()

    def _load_cache(self) -> None:
        """Load cache from disk."""
        cache_file = self.cache_dir / "api_cache.json"
        try:
            with open(cache_file, encoding="utf-8") as f:
                self.cache = json.load(f)
        except (OSError, ValueError):
            self.cache = {}

    def _save_cache(self) -> None:
        """Save cache to disk."""
        cache_file = self.cache_dir / "api_cache.json"
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def _make_request(self, url: str, timeout: float = 8.0) -> Dict[str, Any]:
        """Make a GitHub API request with rate limiting."""
        with self.lock:
            # Check rate limit
            if datetime.now() < self.rate_limit_reset:
                time.sleep((self.rate_limit_reset - datetime.now()).total_seconds())

            req = Request(url, headers=self.headers)

        try:
            with urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))

                # Update rate limit info from headers
                with self.lock:
                    remaining = resp.headers.get("X-RateLimit-Remaining")
                    reset = resp.headers.get("X-RateLimit-Reset")
                    if remaining:
                        self.rate_limit_remaining = int(remaining)
                    if reset:
                        self.rate_limit_reset = datetime.fromtimestamp(int(reset))

                return data

        except HTTPError as e:
            if e.code == 403:
                # Rate limit exceeded
                retry_after = e.headers.get("Retry-After", 60)
                time.sleep(int(retry_after))
                return self._make_request(url, timeout)
            elif e.code == 404:
                return {}
            raise
        except URLError as e:
            raise Exception(f"Network error: {str(e)}")

    def get_repo(self, repo: str) -> Dict[str, Any]:
        """Get repository information."""
        cache_key = f"repo:{repo}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        url = f"https://api.github.com/repos/{repo}"
        data = self._make_request(url)

        if data:
            self.cache[cache_key] = data
            self._save_cache()

        return data

    def get_releases(self, repo: str, per_page: int = 1) -> List[Dict[str, Any]]:
        """Get releases for a repository."""
        cache_key = f"releases:{repo}:{per_page}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        url = f"https://api.github.com/repos/{repo}/releases?per_page={per_page}"
        data = self._make_request(url)

        if data:
            self.cache[cache_key] = data
            self._save_cache()

        return data

    def get_latest_release(self, repo: str) -> Optional[Dict[str, Any]]:
        """Get the latest release for a repository."""
        releases = self.get_releases(repo, per_page=1)
        return releases[0] if releases else None

    def get_assets(self, repo: str, release_id: str) -> List[Dict[str, Any]]:
        """Get assets for a specific release."""
        cache_key = f"assets:{repo}:{release_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        url = f"https://api.github.com/repos/{repo}/releases/{release_id}/assets"
        data = self._make_request(url)

        if data:
            self.cache[cache_key] = data
            self._save_cache()

        return data or []

    def search_repos(self, query: str, sort: str = "stars", order: str = "desc", per_page: int = 10) -> Dict[str, Any]:
        """Search repositories."""
        cache_key = f"search:{query}:{sort}:{order}:{per_page}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        url = f"https://api.github.com/search/repositories?q={query}&sort={sort}&order={order}&per_page={per_page}"
        data = self._make_request(url)

        if data:
            self.cache[cache_key] = data
            self._save_cache()

        return data or {}

    def download_asset(self, asset_url: str, dest_path: str) -> bool:
        """Download an asset file."""
        try:
            req = Request(asset_url, headers=self.headers)
            with urlopen(req, timeout=30) as resp:
                content = resp.read()

            with open(dest_path, "wb") as f:
                f.write(content)

            return True
        except Exception:
            return False

    def get_rate_limit_info(self) -> Dict[str, Any]:
        """Get current rate limit information."""
        return {
            "remaining": self.rate_limit_remaining,
            "reset": self.rate_limit_reset.isoformat(),
            "token": bool(self.token)
        }

class AssetDownloader:
    """Handles downloading assets from GitHub releases."""

    def __init__(self, github_api: GitHubAPI):
        self.github = github_api

    def download_latest_asset(self, repo: str, dest_dir: str,
                            preferred_extensions: List[str] = [".elf", ".bin", ".zip"]) -> Optional[str]:
        """Download the latest asset with preferred extension."""
        try:
            release = self.github.get_latest_release(repo)
            if not release:
                return None

            assets = release.get("assets", [])

            # Find preferred asset
            for ext in preferred_extensions:
                for asset in assets:
                    if asset["name"].lower().endswith(ext):
                        return self._download_asset(asset, dest_dir, release)

            # Fallback to any asset
            for asset in assets:
                if asset["name"].lower().endswith(tuple(preferred_extensions)):
                    return self._download_asset(asset, dest_dir, release)

            return None

        except Exception:
            return None

    def _download_asset(self, asset: Dict[str, Any], dest_dir: str, release: Dict[str, Any]) -> Optional[str]:
        """Download a specific asset."""
        try:
            # Create destination directory
            tag = release["tag_name"].replace("/", "_")
            repo_safe = repo.replace("/", "_")
            dest_path = Path(dest_dir) / repo_safe / tag / asset["name"]
            dest_path.parent.mkdir(parents=True, exist_ok=True)

            # Download file
            if self.github.download_asset(asset["browser_download_url"], str(dest_path)):
                return str(dest_path)

            return None

        except Exception:
            return None

# Global instances
github_api = GitHubAPI()
asset_downloader = AssetDownloader(github_api)