"""Network operations for PS5 Manager."""
import os
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Callable, Optional, Tuple
from .config import config

class PortScanner:
    """TCP port scanner for PS5 services."""

    def __init__(self, timeout: float = 0.8):
        self.timeout = timeout
        self.results: Dict[int, bool] = {}
        self.callbacks: List[Callable[[Dict[int, bool]], None]] = []

    def add_callback(self, callback: Callable[[Dict[int, bool]], None]) -> None:
        """Add a callback to be notified when scan completes."""
        self.callbacks.append(callback)

    def scan_ports(self, ip: str, ports: List[int]) -> Dict[int, bool]:
        """Scan multiple ports on the given IP address."""
        self.results = {}
        start_time = time.time()

        def scan_port(port: int) -> Tuple[int, bool]:
            try:
                with socket.create_connection((ip, port), timeout=self.timeout):
                    return port, True
            except (socket.timeout, OSError, ConnectionRefusedError):
                return port, False

        # Use ThreadPoolExecutor for parallel scanning
        with ThreadPoolExecutor(max_workers=len(ports)) as executor:
            futures = [executor.submit(scan_port, port) for port in ports]

            for future in as_completed(futures):
                port, status = future.result()
                self.results[port] = status

        # Notify all callbacks
        for callback in self.callbacks:
            try:
                callback(self.results)
            except Exception:
                pass  # Ignore callback errors

        return self.results

    def get_port_status(self, port: int) -> Optional[bool]:
        """Get the status of a specific port."""
        return self.results.get(port)

    def get_summary(self) -> Tuple[int, int]:
        """Get summary of open/closed ports."""
        if not self.results:
            return 0, 0
        open_count = sum(1 for status in self.results.values() if status)
        closed_count = len(self.results) - open_count
        return open_count, closed_count

class PayloadSender:
    """Handles sending payload files to PS5 via TCP."""

    def __init__(self, port: int = 9021, timeout: float = 5.0):
        self.port = port
        self.timeout = timeout
        self.callbacks: List[Callable[[str], None]] = []

    def add_callback(self, callback: Callable[[str], None]) -> None:
        """Add a callback for progress/status updates."""
        self.callbacks.append(callback)

    def send_payload(self, ip: str, payload_path: str) -> bool:
        """Send a payload file to the PS5."""
        try:
            # Validate file exists
            if not os.path.isfile(payload_path):
                self._notify_callback(f"Error: File not found: {payload_path}")
                return False

            # Get file size for progress tracking
            file_size = os.path.getsize(payload_path)
            chunk_size = 4096  # 4KB chunks

            self._notify_callback(f"Sending {os.path.basename(payload_path)} ({file_size} bytes)...")

            # Open connection and send file
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(self.timeout)
                s.connect((ip, self.port))

                with open(payload_path, "rb") as f:
                    sent_bytes = 0
                    while True:
                        chunk = f.read(chunk_size)
                        if not chunk:
                            break
                        s.sendall(chunk)
                        sent_bytes += len(chunk)
                        # Update progress every 1MB
                        if sent_bytes % (1024 * 1024) == 0:
                            progress = (sent_bytes / file_size) * 100
                            self._notify_callback(f"Progress: {progress:.1f}%")

            self._notify_callback("Payload sent successfully!")
            return True

        except socket.timeout:
            self._notify_callback("Error: Connection timed out")
            return False
        except ConnectionRefusedError:
            self._notify_callback(f"Error: Connection refused on port {self.port}")
            return False
        except OSError as e:
            self._notify_callback(f"Error: {str(e)}")
            return False
        except Exception as e:
            self._notify_callback(f"Unexpected error: {str(e)}")
            return False

    def _notify_callback(self, message: str) -> None:
        """Notify all callbacks with a message."""
        for callback in self.callbacks:
            try:
                callback(message)
            except Exception:
                pass  # Ignore callback errors

# Default PS5 port setup
PORTS_SETUP = [
    (8084, "PS5 Payload Manager (PLDMGR)", "http://{ip}:8084"),
    (9021, "ELF Loader / PS5Upload Helper", None),
    (9120, "PS5Upload (Control)", None),
    (19113, "PS5Upload (Data Transfer)", None),
    (2121, "FTP Server (ftpsrv / zftpd)", None),
    (2812, "ps5debug-NG (Cheats / Trainers)", None),
    (1923, "BlackBox v2.1.8 (TV App)", "http://{ip}:1923"),
    (8081, "ps5-app-dumper (TV App)", "http://{ip}:8081"),
    (9024, "Save Garage JB-PS5", None),
]

def get_port_info(port: int) -> Tuple[str, str, Optional[str]]:
    """Get information for a specific port number."""
    for p_info in PORTS_SETUP:
        if p_info[0] == port:
            return p_info[1], p_info[2]  # name, url
    return f"Port {port}", None

# Global instances
port_scanner = PortScanner()
payload_sender = PayloadSender()