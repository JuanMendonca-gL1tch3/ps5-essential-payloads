# PS5 Essential Payloads

[Consultar o catálogo](https://juanmendonca-gl1tch3.github.io/ps5-essential-payloads/) · [Sugerir um projeto](https://github.com/JuanMendonca-gL1tch3/ps5-essential-payloads/issues/new?template=sugestao.yml)

## Fonte para o PS5 Payload Manager

Em **Adicionar nova fonte**, cole o endereço abaixo.

```text
https://juanmendonca-gl1tch3.github.io/ps5-essential-payloads/payloads.json
```

| Aplicativo | Versão e publicação do autor | Observações |
| --- | --- | --- |
| BrowserPS5 | [v1.0.0-rc17](https://github.com/ramalhoboss/BrowserPS5/releases/tag/v1.0.0-rc17) | Instalador do navegador. O autor relata teste no firmware 13.60. |
| EVO Media Player | [v0.7.0](https://github.com/sainsaji/EVO-PLAYER-PS5/releases/tag/v0.7.0) | Instalador do reprodutor de mídia. Esta é a versão mais recente que encontramos com instalador `.elf` avulso. Há edições mais novas em outros formatos. |

Os downloads vêm diretamente das publicações dos autores. O SHA-256 permite conferir se o arquivo corresponde ao que foi revisado. Essa comparação não garante segurança nem compatibilidade com o seu firmware.

## Referências iniciais

O catálogo reúne 31 fichas. As cinco referências originais permanecem no início. As 26 seguintes seguem a ordem da seleção complementar, sem repetir nanoDNS e nexHEN. A ordem serve para consulta.

| Nome | Categoria |
| --- | --- |
| Autoloader | Automação |
| kstuff | Sistema |
| nanoDNS | Rede |
| nexHEN | Homebrew |
| ShadowMount | Armazenamento |

Autoloader é um termo genérico. ShadowMountPlus e a variante nexHEN (XOM Fix 14.x) têm fichas próprias. As categorias são editoriais e podem ser revistas pela comunidade.

## Como participar

Procure propostas em [Issues](https://github.com/JuanMendonca-gL1tch3/ps5-essential-payloads/issues). Para votar, use 👍 na primeira mensagem. Para iniciar um pedido, escolha **New issue** e **Sugerir um utilitário**. Veja os [critérios de revisão](CONTRIBUTING.md).

## Ferramentas complementares

**PS5 Dump Forge** consta no índice como ferramenta de computador. No site, use o filtro **Ferramenta de PC** para consultá-la.

## Dados e manutenção

O [registro editorial](catalogo/projetos.json) alimenta a página e o [JSON de consulta](docs/catalogo.json). A lista `itens` reúne as 31 fichas informativas. Somente a [fonte do Manager](public/payloads.json) usa a lista `payloads` do [formato de repositórios personalizados](https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md).

O GitHub Pages publica a pasta `docs/` da branch `main`. O gerador valida os dados da fonte com a [seleção aprovada](src/fonte.py) e grava `docs/payloads.json`. Antes de enviar qualquer revisão, gere os arquivos e rode os testes locais.

Para reproduzir a edição localmente, use Python 3.10 ou superior. Os testes usam a biblioteca padrão e uma conexão temporária em `127.0.0.1`.

```powershell
python -B -m src.edicao --gerar
python -B -m unittest discover -s tests -v
python -B -m src.edicao
```

A [demonstração de favoritos](DEMO.md) usa dados fictícios. Ela não representa testes no aplicativo real.

Projeto independente, sem vínculo com a Sony Interactive Entertainment.
