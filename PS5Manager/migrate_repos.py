#!/usr/bin/env python
"""Migration script for PS5 Manager repos.json format."""

import sys
import os
import json
from pathlib import Path

# Ensure we can import the core modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from core.repos import repos_manager

def main():
    PASTA = Path(os.path.dirname(os.path.abspath(__file__)))
    repos_path = PASTA / "repos.json"

    print(f"Checking repos.json at: {repos_path}")

    # Load current data
    with open(repos_path, encoding="utf-8-sig") as f:
        current_data = json.load(f)

    # Check if it's old format (simple list)
    if isinstance(current_data, list):
        print("Detected OLD format (simple list). Migrating...")
        migrated = repos_manager._migrate_from_list(current_data)
        # Replace with new structure
        new_data = {"components": migrated}
        with open(repos_path, "w", encoding="utf-8") as f:
            json.dump(new_data, f, ensure_ascii=False, indent=2)
        print(f"Migration complete! Converted {len(migrated)} legacy repos.")
    else:
        # Verify new format has expected structure
        comps = current_data.get("components", {})
        print(f"New format already present with {len(comps)} components.")

        # Check first component structure
        first_id = list(comps.keys())[0] if comps else None
        if first_id:
            first = comps[first_id]
            required = ["id", "upstream", "category", "role", "fw_support", "ports",
                       "preferred_assets", "enabled_in_autoload", "forks"]
            missing = [k for k in required if k not in first]
            if missing:
                print(f"WARNING: Component missing keys: {missing}")
            else:
                print("Component structure validated OK.")

        # Verify config.json
        config_path = PASTA / "config.json"
        with open(config_path, encoding="utf-8-sig") as f:
            config_data = json.load(f)

        print(f"\nConfig: firmware={config_data.get('firmware')}, ip={config_data.get('ip')}")
        if config_data.get("first_boot"):
            print("Note: first_boot is True - firmware wizard will appear on next launch")

    # Save repos manager state
    repos_manager.save()
    print("\nMigration script completed successfully.")

if __name__ == "__main__":
    main()
