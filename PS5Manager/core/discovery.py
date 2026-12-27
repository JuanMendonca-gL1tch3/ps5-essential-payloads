"""Scene discovery for PS5 Manager."""
import json
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from .github import github_api
from .config import config
from .utils import write_json

@dataclass
class ToolScore:
    """Scored tool with metadata."""
    repo: str
    name: str
    description: str
    stars: int
    last_updated: str
    forks: int
    matches: List[str]
    score: float
    category: str
    compatibility_notes: str = ""

class SceneDiscovery:
    """Handles discovering and scoring scene tools."""

    def __init__(self):
        self.cache_dir = Path(config.get_cache_path()) / "discovery"
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_file = self.cache_dir / "discovery.json"
        self.keywords = [
            "ps5", "14.xx", "14.00", "14.42", "jailbreak", "homebrew",
            "kstuff", "elfldr", "autoloader", "payload", "exploit",
            "kernel", "hen", "ftp", "transfer", "debug", "save",
            "emulator", "store", "blackbox", "app", "manager"
        ]
        self.category_keywords = {
            "Autoloaders": ["autoloader", "payload", "exploit", "jailbreak"],
            "Kernel/HEN": ["kernel", "hen", "elfldr", "kstuff"],
            "FTP/Transfer": ["ftp", "transfer", "upload", "download"],
            "Debug/Saves": ["debug", "save", "trainer", "cheat"],
            "Emulators": ["emulator", "retro", "mame", "cores"],
            "Stores/Managers": ["store", "manager", "blackbox", "app"]
        }

    def search_scene_tools(self, query: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Search for scene tools on GitHub."""
        if query:
            search_query = query
        else:
            # Default search for PS5 jailbreak tools
            search_query = "ps5 jailbreak homebrew"

        try:
            # Search repositories
            results = github_api.search_repos(search_query, per_page=limit)
            repos = results.get("items", [])

            scored_tools = []
            for repo in repos:
                score = self._score_tool(repo)
                if score.score > 0:
                    scored_tools.append(score)

            # Sort by score
            scored_tools.sort(key=lambda x: x.score, reverse=True)

            # Convert to dict format for UI
            tools_data = []
            for tool in scored_tools:
                tools_data.append({
                    "repo": tool.repo,
                    "name": tool.name,
                    "description": tool.description,
                    "stars": tool.stars,
                    "last_updated": tool.last_updated,
                    "forks": tool.forks,
                    "matches": tool.matches,
                    "score": tool.score,
                    "category": tool.category,
                    "compatibility_notes": tool.compatibility_notes,
                    "url": f"https://github.com/{tool.repo}",
                    "approved": False,
                    "ignored": False
                })

            # Save to cache
            cache_data = {
                "query": search_query,
                "timestamp": datetime.now().isoformat(),
                "tools": tools_data
            }
            write_json(self.cache_file, cache_data)

            return tools_data

        except Exception as e:
            # Return cached results if available
            cached = self._load_cache()
            return cached.get("tools", [])

    def _score_tool(self, repo: Dict[str, Any]) -> ToolScore:
        """Score a repository based on various factors."""
        name = repo.get("name", "").lower()
        desc = repo.get("description", "").lower()
        full_name = repo.get("full_name", "")
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        updated = repo.get("updated_at", "")
        language = repo.get("language", "").lower()

        # Calculate base score
        score = 0.0

        # Keyword matching (0-50 points)
        matches = []
        for keyword in self.keywords:
            if keyword in name or keyword in desc or keyword in full_name:
                matches.append(keyword)
                score += 5

        # Category matching (0-30 points)
        category = "Unknown"
        for cat, keywords in self.category_keywords.items():
            if any(kw in name or kw in desc or kw in full_name for kw in keywords):
                category = cat
                score += 30
                break

        # Stars bonus (0-20 points)
        if stars >= 1000:
            score += 20
        elif stars >= 500:
            score += 15
        elif stars >= 100:
            score += 10
        elif stars >= 50:
            score += 5

        # Forks bonus (0-10 points)
        if forks >= 50:
            score += 10
        elif forks >= 20:
            score += 5
        elif forks >= 5:
            score += 2

        # Recent activity bonus (0-10 points)
        if updated:
            try:
                updated_date = datetime.fromisoformat(updated.replace("Z", "+00:00"))
                days_since_update = (datetime.now() - updated_date).days
                if days_since_update <= 30:
                    score += 10
                elif days_since_update <= 90:
                    score += 5
            except:
                pass

        # Language bonus (0-10 points)
        if language in ["c", "c++", "python", "rust"]:
            score += 5

        # Compatibility notes
        notes = self._check_compatibility(repo, matches)

        return ToolScore(
            repo=full_name,
            name=repo.get("name", ""),
            description=repo.get("description", ""),
            stars=stars,
            last_updated=updated,
            forks=forks,
            matches=matches,
            score=score,
            category=category,
            compatibility_notes=notes
        )

    def _check_compatibility(self, repo: Dict[str, Any], matches: List[str]) -> str:
        """Check compatibility with PS5 14.xx firmware."""
        notes = []

        # Check if it mentions specific firmware versions
        desc = repo.get("description", "").lower()
        name = repo.get("name", "").lower()

        if "14." in name or "14." in desc:
            if "14.00" in desc or "14.42" in desc:
                notes.append("Specifically mentions 14.xx firmware")
            else:
                notes.append("Mentions version 14.x")

        # Check for common PS5-related terms
        if "ps5" in name or "ps5" in desc:
            notes.append("Targets PS5 platform")

        # Check if it's a fork (might be less stable)
        if repo.get("fork", False):
            notes.append("This is a fork - verify stability")

        # Check for recent issues
        if "deprecated" in desc or "abandoned" in desc:
            notes.append("May be deprecated - check latest status")

        return "; ".join(notes) if notes else "No specific compatibility info"

    def _load_cache(self) -> Dict[str, Any]:
        """Load discovery cache."""
        try:
            with open(self.cache_file, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {"query": "", "timestamp": "", "tools": []}

    def get_cached_tools(self) -> List[Dict[str, Any]]:
        """Get cached discovery results."""
        cached = self._load_cache()
        return cached.get("tools", [])

    def approve_tool(self, repo: str) -> bool:
        """Approve a tool for inclusion in repos.json."""
        tools = self.get_cached_tools()
        for tool in tools:
            if tool["repo"] == repo:
                tool["approved"] = True
                # Save updated cache
                cache_data = self._load_cache()
                cache_data["tools"] = tools
                write_json(self.cache_file, cache_data)
                return True
        return False

    def ignore_tool(self, repo: str) -> bool:
        """Ignore a tool (won't show in future searches)."""
        tools = self.get_cached_tools()
        for tool in tools:
            if tool["repo"] == repo:
                tool["ignored"] = True
                # Save updated cache
                cache_data = self._load_cache()
                cache_data["tools"] = tools
                write_json(self.cache_file, cache_data)
                return True
        return False

    def get_approved_tools(self) -> List[Dict[str, Any]]:
        """Get all approved tools."""
        tools = self.get_cached_tools()
        return [tool for tool in tools if tool.get("approved", False)]

    def get_ignored_tools(self) -> List[Dict[str, Any]]:
        """Get all ignored tools."""
        tools = self.get_cached_tools()
        return [tool for tool in tools if tool.get("ignored", False)]

    def get_pending_tools(self) -> List[Dict[str, Any]]:
        """Get tools awaiting approval."""
        tools = self.get_cached_tools()
        return [tool for tool in tools if not tool.get("approved", False) and not tool.get("ignored", False)]

# Global instance
scene_discovery = SceneDiscovery()