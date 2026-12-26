"""Verificações do índice editorial e da separação entre site e amostras."""
import json
import re
from pathlib import Path
import unittest
from unittest.mock import patch

from src.edicao import validar_edicao, conferir, carregar, artefatos, identificador
from src.catalogo import RAIZ, _sem_repeticao


class Abertura(unittest.TestCase):
    def setUp(self):
        self.itens = carregar(RAIZ / "catalogo/projetos.json")

    def test_indice_publico_independente(self):
        dados = validar_edicao()
        self.assertEqual(dados["itens"], self.itens)
        self.assertEqual([x["nome"] for x in dados["itens"][:5]],
                         ["Autoloader", "kstuff", "nanoDNS", "nexHEN", "ShadowMount"])
        self.assertEqual(dados["itens"][5]["nome"], "Host Offline 14.xx")
        self.assertGreaterEqual(len(dados["itens"]), 31)
        self.assertEqual(dados["itens"][30]["nome"], "PS5 Dump Forge")
        self.assertEqual(dados["tipo"], "referencias")
        self.assertEqual(carregar(RAIZ / "docs/payloads.json"), carregar(RAIZ / "public/payloads.json"))

    def test_html_e_json_coincidem(self):
        arquivos = artefatos()
        self.assertEqual(set(arquivos), {"index.html", "catalogo.json", "payloads.json"})
        html = arquivos["index.html"]
        itens = json.loads(arquivos["catalogo.json"])["itens"]
        self.assertEqual(re.findall(r'<article id="([^"]+)"', html), [x["id"] for x in itens])
        self.assertIn(f'>{len(itens)} referências</span>', html)
        self.assertNotIn("amostra.invalid", html)
        self.assertNotIn(".elf", html)

    def test_determinismo(self):
        self.assertEqual(artefatos(), artefatos())

    def test_ordem_editorial_preservada(self):
        invertidos = self.itens[:5] + self.itens[5:][::-1]
        self.assertEqual([i["id"] for i in conferir(invertidos)], [i["id"] for i in invertidos])
        with self.assertRaisesRegex(ValueError, "iniciais"):
            conferir(self.itens[::-1])

    def test_nomes_compostos_e_variantes(self):
        self.assertEqual(identificador("Ação PS5 (v2.1)"), "acao-ps5-v2-1")
        ids = [item["id"] for item in self.itens]
        for chave in ("nanodns", "nexhen", "nexhen-xom-fix-14-x", "shadowmount", "shadowmountplus"):
            self.assertEqual(ids.count(chave), 1)

    def test_recusa_duplicados(self):
        with self.assertRaisesRegex(ValueError, "duplicado"):
            conferir(self.itens + self.itens[:1])

    def test_recusa_links_e_campos_extras(self):
        self.itens[0]["resumo"] = "https://amostra.invalid"
        with self.assertRaisesRegex(ValueError, "texto editorial"):
            conferir(self.itens)
        self.itens[0]["url"] = "https://amostra.invalid"
        with self.assertRaisesRegex(ValueError, "ficha"):
            conferir(self.itens)

    def test_recusa_amostras(self):
        with patch("src.edicao.carregar", return_value={"name": "Amostra", "payloads": []}):
            with self.assertRaisesRegex(ValueError, "Lista"):
                validar_edicao()

    def test_recusa_chaves_duplicadas(self):
        with self.assertRaisesRegex(ValueError, "repetida"):
            json.loads('{"itens":[],"itens":[]}', object_pairs_hook=_sem_repeticao)

    def test_recusa_publicacao_de_anexos(self):
        with patch.object(Path, "iterdir", return_value=iter([Path("item.elf")])):
            with self.assertRaisesRegex(ValueError, "fora da edição"):
                validar_edicao()
