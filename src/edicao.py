"""Gera a edição editorial de consulta e verifica a separação dos dados de teste."""
import argparse
import json
import re
import unicodedata
from html import escape
from pathlib import Path

from .catalogo import NOME, RAIZ, _sem_repeticao
from .fonte import validar_fonte

INICIAIS = ("autoloader", "kstuff", "nanodns", "nexhen", "shadowmount")
CAMPOS = {"id", "nome", "categoria", "resumo"}


def carregar(arquivo):
    return json.loads(arquivo.read_text(encoding="utf-8"), object_pairs_hook=_sem_repeticao)


def identificador(nome):
    texto = unicodedata.normalize("NFKD", nome.casefold()).encode("ascii", "ignore").decode()
    return "-".join(re.findall(r"[a-z0-9]+", texto))


def conferir(itens):
    if not isinstance(itens, list):
        raise ValueError("Lista de referências inválida.")
    ids = set()
    for item in itens:
        if not isinstance(item, dict) or set(item) != CAMPOS:
            raise ValueError("A ficha aceita apenas ID, nome, categoria e resumo.")
        for valor in item.values():
            if (not isinstance(valor, str) or not 0 < len(valor.strip()) <= 240 or
                    any(x in valor.casefold() for x in ("://", "www.", ".elf", ".bin", "amostra.invalid"))):
                raise ValueError("Apenas texto editorial é aceito.")
        chave = item["id"]
        if chave in ids or not chave or chave != identificador(item["nome"]):
            raise ValueError("Identificador duplicado ou divergente.")
        ids.add(chave)
    if tuple(item["id"] for item in itens[:len(INICIAIS)]) != INICIAIS:
        raise ValueError("Preserve as cinco referências iniciais na ordem original.")
    # A posição no registro editorial define a ordem de leitura, inclusive no JSON.
    return itens


def desenhar(item):
    chave, nome, categoria, resumo = (escape(item[k]) for k in ("id", "nome", "categoria", "resumo"))
    return (
        f'<article id="{chave}" data-categoria="{categoria}">'
        f'<div class="icon">{nome[0].upper()}</div>'
        f'<div class="entry"><div class="head"><h2>{nome}</h2>'
        f'<span class="tag">{categoria}</span></div><p>{resumo}</p></div></article>'
    )


def artefatos(raiz: Path = RAIZ):
    itens = conferir(carregar(raiz / "catalogo/projetos.json"))
    fonte = validar_fonte(carregar(raiz / "public/payloads.json"), itens)
    indice = {"name": NOME, "tipo": "referencias", "itens": itens}
    modelo = (raiz / "web/indice.html").read_text(encoding="utf-8")
    if modelo.count("<!-- FICHAS -->") != 1 or modelo.count("<!-- TOTAL -->") != 1:
        raise ValueError("Modelo de página incompleto.")
    pagina = modelo.replace("<!-- TOTAL -->", str(len(itens)))
    pagina = pagina.replace("<!-- FICHAS -->", "\n".join(map(desenhar, itens)))
    return {"payloads.json": json.dumps(fonte, ensure_ascii=False, indent=2) + "\n",
            "catalogo.json": json.dumps(indice, ensure_ascii=False, indent=2) + "\n",
            "index.html": pagina}


def validar_edicao(raiz: Path = RAIZ):
    pasta = raiz / "docs"
    esperado = artefatos(raiz)
    for caminho in pasta.iterdir():
        if caminho.is_symlink() or not caminho.is_file() or caminho.name not in {*esperado, ".nojekyll"}:
            raise ValueError(f"Arquivo fora da edição aprovada: {caminho.name}")
    for nome, texto in esperado.items():
        if (pasta / nome).read_text(encoding="utf-8") != texto:
            raise ValueError(f"{nome} diverge do registro editorial.")
    modelo = raiz / ".github/ISSUE_TEMPLATE/sugestao.yml"
    if not modelo.is_file() or "👍" not in modelo.read_text(encoding="utf-8"):
        raise ValueError("Formulário de sugestões ausente ou incompleto.")
    return carregar(pasta / "catalogo.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gerar", action="store_true", help="Atualizar a página e o índice editorial")
    if parser.parse_args().gerar:
        for nome, texto in artefatos().items():
            (RAIZ / "docs" / nome).write_text(texto, encoding="utf-8", newline="\n")
    dados = validar_edicao()
    total = len(carregar(RAIZ / "docs/payloads.json")["payloads"])
    print(f"{len(dados['itens'])} referências e {total} aplicativos validados.")
