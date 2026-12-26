# PS5 Essential Payloads

[Consultar o catálogo](https://juanmendonca-gl1tch3.github.io/ps5-essential-payloads/) · [Índice JSON](https://juanmendonca-gl1tch3.github.io/ps5-essential-payloads/catalogo.json) · [Sugerir um projeto](https://github.com/JuanMendonca-gL1tch3/ps5-essential-payloads/issues/new?template=sugestao.yml)

Catálogo independente de referências de homebrew para PS5. A página permite pesquisar por nome e descrição, filtrar por categoria e consultar os mesmos dados em JSON.

**Escopo desta edição.** As fichas são informativas. Não incluem arquivos, links de execução, instruções de desbloqueio ou uma fonte de downloads para o PS5 Payload Manager. A presença de um nome não certifica compatibilidade, autoria ou segurança.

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

O [registro editorial](catalogo/projetos.json) alimenta a página e o [JSON de consulta](docs/catalogo.json). A lista `itens` contém os campos `id`, `nome`, `categoria` e `resumo`. Cada alteração aprovada fica no histórico do Git.

O GitHub Pages publica a pasta `docs/` da branch `main`. A demonstração e o índice técnico vazio ficam fora do site. Antes de enviar qualquer revisão, gere os arquivos e rode os testes locais.

Para reproduzir a edição localmente, use Python 3.10 ou superior. Os testes usam a biblioteca padrão e uma conexão temporária em `127.0.0.1`.

```powershell
python -B -m src.edicao --gerar
python -B -m unittest discover -s tests -v
python -B -m src.edicao
```

A [demonstração de favoritos](DEMO.md) usa dados fictícios. Ela não representa testes no aplicativo real.

Projeto independente, sem vínculo com a Sony Interactive Entertainment.
