"""Testes locais da demonstração. Nenhum contato com os links das entradas."""
import json
import re
import threading
import unittest
from http.client import HTTPConnection

from demo import pagina, servidor
from src.catalogo import CAMPOS, NOME, amostras, validar


class CatalogoTeste(unittest.TestCase):
    def setUp(self):
        self.inicial, self.atualizada = amostras()

    def test_identidades_distintas_e_estaveis(self):
        def versoes(dados):
            return {i["id"]: i["version"] for i in dados["payloads"]}
        self.assertEqual(versoes(self.inicial), {"relogio": "2.0", "relogio-legacy": "1.9"})
        self.assertEqual(versoes(self.atualizada), {"relogio-legacy": "1.9", "relogio": "2.1"})

    def test_legacy_nao_muda_e_os_cartoes_invertem(self):
        self.assertEqual(self.inicial["payloads"][1], self.atualizada["payloads"][0])
        self.assertEqual(self.atualizada["payloads"][0]["id"], "relogio-legacy")
        self.assertNotEqual(self.inicial["payloads"][0]["checksum"],
                            self.atualizada["payloads"][1]["checksum"])

    def test_campos_ausentes(self):
        for campo in CAMPOS:
            with self.subTest(campo=campo):
                edicao, _ = amostras()
                del edicao["payloads"][0][campo]
                with self.assertRaisesRegex(ValueError, campo):
                    validar(edicao)

    def test_recusa_duplicados(self):
        for campo in ("id", "filename"):
            with self.subTest(campo=campo):
                edicao, _ = amostras()
                a, b = edicao["payloads"]
                b[campo] = a[campo]
                with self.assertRaisesRegex(ValueError, "repetido"):
                    validar(edicao)

    def test_recusa_chave_reservada(self):
        self.inicial["payloads"][0]["id"] = "pldmgr"
        with self.assertRaisesRegex(ValueError, "reservado"):
            validar(self.inicial)

    def test_recusa_arquivo_inadequado(self):
        for nome in ("relogio.bin", "../x.elf", "relogio.elf.txt"):
            with self.subTest(nome=nome):
                self.inicial["payloads"][0]["filename"] = nome
                with self.assertRaisesRegex(ValueError, "Nome de arquivo"):
                    validar(self.inicial)

    def test_recusa_origem_fora_da_amostra(self):
        self.inicial["payloads"][0]["source"] = "https://outro.invalid/"
        with self.assertRaisesRegex(ValueError, "fictícios"):
            validar(self.inicial)

    def test_recusa_checksum_alterado(self):
        self.inicial["payloads"][0]["checksum"] = "a" * 64
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            validar(self.inicial)

    def test_previa_independente_contem_as_duas_edicoes(self):
        esperado = [self.inicial, self.atualizada]
        html = pagina(esperado).decode("utf-8")
        bloco = re.search(r'<script type="application/json" id="dados">(.*?)</script>', html)
        self.assertIsNotNone(bloco)
        self.assertEqual(json.loads(bloco.group(1)), esperado)
        self.assertNotIn("__EDICOES_DE_TESTE__", html)
        self.assertNotRegex(html, r'(?:href|src)="https?://')


class HTTPTeste(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = servidor()
        tarefa = threading.Thread(target=cls.http.serve_forever, daemon=True)
        tarefa.start()
        cls.addClassCleanup(cls.http.server_close)
        cls.addClassCleanup(tarefa.join, 3)
        cls.addClassCleanup(cls.http.shutdown)

    def obter(self, rota, edicao="inicial"):
        cliente = HTTPConnection("127.0.0.1", self.http.server_port, timeout=4)
        try:
            cliente.request("GET", rota, headers={"X-Edicao-Demo": edicao})
            resposta = cliente.getresponse()
            return resposta.status, resposta.getheader("Content-Type"), resposta.read()
        finally:
            cliente.close()

    def test_apenas_local_e_sem_binarios(self):
        self.assertEqual(self.http.server_address[0], "127.0.0.1")
        self.assertEqual(self.obter("/")[0], 200)
        for caminho in ("/relogio.elf", "/relogio-legacy.elf", "/demo.py", "/.git/config"):
            with self.subTest(caminho=caminho):
                self.assertEqual(self.obter(caminho)[0], 404)

    def test_url_unica_nas_duas_edicoes(self):
        inicial, atualizada = amostras()
        for nome, esperado in (("inicial", inicial), ("atualizada", atualizada), ("inicial", inicial)):
            status, tipo, corpo = self.obter("/payloads.json", nome)
            self.assertEqual(status, 200)
            self.assertEqual(tipo, "application/json; charset=utf-8")
            self.assertEqual(json.loads(corpo), esperado)
            self.assertEqual(json.loads(corpo)["name"], NOME)


if __name__ == "__main__":
    unittest.main()
