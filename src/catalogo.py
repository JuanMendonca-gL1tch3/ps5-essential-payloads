"""Verifica as duas amostras da etapa 1. Não consulta as URLs dos itens."""
import hashlib
import json
import re
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NOME = "PS5 Essential Payloads"
ORIGEM = "https://amostra.invalid"
LIMITE = 16 * 1024 * 1024
CAMPOS = (
    "id", "name", "filename", "url", "version", "last_update",
    "description", "category", "author", "source", "checksum",
)


def _sem_repeticao(pares):
    obj = {}
    for chave, valor in pares:
        if chave in obj:
            raise ValueError(f"Chave repetida no JSON: {chave}")
        obj[chave] = valor
    return obj


def validar(dados):
    """Confere o contrato mais restrito desta demonstração local."""
    if not isinstance(dados, dict) or dados.get("name") != NOME:
        raise ValueError("Nome de catálogo ausente ou inesperado")
    itens = dados.get("payloads")
    if not isinstance(itens, list) or not 1 <= len(itens) <= 4096:
        raise ValueError("A amostra requer de 1 a 4096 entradas")
    ids, arquivos = set(), set()
    for posicao, item in enumerate(itens, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Entrada inválida na posição {posicao}")
        for campo in CAMPOS:
            if not isinstance(item.get(campo), str) or not item[campo].strip():
                raise ValueError(f"Entrada {posicao}: confira {campo}")
        chave, arquivo = item["id"], item["filename"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", chave) or chave == "pldmgr":
            raise ValueError(f"Identificador inválido ou reservado: {chave}")
        if chave in ids or arquivo.casefold() in arquivos:
            raise ValueError(f"ID ou nome de arquivo repetido: {chave}")
        ids.add(chave)
        arquivos.add(arquivo.casefold())
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*\.elf", arquivo):
            raise ValueError(f"Nome de arquivo inválido: {arquivo}")
        versao = item["version"]
        if not re.fullmatch(r"[0-9]+\.[0-9]+", versao):
            raise ValueError("Versão inesperada na simulação")
        if date.fromisoformat(item["last_update"]).isoformat() != item["last_update"]:
            raise ValueError("Data fora do formato AAAA-MM-DD")
        if (item["url"] != f"{ORIGEM}/{versao}/{arquivo}"
                or item["source"] != f"{ORIGEM}/relogio"):
            raise ValueError("A amostra aceita apenas endereços fictícios")
        # O conteúdo de teste é uma linha de texto, nunca um executável.
        etiqueta = f"{chave}-{versao}\n".encode("utf-8")
        if item["checksum"] != hashlib.sha256(etiqueta).hexdigest():
            raise ValueError(f"SHA-256 da etiqueta de teste incorreto: {chave}")
    return dados


def ler(caminho):
    bruto = caminho.read_bytes()
    if len(bruto) > LIMITE:
        raise ValueError("JSON maior que 16 MiB")
    return validar(json.loads(bruto.decode("utf-8"), object_pairs_hook=_sem_repeticao))


def amostras():
    inicial = ler(RAIZ / "tests" / "fixtures" / "inicial.json")
    nova = ler(RAIZ / "tests" / "fixtures" / "atualizacao.json")
    antes, depois = ({p["id"]: p for p in d["payloads"]} for d in (inicial, nova))
    if antes.keys() != depois.keys() or set(antes) != {"relogio", "relogio-legacy"}:
        raise ValueError("A simulação precisa dos mesmos dois IDs nas duas leituras")
    if antes["relogio-legacy"] != depois["relogio-legacy"]:
        raise ValueError("A entrada Legacy foi alterada")
    if (antes["relogio"]["version"], depois["relogio"]["version"],
            antes["relogio-legacy"]["version"]) != ("2.0", "2.1", "1.9"):
        raise ValueError("Versões incompatíveis com o cenário da etapa 1")
    return inicial, nova
