"""Testa a fonte publicada para o Manager sem acessar a rede."""
import unittest

from src.catalogo import RAIZ
from src.edicao import carregar
from src.fonte import validar_fonte


class FonteManager(unittest.TestCase):
    def setUp(self):
        self.fichas = carregar(RAIZ / "catalogo/projetos.json")
        self.fonte = carregar(RAIZ / "public/payloads.json")
        self.apps = self.fonte["payloads"]

    def test_fonte_publicada(self):
        dados = validar_fonte(carregar(RAIZ / "docs/payloads.json"), self.fichas)
        self.assertEqual(dados["name"], "PS5 Essential Payloads")
        self.assertEqual([a["name"] for a in dados["payloads"]], ["BrowserPS5", "EVO Media Player"])
        for app in dados["payloads"]:
            self.assertRegex(app["id"], r"^[a-z0-9._-]+$")
            self.assertRegex(app["checksum"], r"^[a-f0-9]{64}$")
            self.assertTrue(app["filename"].endswith(".elf"))
            self.assertEqual(app["url"], f'{app["source"]}/releases/download/{app["version"]}/{app["filename"]}')

    def test_endereco_para_copiar(self):
        url = "https://juanmendonca-gl1tch3.github.io/ps5-essential-payloads/payloads.json"
        html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
        self.assertIn(f'id="fonte" href="{url}">{url}</a>', html)
        self.assertIn(url, (RAIZ / "README.md").read_text(encoding="utf-8"))

    def test_recusa_fonte_vazia_e_indice_editorial(self):
        for dados in (dict(self.fonte, payloads=[]), carregar(RAIZ / "docs/catalogo.json")):
            with self.assertRaisesRegex(ValueError, "ao menos uma entrada"):
                validar_fonte(dados, self.fichas)

    def test_recusa_entradas_repetidas_ou_incompletas(self):
        for apps in (self.apps[:1], self.apps + self.apps[:1], [None]):
            with self.assertRaises(ValueError):
                validar_fonte(dict(self.fonte, payloads=apps), self.fichas)

    def test_recusa_campos_ausentes(self):
        for campo in self.apps[0]:
            app = self.apps[0].copy()
            del app[campo]
            with self.subTest(campo=campo), self.assertRaisesRegex(ValueError, "Campo ausente"):
                validar_fonte(dict(self.fonte, payloads=[app, self.apps[1]]), self.fichas)

    def test_recusa_alteracoes_fora_da_revisao(self):
        for campo, valor in {
            "id": "desconhecido", "name": "Nome diferente", "category": "Outra",
            "version": "v9.0.0", "author": "outro", "source": "https://example.org",
            "url": "https://example.org/BrowserPS5.elf", "filename": "../BrowserPS5.elf",
            "checksum": "0" * 64, "last_update": "2026-02-30",
        }.items():
            app = {**self.apps[0], campo: valor}
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                validar_fonte(dict(self.fonte, payloads=[app, self.apps[1]]), self.fichas)
