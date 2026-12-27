"""Repository and Component management UI."""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from core.repos import repos_manager
from core.github import github_api, asset_downloader
from core.config import config
import os

class RepoManagerUI:
    """UI for managing the curated base stack and forks."""

    def __init__(self, parent, status_callback=None):
        self.parent = parent
        self.status_callback = status_callback
        self.frame = ttk.Frame(parent)
        self._build_ui()

    def _build_ui(self):
        """Build the repository manager interface."""
        # Header / Toolbar
        toolbar = ttk.Frame(self.frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(toolbar, text="Update Originals & Forks", command=self._update_all_async).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="Add Custom Repo/Fork", command=self._add_repo_dialog).pack(side=tk.LEFT, padx=5)

        # Main view - Treeview for components
        self.tree = ttk.Treeview(self.frame, columns=("role", "upstream", "fw", "autoload"), show="headings")
        self.tree.heading("role", text="Role / Function")
        self.tree.heading("upstream", text="Main Repository (Original)")
        self.tree.heading("fw", text="FW Support")
        self.tree.heading("autoload", text="Autoload")

        self.tree.column("role", width=150)
        self.tree.column("upstream", width=250)
        self.tree.column("fw", width=100, anchor=tk.CENTER)
        self.tree.column("autoload", width=80, anchor=tk.CENTER)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Scrollbar
        sb = ttk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        # Detail panel for forks
        self.forks_frame = ttk.LabelFrame(self.frame, text="Forks / Alternative Releases", padding="10")
        self.forks_frame.pack(fill=tk.X, pady=(10, 0))

        self.forks_list = tk.Listbox(self.forks_frame, height=4)
        self.forks_list.pack(fill=tk.X)

        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self._refresh_table()

    def _refresh_table(self):
        """Refresh the component table."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for comp in repos_manager.get_components():
            autoload = "Yes" if comp.get("enabled_in_autoload") else "No"
            fw = "-".join(comp.get("fw_support", [])) if isinstance(comp.get("fw_support"), list) else comp.get("fw_support", "Any")

            self.tree.insert("", tk.END, iid=comp["id"], values=(
                comp.get("role", "Tool"),
                comp.get("upstream", "Unknown"),
                fw,
                autoload
            ))

    def _on_select(self, event):
        """Handle component selection to show forks."""
        selected = self.tree.selection()
        if not selected:
            return

        comp_id = selected[0]
        comp = repos_manager.get_component(comp_id)

        self.forks_list.delete(0, tk.END)
        if comp and "forks" in comp:
            for fork in comp["forks"]:
                name = fork.get("name") or fork.get("repo")
                self.forks_list.insert(tk.END, f" {name} ({fork.get('repo')})")

    def _update_all_async(self):
        """Perform batch update check in background."""
        if self.status_callback:
            self.status_callback("Checking for updates in GitHub...")

        def worker():
            components = repos_manager.get_components()
            total = len(components)
            updated = 0

            for i, comp in enumerate(components):
                repo = comp.get("upstream")
                if not repo or "/" not in repo: continue

                if self.status_callback:
                    self.status_callback(f"Checking {repo} ({i+1}/{total})...")

                try:
                    # Check for latest release
                    release = github_api.get_latest_release(repo)
                    if release:
                        # Logic to mark as updated or prompt for download
                        # For now we just log it
                        pass
                    updated += 1
                except Exception:
                    pass

            if self.status_callback:
                self.status_callback(f"Update check finished. Checked {updated} repositories.")

        threading.Thread(target=worker, daemon=True).start()

    def _add_repo_dialog(self):
        """Simple dialog to add a fork to selected component."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Select a component to add a fork to.")
            return

        comp_id = selected[0]

        # Simple input window
        win = tk.Toplevel(self.parent)
        win.title("Add Fork")
        win.geometry("400x200")

        ttk.Label(win, text="Fork GitHub Repo (e.g. user/repo):").pack(pady=5)
        entry = ttk.Entry(win, width=40)
        entry.pack(pady=5)

        def save():
            repo = entry.get().strip()
            if "/" in repo:
                if repos_manager.add_fork(comp_id, repo):
                    self._on_select(None)
                    win.destroy()
                else:
                    messagebox.showerror("Error", "Could not add fork (maybe duplicate?)")
            else:
                messagebox.showerror("Error", "Invalid repo format. Use user/repo")

        ttk.Button(win, text="Add", command=save).pack(pady=10)

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
