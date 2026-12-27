import os
import threading
import webbrowser
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import filedialog, messagebox
from time import strftime
from aparencia import InterfacePS5, preparar_windows

# Core imports
from core import config, port_scanner, payload_sender, repos_manager, scene_discovery
from core.network import PORTS_SETUP
from desktop.wizard import show_firmware_wizard
from desktop.settings import show_settings
from desktop.repo_manager import RepoManagerUI
from desktop.scene_discovery import SceneDiscoveryUI

PASTA = os.path.dirname(os.path.abspath(__file__))


class PS5ManagerUI(InterfacePS5):
    def __init__(self, root):
        self.root = root
        self.ip_var = tk.StringVar(value=config.get_ip())
        self.arquivo_var = tk.StringVar(value="")
        self.status_bar_var = tk.StringVar(value="Pronto.")
        self.repos_carregados = repos_manager.get_components()

        # First boot check - show firmware wizard
        if config.is_first_boot():
            root.after(100, self._abrir_wizard_inicial)

        self._construir_layout(PORTS_SETUP)
        self._preencher_tabela_repos(self.repos_carregados)
        self.mostrar_pagina("portas")
        self.atualizar_portas_async()

    # ------------------------------------------------------------------
    # Settings / Wizard integration
    # ------------------------------------------------------------------
    def _abrir_wizard_inicial(self):
        """First-boot: ask the user for their firmware version."""
        fw = show_firmware_wizard(self.root)
        if fw:
            config.set_firmware(fw)
            self.fw_display_var.set(fw)

    def _abrir_configuracoes(self):
        """Open the settings dialog."""
        show_settings(self.root, on_save=lambda: self._sync_from_core())

    def _sync_from_core(self):
        """Refresh UI elements after a config change."""
        self.fw_display_var.set(config.get_firmware())
        self.ip_var.set(config.get_ip())

    # ------------------------------------------------------------------
    # Status bar helper
    # ------------------------------------------------------------------
    def _set_status(self, texto):
        self.root.after(0, lambda: self.status_bar_var.set(texto))

    # ------------------------------------------------------------------
    # Port scanning (via core.network)
    # ------------------------------------------------------------------
    def atualizar_portas_async(self):
        ip = self.ip_var.get().strip()
        for porta in self.port_badges:
            self._atualizar_badge(porta, None)
        self._set_status(f"Verificando portas em {ip}…")
        config.set_ip(ip)

        def testar(item):
            porta = item[0]
            try:
                import socket
                with socket.create_connection((ip, porta), timeout=0.8):
                    online = True
            except OSError:
                online = False
            self.root.after(0, self._atualizar_badge, porta, online)
            return online

        def worker():
            with ThreadPoolExecutor(len(PORTS_SETUP)) as pool:
                ativos = sum(pool.map(testar, PORTS_SETUP))
            self._set_status(f"Verificação concluída às {strftime('%H:%M:%S')}  ·  {ip}  ·  {ativos}/{len(PORTS_SETUP)}")

        threading.Thread(target=worker, daemon=True).start()

    # ------------------------------------------------------------------
    # Payload sending (via core.network)
    # ------------------------------------------------------------------
    def _selecionar_arquivo(self):
        caminho = filedialog.askopenfilename(
            title="Selecionar arquivo (.elf ou .bin)",
            filetypes=[("Payloads do PS5", "*.elf *.bin"), ("Todos os arquivos", "*.*")],
        )
        if caminho:
            self.arquivo_var.set(caminho)

    def _enviar_payload_async(self):
        ip = self.ip_var.get().strip()
        caminho = self.arquivo_var.get().strip()

        if not caminho or not os.path.isfile(caminho):
            messagebox.showwarning("Arquivo inválido", "Selecione um arquivo .elf ou .bin válido.")
            return

        self._set_status(f"Enviando {os.path.basename(caminho)}…")

        def worker():
            messages = []

            def on_progress(msg):
                messages.append(msg)
                self._set_status(msg)

            payload_sender.add_callback(on_progress)
            success = payload_sender.send_payload(ip, caminho)

            if success:
                self.root.after(0, lambda: messagebox.showinfo("Envio concluído", "Arquivo enviado ao PS5."))
            else:
                last_msg = messages[-1] if messages else "Unknown error"
                self.root.after(0, lambda: messagebox.showerror("Erro de conexão",
                    f"Não foi possível enviar o arquivo pela porta 9021.\n{last_msg}"))

        threading.Thread(target=worker, daemon=True).start()

    # ------------------------------------------------------------------
    # Repos table (via core.repos)
    # ------------------------------------------------------------------
    def _preencher_tabela_repos(self, lista):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for indice, r in enumerate(lista):
            self.tree.insert("", "end", tags=("alternada",) if indice % 2 else (), values=(
                r.get("category", "—"),
                r.get("role", r.get("nome", "—")),
                r.get("upstream", r.get("repo", "—")),
                "—",
                "—"
            ))

    def _sincronizar_repos_async(self):
        self._set_status("Recarregando componentes do core…")
        self.repos_carregados = repos_manager.get_components()
        self._preencher_tabela_repos(self.repos_carregados)
        self._set_status(f"{len(self.repos_carregados)} componentes carregados.")

    def _checar_releases_async(self):
        self._set_status("Consultando versões no GitHub…")
        linhas = [(i, self.tree.set(i, "repo")) for i in self.tree.get_children()]

        def checar(linha):
            iid, repo = linha
            ok = False
            try:
                from core.github import github_api
                dados = github_api.get_latest_release(repo)
                if dados:
                    tag = dados.get("tag_name", "?") + (" (prévia)" if dados.get("prerelease") else "")
                    data = (dados.get("published_at") or "")[:10]
                    ok = True
                else:
                    tag, data = "Sem versão", "—"
            except urllib.error.HTTPError as e:
                tag = {403: "Limite atingido", 429: "Limite atingido", 404: "Não encontrado"}.get(e.code, f"HTTP {e.code}")
                data = "—"
            except Exception:
                tag, data = "Erro de rede", "—"
            self.root.after(0, self._atualizar_linha, iid, tag, data)
            return ok

        def worker():
            with ThreadPoolExecutor(6) as pool:
                total = sum(pool.map(checar, linhas))
            self._set_status(f"Versões consultadas em {total} de {len(linhas)} repositórios.")

        threading.Thread(target=worker, daemon=True).start()

    def _atualizar_linha(self, iid, tag, data):
        if self.tree.exists(iid):
            self.tree.set(iid, "versao", tag)
            self.tree.set(iid, "data", data)

    def _baixar_selecionado_async(self):
        selecionado = self.tree.selection()
        if not selecionado:
            self._set_status("Selecione uma linha na tabela.")
            return
        repo = self.tree.set(selecionado[0], "repo")
        self._set_status(f"Baixando de {repo}…")

        def worker():
            try:
                from core.github import asset_downloader
                result = asset_downloader.download_latest_asset(repo, config.get_payloads_path())
                if result:
                    if not result.lower().endswith(".zip"):
                        self.root.after(0, self.arquivo_var.set, result)
                    self._set_status(f"Arquivo salvo: {os.path.relpath(result, PASTA)}")
                else:
                    self._set_status("Nenhum asset .elf/.bin/.zip encontrado.")
            except Exception as e:
                self._set_status(f"Falha no download. {e}")

        threading.Thread(target=worker, daemon=True).start()

    def _abrir_repo_selecionado(self, event):
        selecionado = self.tree.selection()
        if selecionado:
            repo = self.tree.set(selecionado[0], "repo")
            webbrowser.open(f"https://github.com/{repo}/releases")


if __name__ == "__main__":
    preparar_windows()
    root = tk.Tk()
    root.withdraw()
    app = PS5ManagerUI(root)
    root.deiconify()
    root.mainloop()
