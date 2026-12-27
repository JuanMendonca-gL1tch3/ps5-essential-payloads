"""Firmware wizard for PS5 Manager."""
import tkinter as tk
from tkinter import ttk, messagebox
from core.config import config

class FirmwareWizard:
    """First-boot firmware selection wizard."""

    def __init__(self, parent):
        self.parent = parent
        self.result = None
        self.create_dialog()

    def create_dialog(self):
        """Create the firmware wizard dialog."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("PS5 Manager - Firmware Setup")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (400 // 2)
        self.dialog.geometry(f"500x400+{x}+{y}")

        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(
            main_frame,
            text="Welcome to PS5 Manager",
            font=("Segoe UI", 16, "bold")
        )
        title_label.pack(pady=(0, 10))

        # Subtitle
        subtitle_label = ttk.Label(
            main_frame,
            text="Please select your PS5 firmware version",
            font=("Segoe UI", 11)
        )
        subtitle_label.pack(pady=(0, 20))

        # Firmware selection
        select_label = ttk.Label(
            main_frame,
            text="Select your PS5 firmware:",
            font=("Segoe UI", 11)
        )
        select_label.pack(anchor=tk.W, pady=(0, 5))

        # Firmware options
        self.firmware_var = tk.StringVar(value=config.get_firmware())

        # Create notebook for firmware ranges
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # Standard firmware versions
        standard_frame = ttk.Frame(notebook)
        notebook.add(standard_frame, text="Standard")

        # Create grid of firmware buttons
        firmware_grid = ttk.Frame(standard_frame)
        firmware_grid.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        firmware_versions = [
            "14.00", "14.01", "14.02", "14.03", "14.04", "14.05",
            "14.10", "14.11", "14.12", "14.13", "14.14", "14.15",
            "14.20", "14.21", "14.22", "14.23", "14.24", "14.25",
            "14.30", "14.31", "14.32", "14.33", "14.34", "14.35",
            "14.40", "14.41", "14.42"
        ]

        # Create buttons in a grid
        for i, version in enumerate(firmware_versions):
            row = i // 6
            col = i % 6

            btn = ttk.Button(
                firmware_grid,
                text=version,
                command=lambda v=version: self.select_firmware(v)
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky="ew")

        # Configure grid weights
        for i in range(6):
            firmware_grid.columnconfigure(i, weight=1)

        # Custom firmware
        custom_frame = ttk.Frame(notebook)
        notebook.add(custom_frame, text="Custom")

        custom_label = ttk.Label(
            custom_frame,
            text="Enter custom firmware version:",
            font=("Segoe UI", 11)
        )
        custom_label.pack(pady=(20, 5))

        self.custom_entry = ttk.Entry(
            custom_frame,
            font=("Segoe UI", 11),
            width=20
        )
        self.custom_entry.pack(pady=(0, 10))
        self.custom_entry.bind("<Return>", lambda e: self.select_custom())

        # Info text
        info_text = (
            "PS5 Manager supports firmware versions 14.00 to 14.42.\n"
            "If your firmware is outside this range, select 'Custom'."
        )
        info_label = ttk.Label(
            main_frame,
            text=info_text,
            font=("Segoe UI", 9),
            foreground="gray"
        )
        info_label.pack(pady=(0, 20))

        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)

        cancel_btn = ttk.Button(
            button_frame,
            text="Cancel",
            command=self.cancel
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(5, 0))

        custom_btn = ttk.Button(
            button_frame,
            text="Use Custom",
            command=self.select_custom
        )
        custom_btn.pack(side=tk.RIGHT, padx=5)

        ok_btn = ttk.Button(
            button_frame,
            text="OK",
            command=self.ok,
            default=tk.ACTIVE
        )
        ok_btn.pack(side=tk.RIGHT)

        # Focus on the dialog
        self.dialog.focus_set()

    def select_firmware(self, firmware):
        """Select a standard firmware version."""
        self.firmware_var.set(firmware)
        self.custom_entry.delete(0, tk.END)

    def select_custom(self):
        """Select custom firmware version."""
        custom = self.custom_entry.get().strip()
        if custom:
            self.firmware_var.set(custom)

    def ok(self):
        """Handle OK button."""
        firmware = self.firmware_var.get().strip()

        if not firmware:
            messagebox.showerror("Error", "Please select a firmware version")
            return

        # Validate firmware format
        if not self._validate_firmware(firmware):
            messagebox.showerror("Error", "Invalid firmware format. Use format like 14.00")
            return

        self.result = firmware
        config.set_firmware(firmware)
        config.set_first_boot(False)
        self.dialog.destroy()

    def cancel(self):
        """Handle Cancel button."""
        self.result = None
        self.dialog.destroy()

    def _validate_firmware(self, firmware):
        """Validate firmware format."""
        try:
            parts = firmware.split(".")
            if len(parts) != 2:
                return False

            major = int(parts[0])
            minor = int(parts[1])

            # Basic validation
            if major < 14 or major > 14:
                return False

            if minor < 0 or minor > 99:
                return False

            return True
        except ValueError:
            return False

def show_firmware_wizard(parent) -> str:
    """Show firmware wizard and return selected firmware."""
    wizard = FirmwareWizard(parent)
    wizard.dialog.wait_window()
    return wizard.result