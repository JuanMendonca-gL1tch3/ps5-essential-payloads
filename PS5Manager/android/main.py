"""Android companion port for PS5 Manager."""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.recycleview import RecycleView
from kivy.clock import Clock
from kivy.properties import StringProperty, BooleanProperty, ListProperty
import sys
import os

# Add core to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from core import config, port_scanner, payload_sender, repos_manager

class StatusCard(BoxLayout):
    port_name = StringProperty('')
    port_number = StringProperty('')
    status = StringProperty('Checking...')
    status_color = ListProperty([0.5, 0.5, 0.5, 1])

class PortScannerScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.add_widget(Label(text="PS5 Port Scanner", font_size='24sp', size_hint_y=None, height=100))

        ip_layout = BoxLayout(size_hint_y=None, height=100)
        ip_layout.add(Label(text="PS5 IP:", size_hint_x=0.3))
        self.ip_input = TextInput(text=config.get_ip(), multiline=False)
        ip_layout.add(self.ip_input)
        self.add_widget(ip_layout)

        self.scan_btn = Button(text="Scan Ports", size_hint_y=None, height=100)
        self.scan_btn.bind(on_release=self.start_scan)
        self.add_widget(self.scan_btn)

        # Results area (Simplified for skeleton)
        self.results_label = Label(text="Results will appear here...")
        self.add_widget(self.results_label)

    def start_scan(self, instance):
        ip = self.ip_input.text.strip()
        config.set_ip(ip)
        self.results_label.text = "Scanning..."

        def on_scan_done(results):
            active = sum(1 for s in results.values() if s)
            self.results_label.text = f"Scan complete: {active} ports active."

        # In real app, use threading
        import threading
        from core.network import PORTS_SETUP
        ports = [p[0] for p in PORTS_SETUP]
        threading.Thread(target=lambda: on_scan_done(port_scanner.scan_ports(ip, ports))).start()

class PS5ManagerAndroid(App):
    def build(self):
        return PortScannerScreen()

if __name__ == "__main__":
    PS5ManagerAndroid().run()
