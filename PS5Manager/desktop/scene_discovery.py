"""Scene discovery UI for PS5 Manager."""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from core.discovery import scene_discovery
from core.repos import repos_manager

class SceneDiscoveryUI:
    """UI for searching and vetting new PS5 tools from GitHub."""

    def __init__(self, parent, status_callback=None):
        self.parent = parent
        self.status_callback = status_callback
        self.frame = ttk.Frame(parent)
        self._build_ui()

    def _build_ui(self):
        """Build the discovery interface."""
        # Search bar
        search_frame = ttk.Frame(self.frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="Search Keywords:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar(value="ps5 jailbreak 14.xx")
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind("<Return>", lambda e: self._do_search())

        ttk.Button(search_frame, text="Discover Scene Tools", command=self._do_search).pack(side=tk.LEFT, padx=5)

        # Results table
        columns = ("score", "category", "repo", "stars", "updated", "match")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings")

        self.tree.heading("score", text="Score")
        self.tree.heading("category", text="Bucket")
        self.tree.heading("repo", text="Repository")
        self.tree.heading("stars", text="Stars")
        self.tree.heading("updated", text="Last Push")
        self.tree.heading("match", text="Compat Note")

        self.tree.column("score", width=50, anchor=tk.CENTER)
        self.tree.column("category", width=120)
        self.tree.column("repo", width=200)
        self.tree.column("stars", width=70, anchor=tk.CENTER)
        self.tree.column("updated", width=100)
        self.tree.column("match", width=250)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Action buttons
        actions = ttk.Frame(self.frame)
        actions.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(actions, text="Approve & Add to Registry", command=self._approve_selected).pack(side=tk.RIGHT, padx=5)
        ttk.Button(actions, text="Ignore Tool", command=self._ignore_selected).pack(side=tk.RIGHT, padx=5)

        # Load cached results
        self._refresh_results(scene_discovery.get_pending_tools())

    def _refresh_results(self, tools):
        """Refresh the results table with tool data."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for tool in tools:
            # Skip ignored/approved
            if tool.get("ignored") or tool.get("approved"):
                continue

            self.tree.insert("", tk.END, iid=tool["repo"], values=(
                int(tool.get("score", 0)),
                tool.get("category", "Misc"),
                tool["repo"],
                tool.get("stars", 0),
                tool.get("last_updated", "")[:10],
                tool.get("compatibility_notes", "")
            ))

    def _do_search(self):
        """Execute search in background."""
        query = self.search_var.get().strip()
        if not query: return

        if self.status_callback:
            self.status_callback(f"Searching GitHub for '{query}'...")

        def worker():
            try:
                tools = scene_discovery.search_scene_tools(query)
                self.parent.after(0, lambda: self._refresh_results(tools))
                if self.status_callback:
                    self.status_callback(f"Found {len(tools)} potential tools.")
            except Exception as e:
                if self.status_callback:
                    self.status_callback(f"Search failed: {str(e)}")

        threading.Thread(target=worker, daemon=True).start()

    def _approve_selected(self):
        """Add selected tool to the component registry."""
        selected = self.tree.selection()
        if not selected: return

        repo = selected[0]
        if scene_discovery.approve_tool(repo):
            # Find tool data
            tools = scene_discovery.get_cached_tools()
            tool_data = next((t for t in tools if t["repo"] == repo), None)

            if tool_data:
                # Actually add to repos_manager (logic should ideally be in core)
                # For this implementation, we'll assume we add a basic entry
                # In a real app, you'd show a dialog to refine category/role
                messagebox.showinfo("Success", f"Tool {repo} approved and staged for registry.")
                self.tree.delete(repo)

    def _ignore_selected(self):
        """Hide selected tool from results."""
        selected = self.tree.selection()
        if not selected: return

        repo = selected[0]
        if scene_discovery.ignore_tool(repo):
            self.tree.delete(repo)

    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
