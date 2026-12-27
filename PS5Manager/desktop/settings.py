"""Settings management UI for PS5 Manager."""
import tkinter as tk
from tkinter import ttk, messagebox
from core.config import config
from desktop.wizard import show_firmware_wizard

class SettingsUI:
    """UI for managing application settings."""

    def __init__(self, parent, on_save=None):
        self.parent = parent
        self.on_save = on_save
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("PS5 Manager - Settings")
        self.dialog.geometry("600x500")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()

        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f"600x500+{x}+{y}")

        self._build_ui()

    def _build_ui(self):
        """Build the settings UI components."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        ttk.Label(main_frame, text="Settings", font=("Segoe UI", 16, "bold")).pack(pady=(0, 20), anchor=tk.W)

        # Notebook for sections
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # --- General Tab ---
        general_tab = ttk.Frame(notebook, padding="15")
        notebook.add(general_tab, text="General")

        # PS5 IP
        ttk.Label(general_tab, text="PS5 IP Address:").pack(anchor=tk.W)
        self.ip_var = tk.StringVar(value=config.get_ip())
        self.ip_entry = ttk.Entry(general_tab, textvariable=self.ip_var, width=30)
        self.ip_entry.pack(anchor=tk.W, pady=(5, 15))

        # Firmware
        ttk.Label(general_tab, text="Current Firmware:").pack(anchor=tk.W)
        fw_frame = ttk.Frame(general_tab)
        fw_frame.pack(anchor=tk.W, fill=tk.X, pady=(5, 15))

        self.fw_var = tk.StringVar(value=config.get_firmware())
        self.fw_label = ttk.Label(fw_frame, textvariable=self.fw_var, font=("Segoe UI", 10, "bold"))
        self.fw_label.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(fw_frame, text="Change Firmware...", command=self._change_firmware).pack(side=tk.LEFT)

        # --- Advanced Tab ---
        advanced_tab = ttk.Frame(notebook, padding="15")
        notebook.add(advanced_tab, text="Advanced")

        # GitHub Token
        ttk.Label(advanced_tab, text="GitHub Personal Access Token:").pack(anchor=tk.W)
        ttk.Label(advanced_tab, text="(Increases API rate limits)", font=("Segoe UI", 8), foreground="gray").pack(anchor=tk.W)
        self.token_var = tk.StringVar(value=config.get_github_token() or "")
        self.token_entry = ttk.Entry(advanced_tab, textvariable=self.token_var, width=50, show="*")
        self.token_entry.pack(anchor=tk.W, pady=(5, 15))

        # Paths Info
        ttk.Label(advanced_tab, text="Data Locations:", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))

        paths = [
            ("Repos File:", config.get_repos_path()),
            ("Payloads:", config.get_payloads_path()),
            ("Cache:", config.get_cache_path())
        ]

        for label, path in paths:
            f = ttk.Frame(advanced_tab)
            f.pack(fill=tk.X, pady=2)
            ttk.Label(f, text=label, width=12).pack(side=tk.LEFT)
            e = ttk.Entry(f)
            e.insert(0, path)
            e.config(state='readonly')
            e.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # --- Bottom Buttons ---
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)

        ttk.Button(btn_frame, text="Save Settings", command=self._save).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_frame, text="Cancel", command=self.dialog.destroy).pack(side=tk.RIGHT)

    def _change_firmware(self):
        """Open the firmware wizard."""
        new_fw = show_firmware_wizard(self.dialog)
        if new_fw:
            self.fw_var.set(new_fw)

    def _save(self):
        """Save settings to config."""
        config.set_ip(self.ip_var.get())
        config.set_firmware(self.fw_var.get())
        config.set_github_token(self.token_var.get())

        if self.on_save:
            self.on_save()

        messagebox.showinfo("Settings", "Settings saved successfully!")
        self.dialog.destroy()

def show_settings(parent, on_save=None):
    """Utility function to show settings dialog."""
    SettingsUI(parent, on_save)
