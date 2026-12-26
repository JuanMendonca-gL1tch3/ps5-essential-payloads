"""Valida as fontes originais dos dois aplicativos de mídia e navegação."""
from datetime import date

from .catalogo import NOME


# Os hashes correspondem aos dois instaladores conferidos nesta edição.
APROVADOS = {
    "browserps5": (
        "ramalhoboss/BrowserPS5", "v1.0.0-rc17", "BrowserPS5.elf",
        "61a5cb6848dcb3c145c22e24a1433b66801d7770b8331f00b25a2fea3f80a575",
    ),
    "evo-media-player": (
        "sainsaji/EVO-PLAYER-PS5", "v0.7.0", "EVOPlayer-v0.7.0-InstallTile.elf",
        "829ace433cade99379d5ef79ed4aaefa14d6c04689a32a4edb89bccf6241aa65",
    ),
}


def validar_fonte(dados, referencias):
    if not isinstance(dados, dict) or dados.get("name") != NOME:
        raise ValueError("Nome da fonte inválido.")
    apps = dados.get("payloads")
    if not isinstance(apps, list) or not apps:
        raise ValueError("O PS5 Payload Manager precisa de ao menos uma entrada válida.")
    fichas = {item["id"]: item for item in referencias}
    vistos = set()
    for app in apps:
        if not isinstance(app, dict):
            raise ValueError("Entrada inválida.")
        for campo in ("id", "name", "filename", "url", "version", "checksum", "source",
                      "last_update", "description", "category", "author"):
            if not isinstance(app.get(campo), str) or not app[campo].strip():
                raise ValueError(f"Campo ausente ou vazio: {campo}")
        chave = app["id"]
        if chave in vistos or chave not in APROVADOS or chave not in fichas:
            raise ValueError("ID duplicado ou fora da seleção aprovada.")
        vistos.add(chave)
        repo, tag, arquivo, sha256 = APROVADOS[chave]
        if (app["name"] != fichas[chave]["nome"] or app["category"] != fichas[chave]["categoria"]
                or app["version"] != tag
                or date.fromisoformat(app["last_update"]).isoformat() != app["last_update"]):
            raise ValueError(f"{chave}: dados de edição inconsistentes.")
        origem = f"https://github.com/{repo}"
        if (app["source"] != origem or app["author"] != repo.split("/")[0]
                or app["filename"] != arquivo
                or app["url"] != f"{origem}/releases/download/{tag}/{arquivo}"):
            raise ValueError(f"{chave}: confira o arquivo e a origem.")
        if app["checksum"] != sha256:
            raise ValueError(f"{chave}: SHA-256 diferente do aprovado.")
    if vistos != APROVADOS.keys():
        raise ValueError("Falta um dos aplicativos da edição aprovada.")
    return dados
