"""Repository management for PS5 Manager."""
import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any
from pathlib import Path
from .config import config

@dataclass
class Component:
    """Represents a component with upstream and forks."""
    id: str
    upstream: str
    category: str
    role: str
    fw_support: List[str]
    ports: List[int]
    preferred_assets: List[str]
    enabled_in_autoload: bool
    forks: List[Dict[str, Any]]
    description: str = ""
    last_updated: Optional[str] = None

class ReposManager:
    """Manages components and their repositories."""

    def __init__(self):
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        """Load repositories from file or create default base stack."""
        repos_path = Path(config.get_repos_path())

        # Try to load existing repos.json
        try:
            with open(repos_path, encoding="utf-8-sig") as f:
                data = json.load(f)

            # Check if it's the old format (simple list)
            if isinstance(data, list):
                # Migrate to new format
                return self._migrate_from_list(data)
            return data
        except (OSError, ValueError):
            # Create default base stack
            return self._create_default_stack()

    def _migrate_from_list(self, old_list: List[Dict]) -> Dict[str, Any]:
        """Migrate from old list format to new component format."""
        components = {}

        # Map old categories to new roles
        category_to_role = {
            "01. Base Exploit": "Base Exploit",
            "01. Exploit Base": "Base Exploit",
            "02. PS5 Autoload": "Autoloader",
            "02. Autoload PS5": "Autoloader",
            "03. Payload Sob Demanda": "On-Demand",
            "03. On-Demand": "On-Demand",
            "04. App (/data/homebrew)": "Homebrew App",
            "04. Homebrew App": "Homebrew App",
            "05. Ferramenta de PC": "PC Tool"
        }

        for item in old_list:
            # Create component from old item
            component = Component(
                id=f"legacy_{item['repo'].replace('/', '_')}",
                upstream=item['repo'],
                category=item.get('categoria', 'Imported'),
                role=category_to_role.get(item.get('categoria'), 'Unknown'),
                fw_support=["14.00", "14.42"],  # Default range
                ports=[],  # Will be determined by category
                preferred_assets=[".elf", ".bin", ".zip"],
                enabled_in_autoload=True,
                forks=[],
                description=f"Migrated from {item['repo']}"
            )

            # Set ports based on category
            if "Autoload" in component.role:
                component.ports = [9021, 9120, 19113]
            elif "Debug" in component.role or "Cheats" in item.get('nome', ''):
                component.ports = [2812]
            elif "FTP" in item.get('nome', ''):
                component.ports = [2121]
            elif "Save" in item.get('nome', ''):
                component.ports = [9024]

            components[component.id] = asdict(component)

        return {"components": components}

    def _create_default_stack(self) -> Dict[str, Any]:
        """Create the default curated base stack."""
        components = {}

        # Default base stack with upstream and forks
        base_stack = [
            {
                "id": "elnino_autoloader",
                "upstream": "unknown/elnino",  # Will be updated when discovered
                "category": "Autoloader",
                "role": "Fast Jailbreak Autoload",
                "fw_support": ["14.00", "14.42"],
                "ports": [9021],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [],
                "description": "Fast jailbreak autoloader for 14.xx"
            },
            {
                "id": "nanodns",
                "upstream": "drakmor/nanoDNS",
                "category": "Autoloader",
                "role": "Sony DNS Block",
                "fw_support": ["14.00", "14.42"],
                "ports": [8084],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [],
                "description": "Blocks Sony servers to prevent updates"
            },
            {
                "id": "kstuff",
                "upstream": "ps5-payload-dev/kstuff",
                "category": "Kernel/HEN",
                "role": "Kernel Extension Framework",
                "fw_support": ["14.00", "14.42"],
                "ports": [9021],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [],
                "description": "Kernel extension framework for 14.xx"
            },
            {
                "id": "shadowmount_plus",
                "upstream": "drakmor/shadowMountPlus",
                "category": "File System",
                "role": "Mount Utility",
                "fw_support": ["14.00", "14.42"],
                "ports": [9021],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [],
                "description": "Advanced mount utility for PS5"
            },
            {
                "id": "nexhen",
                "upstream": "ReSo72/nexHEN",
                "category": "Kernel/HEN",
                "role": "XOM Fix 14.x",
                "fw_support": ["14.00", "14.42"],
                "ports": [9021],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [{
                    "repo": "ItsJokerZz/nexHEN",
                    "name": "nexHEN Official",
                    "description": "Official nexHEN repository"
                }],
                "description": "XOM fix for 14.xx firmware"
            },
            {
                "id": "ftpsrv",
                "upstream": "ps5-payload-dev/ftpsrv",
                "category": "Transfer",
                "role": "FTP Server",
                "fw_support": ["14.00", "14.42"],
                "ports": [2121],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [],
                "description": "FTP server for file transfers"
            },
            {
                "id": "ps5debug_ng",
                "upstream": "Pharaoh2k/ps5debug-NG",
                "category": "Debug",
                "role": "Cheats/Trainers",
                "fw_support": ["14.00", "14.42"],
                "ports": [2812],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": False,
                "forks": [],
                "description": "Advanced debugging and trainer framework"
            },
            {
                "id": "garlic_save_tool",
                "upstream": "unknown/garlic-save-tool",  # Will be updated
                "category": "Save Tool",
                "role": "Save Management",
                "fw_support": ["14.00", "14.42"],
                "ports": [9024],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": False,
                "forks": [],
                "description": "Advanced save management tool"
            },
            {
                "id": "ps5upload",
                "upstream": "phantomptr/ps5upload",
                "category": "Transfer",
                "role": "File Transfer",
                "fw_support": ["14.00", "14.42"],
                "ports": [9021, 9120, 19113],
                "preferred_assets": [".elf"],
                "enabled_in_autoload": True,
                "forks": [],
                "description": "File transfer utility with web interface"
            }
        ]

        # Convert to dict with string keys for JSON serialization
        for comp in base_stack:
            components[comp["id"]] = comp

        return {"components": components}

    def save(self) -> None:
        """Save repositories to file."""
        try:
            repos_path = Path(config.get_repos_path())
            with open(repos_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass  # Read-only filesystem

    def get_components(self) -> List[Dict]:
        """Get all components."""
        return list(self.data.get("components", {}).values())

    def get_component(self, comp_id: str) -> Optional[Dict]:
        """Get a specific component by ID."""
        return self.data.get("components", {}).get(comp_id)

    def add_fork(self, comp_id: str, fork_repo: str, fork_name: str = "", description: str = "") -> bool:
        """Add a fork to a component."""
        component = self.get_component(comp_id)
        if not component:
            return False

        fork = {
            "repo": fork_repo,
            "name": fork_name or fork_repo.split("/")[-1],
            "description": description,
            "added_at": json.dumps({"timestamp": "now"})  # Will be replaced with real timestamp
        }

        # Check if fork already exists
        for existing_fork in component["forks"]:
            if existing_fork["repo"] == fork_repo:
                return False

        component["forks"].append(fork)
        self.save()
        return True

    def update_originals_forks(self) -> Dict[str, Any]:
        """Check for updates on originals and forks."""
        results = {"updated": [], "failed": [], "skipped": []}

        # This would implement GitHub API calls to check for updates
        # For now, return placeholder
        return results

    def search_components(self, query: str) -> List[Dict]:
        """Search components by name, category, or role."""
        query = query.lower()
        results = []

        for comp in self.get_components():
            if (query in comp.get("name", "").lower() or
                query in comp.get("category", "").lower() or
                query in comp.get("role", "").lower() or
                query in comp.get("description", "").lower()):
                results.append(comp)

        return results

    def get_enabled_autoload(self) -> List[Dict]:
        """Get all components enabled for autoload."""
        return [comp for comp in self.get_components() if comp.get("enabled_in_autoload", False)]

# Global repos manager instance
repos_manager = ReposManager()