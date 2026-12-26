"""Verificações do índice editorial e da separação entre site e amostras."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from src.edicao import validar_edicao, conferir, carregar, artefatos
from src.catalogo import RAIZ, _sem_repeticao


class Abertura(unittest.TestCase):
    def setUp(self):
        self.itens = carregar(RAIZ / "catalogo/projetos.json")

    def test_indice_publico_independente(self):
        dados = validar_edicao()
        self.assertEqual({x["nome"] for x in dados["itens"]},
                         {"nanoDNS", "kstuff", "ShadowMount", "nexHEN", "Autoloader"})
        self.assertEqual(dados["tipo"], "referencias")
        self.assertEqual(carregar(RAIZ / "public/payloads.json")["payloads"], [])

    def test_html_e_json_coincidem(self):
        arquivos = artefatos()
        self.assertEqual(set(arquivos), {"index.html", "catalogo.json"})
        html = arquivos["index.html"]
        self.assertEqual(html.count("<article "), 5)
        for item in json.loads(arquivos["catalogo.json"])["itens"]:
            self.assertIn("<h2>" + item["nome"] + "</h2>", html)
        self.assertNotIn("amostra.invalid", html)
        self.assertNotIn(".elf", html)

    def test_determinismo(self):
        self.assertEqual(conferir(self.itens), conferir(self.itens[::-1]))
        self.assertEqual(artefatos(), artefatos())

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
