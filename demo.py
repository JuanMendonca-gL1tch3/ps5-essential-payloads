"""Prévia local da etapa 1, com dados de texto e sem dependências externas."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from src.catalogo import RAIZ, amostras


def pagina(edicoes):
    modelo = (RAIZ / "web" / "previa.html").read_text(encoding="utf-8")
    dados = json.dumps(edicoes, ensure_ascii=False).replace("<", r"\u003c")
    return modelo.replace("__EDICOES_DE_TESTE__", dados).encode("utf-8")


def servidor():
    edicoes = amostras()
    html = pagina(edicoes)
    api = [json.dumps(d, ensure_ascii=False, indent=2).encode("utf-8") for d in edicoes]

    class Leitor(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                corpo, tipo = html, "text/html"
            elif self.path == "/payloads.json":
                # Cada aba pode simular uma nova leitura sem alterar o arquivo em disco.
                nova = self.headers.get("X-Edicao-Demo") == "atualizada"
                corpo, tipo = api[int(nova)], "application/json"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(corpo)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", 0), Leitor)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exportar", type=Path, help="Gerar uma prévia HTML independente")
    args = parser.parse_args()
    if args.exportar:
        if args.exportar.suffix.lower() != ".html":
            parser.error("Escolha um arquivo com extensão .html")
        conteudo = pagina(amostras())
        with args.exportar.open("xb") as destino:
            destino.write(conteudo)
        print(args.exportar.resolve())
        return
    with servidor() as http:
        base = f"http://127.0.0.1:{http.server_port}"
        print(f"Prévia: {base}/\nCatálogo: {base}/payloads.json\nCtrl+C para encerrar.", flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
