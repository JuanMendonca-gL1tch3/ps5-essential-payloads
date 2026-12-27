"""Aparência do PS5 Manager. Usa apenas Tk e as fontes de sistema do Windows."""
import ctypes
from math import cos, pi, sin
import os
from pathlib import Path
import tkinter as tk
from tkinter import font, ttk
import webbrowser

ASSETS = Path(__file__).resolve().parent / "assets"
APP_ID = "Juan.PS5Manager.Desktop"
FUNDO, LATERAL, PAINEL = "#0b101a", "#101725", "#151e2e"
BORDA, REALCE = "#253248", "#1a2940"
TEXTO, SECUNDARIO = "#f4f7ff", "#a1afc6"
AZUL, CLARO = "#2766ed", "#80b5ff"
CAPA = "#000b24"


def preparar_windows():
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass


def _janela(root):
    root.title("PS5 Manager")
    root.configure(bg=FUNDO)
    if os.name == "nt":
        try:
            icone = str(ASSETS / "PS5 Manager.ico")
            root.iconbitmap(default=icone)
            root.iconbitmap(icone)
            root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
            # Modo escuro e cor da barra de título, se disponíveis nesta versão do Windows.
            for atributo, valor in ((20, 1), (35, 0x251710), (36, 0xfff7f4)):
                dado = ctypes.c_uint(valor)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, atributo, ctypes.byref(dado), ctypes.sizeof(dado)
                )
        except (AttributeError, OSError, tk.TclError):
            pass
    largura, altura = root.winfo_screenwidth(), root.winfo_screenheight()
    if os.name == "nt":
        from ctypes.wintypes import RECT
        area = RECT()
        if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(area), 0):
            largura, altura = area.right - area.left, area.bottom - area.top
    escala = min(root.winfo_fpixels("1i") / 96, (largura - 24) / 888, (altura - 52) / 580)
    escala = max(.75, round(escala, 2))
    root.minsize(round(888 * escala), round(580 * escala))
    w, h = min(round(1120 * escala), largura - 24), min(round(750 * escala), altura - 52)
    root.geometry(f"{w}x{h}+{max(0, (largura-w)//2)}+{max(0, (altura-h-34)//2)}")
    return escala


def caixa(cv, x1, y1, x2, y2, raio, cor, borda="", **opcoes):
    r = min(raio, (x2-x1)/2, (y2-y1)/2)
    pontos = []
    for i, (cx, cy) in enumerate(((x2-r, y2-r), (x1+r, y2-r), (x1+r, y1+r), (x2-r, y1+r))):
        for passo in range(9):
            angulo = (i*8 + passo) * pi / 16
            pontos.extend((cx + r*cos(angulo), cy + r*sin(angulo)))
    return cv.create_polygon(pontos, fill=cor, outline=borda, **opcoes)


def tela(pai, bg=FUNDO, **opcoes):
    return tk.Canvas(pai, bg=bg, highlightthickness=0, bd=0, width=1, **opcoes)


class InterfacePS5:
    def px(self, n):
        return round(n * self.escala)

    def fonte(self, tamanho, tipo="normal"):
        fontes = {"normal": "Segoe UI", "forte": "Segoe UI Semibold",
                  "codigo": "Consolas", "icone": self.fonte_icones}
        return (fontes[tipo], -self.px(tamanho))

    def texto(self, pai, valor, tamanho=14, tipo="normal", cor=TEXTO, **opcoes):
        return tk.Label(pai, text=valor, bg=pai["bg"], fg=cor, bd=0, padx=0, pady=0,
                        font=self.fonte(tamanho, tipo), **opcoes)

    def botao(self, pai, texto, simbolo, comando, largura, *, estilo="primario", fundo=None):
        p = self.px
        nav = estilo == "menu"
        bg = fundo or pai["bg"]
        altura = p(46 if nav else 40)
        normal, hover = {"menu": (LATERAL, "#192336"),
                         "primario": (AZUL, "#397aff"),
                         "secundario": ("#213049", "#2b4164")}[estilo]
        cv = tela(pai, bg, height=altura, cursor="hand2", takefocus=1)
        cv.configure(width=p(largura))
        cv.ativo = False

        ft = self.fonte(14 if nav else 13, "forte")
        tamanho = font.Font(font=ft).measure(texto)

        def pintar(event=None):
            w, h = cv.winfo_width(), cv.winfo_height()
            if w < 5:
                return
            cv.delete("all")
            destaque = cv.focus_get() == cv
            sobre = cv.winfo_containing(*cv.winfo_pointerxy()) == cv
            cor = "#182f55" if cv.ativo else (hover if sobre else normal)
            fg = "#a7caff" if cv.ativo else (SECUNDARIO if nav and not sobre else TEXTO)
            caixa(cv, 1, 1, w-1, h-1, p(10), cor, CLARO if destaque else "")
            if cv.ativo:
                caixa(cv, 1, h/2-p(10), p(4), h/2+p(10), p(2), "#589bff")
            x = p(16) if nav else (w - tamanho - p(24))/2
            cv.create_text(x, h/2, anchor="w", text=simbolo, fill=CLARO if cv.ativo else fg,
                           font=self.fonte(18 if nav else 15, "icone"))
            cv.create_text(x+p(32 if nav else 24), h/2, text=texto, font=ft, fill=fg, anchor="w")

        cv.pintar = pintar
        for evento in ("<Configure>", "<Enter>", "<Leave>", "<FocusIn>", "<FocusOut>"):
            cv.bind(evento, pintar)
        for evento in ("<Button-1>", "<Return>", "<space>"):
            cv.bind(evento, lambda e: comando())
        return cv

    def entrada(self, pai, variavel, *, ip=False):
        p = self.px
        cv = tela(pai, CAPA if ip else PAINEL, height=p(40))
        cv.configure(width=p(198 if ip else 300))
        fundo = "#101f38" if ip else FUNDO
        campo = tk.Entry(cv, textvariable=variavel, font=self.fonte(15 if ip else 14, "codigo"),
                         bg=fundo, fg=TEXTO, insertbackground=TEXTO, relief="flat", bd=0,
                         highlightthickness=0, selectbackground=AZUL, selectforeground="white")
        x = p(61 if ip else 14)
        janela = cv.create_window(x, p(20), window=campo, anchor="w", width=p(124))

        def pintar(event=None):
            cv.delete("base")
            w = cv.winfo_width()
            if w < 6:
                return
            linha = CLARO if cv.focus_get() == campo else ("#3a5277" if ip else BORDA)
            caixa(cv, 1, 1, w-1, p(40)-1, p(9), fundo, linha, tags="base")
            if ip:
                cv.create_text(p(20), p(20), text="\ue968", font=self.fonte(16, "icone"),
                               fill=CLARO, tags="base")
                cv.create_text(p(43), p(20), text="IP", font=self.fonte(13, "forte"),
                               fill=SECUNDARIO, tags="base")
            cv.itemconfigure(janela, width=max(1, w-x-p(10)))
        cv.bind("<Configure>", pintar)
        campo.bind("<FocusIn>", pintar)
        campo.bind("<FocusOut>", pintar)
        cv.bind("<Button-1>", lambda e: campo.focus_set())
        return cv

    def _construir_layout(self, portas):
        self.escala = _janela(self.root)
        self.fonte_icones = ("Segoe Fluent Icons" if "Segoe Fluent Icons" in font.families()
                             else "Segoe MDL2 Assets")
        p = self.px
        lateral = tk.Frame(self.root, bg=LATERAL, width=p(220))
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        tk.Frame(self.root, bg=BORDA, width=1).pack(side="left", fill="y")
        marca = tk.Frame(lateral, bg=LATERAL)
        marca.pack(fill="x", padx=p(20), pady=(p(26), p(42)))
        tam = min((40, 48, 60, 72, 80, 96), key=lambda n: abs(n-p(40)))
        self.logo = tk.PhotoImage(file=str(ASSETS / f"marca-{tam}.png"))
        if os.name != "nt":
            self.root.iconphoto(True, self.logo)
        tk.Label(marca, image=self.logo, bg=LATERAL, bd=0).pack(side="left")
        self.texto(marca, "PS5 Manager", 19, "forte").pack(side="left", padx=(p(11), 0))
        self.texto(lateral, "MENU", 11, "forte", "#8292ad").pack(anchor="w", padx=p(29), pady=(0,p(10)))
        itens = [("portas", "Visão geral", "\ue80f"), ("payload", "Enviar payload", "\ue898"),
                 ("repos", "Repositórios", "\ue8f1")]
        self.nav_buttons = {}
        itens = [
            ("portas", "Visão geral", "\ue80f"),
            ("payload", "Enviar payload", "\ue898"),
            ("repos", "Repositórios", "\ue8f1"),
            ("discovery", "Discovery", "\ue721"),
            ("manager", "Registry", "\ue713")
        ]
        for chave, nome, icone in itens:
            btn = self.botao(lateral, nome, icone, lambda k=chave: self.mostrar_pagina(k),
                             190, estilo="menu")
            btn.pack(fill="x", padx=p(14), pady=p(2))
            self.nav_buttons[chave] = btn

        fw = tk.Frame(lateral, bg=LATERAL)
        fw.pack(fill="x", side="bottom", padx=p(23), pady=p(26))
        
        # Settings button
        self.botao(fw, "Configurações", "\ue713", self._abrir_configuracoes, 174, estilo="secundario").pack(fill="x", pady=(0, p(15)))
        
        tk.Frame(fw, height=1, bg=BORDA).pack(fill="x", pady=(0, p(18)))
        self.texto(fw, "\ue950", 21, "icone", CLARO).pack(side="left", padx=(0, p(13)))
        self.texto(fw, "Firmware compatível", 12, cor=SECUNDARIO).pack(anchor="w")
        self.fw_display_var = tk.StringVar(value="14.00 – 14.42")
        self.texto(fw, "", 14, "forte", textvariable=self.fw_display_var).pack(anchor="w", pady=(p(2), 0))

        self.main_area = tk.Frame(self.root, bg=FUNDO)
        self.main_area.pack(fill="both", expand=True, padx=p(27), pady=(p(24),0))
        self._construir_capa()
        rodape = tk.Frame(self.main_area, bg=FUNDO, height=p(50))
        rodape.pack(side="bottom", fill="x")
        rodape.pack_propagate(False)
        self.texto(rodape, "\ue946", 14, "icone", SECUNDARIO).pack(side="left", padx=(2,p(9)))
        status = self.texto(rodape, "", 12, cor=SECUNDARIO, textvariable=self.status_bar_var,
                            anchor="w", justify="left")
        status.pack(side="left", fill="x", expand=True)
        status.bind("<Configure>", lambda e: status.configure(wraplength=max(10, e.width-4)))

        self.pages = {k: tk.Frame(self.main_area, bg=FUNDO) for k, _, _ in itens}
        self._construir_pagina_portas(portas)
        self._construir_pagina_payload()
        self._construir_pagina_repos()

    def _construir_capa(self):
        p = self.px
        cv = tela(self.main_area, CAPA, height=p(172))
        cv.pack(fill="x")
        cv.imagem = None
        cv.foto = cv.create_image(0, 0, anchor="ne")
        cv.titulo = cv.create_text(p(29), 0, text="PlayStation 5", fill=TEXTO,
                                   font=self.fonte(30, "forte"), anchor="w")
        ip = self.entrada(cv, self.ip_var, ip=True)
        botao = self.botao(cv, "Verificar portas", "\ue72c", self.atualizar_portas_async,
                           158, fundo=CAPA)
        cv.ip = cv.create_window(p(28), 0, window=ip, anchor="w")
        cv.botao = cv.create_window(p(236), 0, window=botao, anchor="w")

        def ajustar(event):
            w, h = event.width, event.height
            if w < 6:
                return
            # As versões já redimensionadas mantêm a nitidez sem exigir Pillow.
            largura = min((666, 864, 1080, 1350, 1728, 2172), key=lambda n: abs(n-min(w,p(1100))))
            if cv.imagem is None or cv.imagem.width() != largura:
                cv.imagem = tk.PhotoImage(file=str(ASSETS / f"console-{largura}.png"))
                cv.itemconfigure(cv.foto, image=cv.imagem)
            cv.coords(cv.foto, w, min(0, h*.18 - cv.imagem.height()*.23))
            cv.coords(cv.titulo, p(29), h/2-p(28))
            cv.coords(cv.ip, p(28), h/2+p(28))
            cv.coords(cv.botao, p(236), h/2+p(28))
            cv.delete("contorno")
            # Uma moldura externa recorta os quatro cantos da imagem.
            r = p(15)
            for x, dx in ((0,1), (w,-1)):
                for y, dy in ((0,1), (h,-1)):
                    for i in range(r):
                        recuo = round(r-(r*r-(r-i-.5)**2)**.5)
                        if recuo:
                            cv.create_rectangle(x, y+i*dy, x+recuo*dx, y+(i+1)*dy,
                                                fill=FUNDO, outline="", tags="contorno")
            caixa(cv, 1, 1, w-1, h-1, r, "", "#22375a", tags="contorno")
        cv.bind("<Configure>", ajustar)
        self.main_area.bind("<Configure>",
                            lambda e: cv.configure(height=max(p(122), min(p(186), round(e.height*.24)))))

    def mostrar_pagina(self, chave):
        for k, pagina in self.pages.items():
            pagina.pack_forget()
            botao = self.nav_buttons[k]
            botao.ativo = k == chave
            botao.pintar()
        self.pages[chave].pack(fill="both", expand=True)

    def _cabecalho(self, pai, titulo):
        linha = tk.Frame(pai, bg=FUNDO)
        linha.pack(fill="x", pady=(self.px(19), self.px(15)))
        self.texto(linha, titulo, 21, "forte").pack(side="left")
        return linha

    def _construir_pagina_portas(self, portas):
        p = self.px
        pai = self.pages["portas"]
        topo = self._cabecalho(pai, "Portas e serviços")
        self.resumo = self.texto(topo, "Verificando…", 13, "forte", SECUNDARIO)
        self.resumo.pack(side="right", padx=p(3))
        grade = tk.Frame(pai, bg=FUNDO)
        grade.pack(fill="both", expand=True)
        self.port_badges = {}
        apresentacao = {
            8084:  ("\ue7b8", "PS5 Payload Manager"),
            9021:  ("\ue943", "ELF Loader"),
            9120:  ("\ue9e9", "PS5Upload · Controle"),
            19113: ("\ue8ab", "PS5Upload · Dados"),
            2121:  ("\ue8b7", "Servidor FTP"),
            2812:  ("\uebe8", "ps5debug-NG"),
            1923:  ("\ue7f4", "BlackBox v2.1.8"),
            8081:  ("\ue896", "PS5 App Dumper"),
            9024:  ("\ue74e", "Save Garage JB-PS5"),
        }
        for i, (porta, nome, url) in enumerate(portas):
            lin, col = divmod(i, 3)
            grade.columnconfigure(2*col, weight=1, uniform="col")
            grade.rowconfigure(2*lin, weight=1, uniform="lin")
            if col:
                grade.columnconfigure(2*col-1, minsize=p(12))
            if lin:
                grade.rowconfigure(2*lin-1, minsize=p(12))
            icone, titulo = apresentacao.get(porta, ("\ue8a9", nome))
            cartao = tela(grade, height=1, takefocus=bool(url))
            cartao.grid(row=2*lin, column=2*col, sticky="nsew")
            cartao.online = None
            cartao.dados = (icone, titulo, porta, url)
            self.port_badges[porta] = cartao
            cartao.bind("<Configure>", self._pintar_cartao)
            if url:
                cartao.configure(cursor="hand2")
                for evento in ("<Enter>", "<Leave>", "<FocusIn>", "<FocusOut>"):
                    cartao.bind(evento, self._pintar_cartao)
                for evento in ("<Return>", "<Button-1>"):
                    cartao.bind(evento, lambda e, u=url: webbrowser.open(u.format(ip=self.ip_var.get().strip())))

    def _pintar_cartao(self, event):
        self._desenhar_servico(event.widget)

    def _desenhar_servico(self, cv):
        p = self.px
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 6:
            return
        icone, titulo, porta, url = cv.dados
        cv.delete("all")
        foco = url and (cv.focus_get() == cv or cv.winfo_containing(*cv.winfo_pointerxy()) == cv)
        caixa(cv, 1, 1, w-1, h-1, p(14), REALCE if foco else PAINEL, CLARO if foco else BORDA)
        m = p(18) if w >= p(225) else p(13)
        y = min(p(35), h*.26)
        lado = min(p(18), int(h*.15))
        caixa(cv, m, y-lado, m+lado*2, y+lado, p(10), "#1d3353")
        cv.create_text(m+lado, y, text=icone, fill=CLARO,
                       font=self.fonte(18 if h >= p(110) else 16, "icone"))
        estado, cor, bg = {
            None: ("Verificando", "#91bfff", "#233856"),
            True: ("Ativa", "#59e4bb", "#123b38"),
            False: ("Fechada", "#b4bfd3", "#243046")
        }[cv.online]
        a = w-m
        b = a-p({None: 98, True: 63, False: 83}[cv.online])
        caixa(cv, b, y-p(12), a, y+p(12), p(12), bg)
        cv.create_oval(b+p(10), y-p(3), b+p(16), y+p(3), fill=cor, outline="")
        cv.create_text(b+p(22), y, anchor="w", fill=cor, text=estado, font=self.fonte(12, "forte"))
        base = h-min(p(25), h*.19)
        cv.create_text(m, base-min(p(25), h*.235), text=titulo, anchor="w", fill=TEXTO,
                       font=self.fonte(16 if w >= p(226) else 14, "forte"))
        cv.create_text(m, base, text=f"Porta {porta}", fill=SECUNDARIO,
                       font=self.fonte(13), anchor="w")
        if url:
            cv.create_text(a, base, anchor="e", text="\ue8a7", font=self.fonte(15, "icone"), fill=CLARO)

    def _atualizar_badge(self, porta, online):
        cv = self.port_badges[porta]
        cv.online = online
        self._desenhar_servico(cv)
        estados = [item.online for item in self.port_badges.values()]
        if None in estados:
            self.resumo.configure(text="Verificando…", fg=SECUNDARIO)
        else:
            n = sum(estados)
            self.resumo.configure(text=f"{n} de {len(estados)} portas ativas",
                                  fg="#59e4bb" if n else SECUNDARIO)

    def _construir_pagina_payload(self):
        p = self.px
        pai = self.pages["payload"]
        topo = self._cabecalho(pai, "Enviar payload")
        self.texto(topo, "TCP  /  Porta 9021", 13, "forte", SECUNDARIO).pack(side="right")
        bloco = tela(pai, height=p(240))
        bloco.pack(fill="x")
        area = tk.Frame(bloco, bg=PAINEL)
        janela = bloco.create_window(p(24), p(24), window=area, anchor="nw")

        def redimensionar(event):
            bloco.delete("base")
            caixa(bloco, 1, 1, event.width-1, event.height-1, p(15), PAINEL, BORDA, tags="base")
            bloco.itemconfigure(janela, width=max(1, event.width-p(48)))
        bloco.bind("<Configure>", redimensionar)
        self.texto(area, "Arquivo para envio", 18, "forte").pack(anchor="w")
        self.texto(area, "Selecione um arquivo .elf ou .bin no computador.", 14,
                   cor=SECUNDARIO).pack(anchor="w", pady=(p(5), p(19)))
        linha = tk.Frame(area, bg=PAINEL)
        linha.pack(fill="x")
        self.entrada(linha, self.arquivo_var).pack(side="left", fill="x", expand=True)
        self.botao(linha, "Procurar", "\ue8b7", self._selecionar_arquivo,
                   122, estilo="secundario").pack(side="right", padx=(p(12),0))
        tk.Frame(area, height=1, bg=BORDA).pack(fill="x", pady=p(22))
        self.botao(area, "Enviar ao PS5", "\ue898", self._enviar_payload_async, 156).pack(anchor="e")

    def _construir_pagina_repos(self):
        p = self.px
        pai = self.pages["repos"]
        self._cabecalho(pai, "Repositórios")
        barra = tk.Frame(pai, bg=FUNDO)
        barra.pack(fill="x", pady=(0,p(15)))
        self.botao(barra, "Sincronizar lista", "\ue895", self._sincronizar_repos_async,
                   163, estilo="secundario").pack(side="left")
        self.botao(barra, "Consultar versões", "\ue721", self._checar_releases_async,
                   175, estilo="secundario").pack(side="left", padx=p(9))
        self.botao(barra, "Baixar versão", "\ue896", self._baixar_selecionado_async,
                   150).pack(side="right")
        self.texto(pai, "Clique duas vezes em uma linha para ver as versões no GitHub.",
                   12, cor=SECUNDARIO).pack(side="bottom", anchor="w", pady=(p(9), 0))
        quadro = tk.Frame(pai, bg=PAINEL, highlightbackground=BORDA, highlightthickness=1)
        quadro.pack(fill="both", expand=True)
        quadro.rowconfigure(0, weight=1)
        quadro.columnconfigure(0, weight=1)
        estilo = ttk.Style(self.root)
        estilo.theme_use("clam")
        estilo.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        estilo.configure("Treeview", background=PAINEL, fieldbackground=PAINEL, foreground=TEXTO,
                         rowheight=p(34), borderwidth=0, font=self.fonte(13), relief="flat")
        estilo.configure("Treeview.Heading", background="#1e2b42", foreground="#bdcbe2",
                         font=self.fonte(12,"forte"), borderwidth=0, padding=(p(5), p(8)))
        estilo.map("Treeview.Heading", background=[("active", REALCE)])
        estilo.map("Treeview", background=[("selected", "#234b83")], foreground=[("selected", "white")])
        estilo.configure("TScrollbar", background="#384b68", troughcolor=LATERAL,
                         bordercolor=PAINEL, arrowcolor=TEXTO, darkcolor=PAINEL, lightcolor=PAINEL,
                         arrowsize=p(14), gripcount=0)
        estilo.map("TScrollbar", background=[("active", "#456595")])
        colunas = (("categoria", "Categoria", 171), ("nome", "Nome", 220),
                   ("repo", "Repositório", 204), ("versao", "Versão", 114), ("data", "Data", 96))
        self.tree = ttk.Treeview(quadro, columns=[c[0] for c in colunas], show="headings")
        for chave, titulo, tamanho in colunas:
            lado = "center" if chave in {"versao", "data"} else "w"
            self.tree.heading(chave, text=titulo, anchor=lado)
            self.tree.column(chave, width=p(tamanho), minwidth=p(tamanho), anchor=lado)
        self.tree.tag_configure("alternada", background="#111a2a")
        vertical = ttk.Scrollbar(quadro, command=self.tree.yview, orient="vertical")
        horizontal = ttk.Scrollbar(quadro, command=self.tree.xview, orient="horizontal")
        def rolagem_horizontal(inicio, fim):
            horizontal.set(inicio, fim)
            if float(inicio) <= 0 and float(fim) >= 1:
                horizontal.grid_remove()
            else:
                horizontal.grid()
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=rolagem_horizontal)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tree.bind("<Double-1>", self._abrir_repo_selecionado)

