# PS5 Essential Payloads

**Etapa 1 · Catálogo fictício para testes locais.** A prévia permite comparar duas edições do mesmo catálogo e observar o que acontece com os favoritos quando a ordem dos itens muda.

## Experimente a prévia

1. Se recebeu o ZIP, extraia a pasta. Abra **previa.html** com dois cliques.
2. Marque a estrela do **Relógio Legacy**.
3. Clique em **Simular atualização**. O cartão Legacy passa para a primeira posição e mantém a estrela. O Relógio atual passa de 2.0 para 2.1.
4. Use **Ver JSON** para comparar os identificadores. Volte à versão 2.0 para repetir o ensaio.

As estrelas duram enquanto a página estiver aberta. O HTML exportado contém as duas amostras e funciona sem servidor. O arquivo em `web/` é o modelo usado pelo gerador.

| Entrada | ID | Antes | Depois | Firmware fictício |
| --- | --- | --- | --- | --- |
| Relógio | `relogio` | 2.0 | 2.1 | 9.00 |
| Relógio Legacy | `relogio-legacy` | 1.9 | 1.9 | 8.00 |

## O que está sendo validado

O [formato documentado pelo PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md#field-reference) serviu de referência para os campos. Este ensaio testa uma simulação própria no computador. A leitura e os favoritos no aplicativo real ainda precisam de confirmação.

- `tests/fixtures/inicial.json` contém a edição inicial.
- `tests/fixtures/atualizacao.json` contém a edição posterior com os cartões em ordem inversa.
- `src/catalogo.py` verifica os campos, nomes, datas, identificadores e as etiquetas de teste.
- `demo.py` gera o HTML ou serve as amostras somente em `127.0.0.1`.
- `tests/test_etapa1.py` verifica as amostras, erros de entrada, a exportação e a resposta HTTP.

Todos os endereços de arquivos apontam para `amostra.invalid`. Não há binários, instalação no console ou consultas às fontes dos cartões. Para testar o campo de integridade, cada SHA-256 corresponde a uma linha de texto formada pelo ID, um hífen, a versão e uma quebra de linha LF. Esses valores valem apenas para as amostras.

## Como repetir os testes

Use Python 3.10 ou superior, sem instalar pacotes externos. Na pasta do projeto, execute no terminal

```powershell
python -B -m unittest discover -s tests -v
```

Para testar a prévia por HTTP, execute

```powershell
python -B demo.py
```

Abra o endereço que o terminal mostrar. O servidor escolhe uma porta local disponível a cada início. O caminho `/payloads.json` entrega a edição inicial. Só o simulador envia o cabeçalho de teste `X-Edicao-Demo` com valor `atualizada` para pedir a outra edição pelo mesmo caminho. Use **Ctrl+C** para encerrar.

Para gerar uma prévia independente a partir do código-fonte, use um nome de arquivo novo. O gerador preserva arquivos já existentes.

```powershell
python -B demo.py --exportar previa.html
```

## Limites desta etapa

Esta edição não publica no GitHub e não contém automação de lançamentos, cópias de segurança ou projetos reais. A simulação representa somente o ensaio de leitura e identidade do plano de desenvolvimento.
