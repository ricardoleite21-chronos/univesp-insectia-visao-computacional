![InsectIA Lab — visão computacional em sala de aula](assets/banner.svg)

![Python](assets/python.svg) ![Flask](assets/flask.svg) ![OpenCV](assets/opencv.svg) ![Dados sintéticos](assets/sintetico.svg) ![Execução local](assets/local.svg) [![InsectIA quality](https://github.com/ricardoleite21-chronos/univesp-insectia-visao-computacional/actions/workflows/quality.yml/badge.svg)](https://github.com/ricardoleite21-chronos/univesp-insectia-visao-computacional/actions/workflows/quality.yml)

# InsectIA Lab V2 | Visão computacional

**Releitura autoral individual** de uma proposta acadêmica coletiva da UNIVESP. O laboratório ensina o percurso imagem → pré-processamento → classificação → abstenção. Reconhece cinco categorias de **ilustrações sintéticas**: borboleta, gafanhoto, joaninha, libélula e mosquito. Não identifica espécies ou comprova desempenho em fotos de campo.

## Trabalho acadêmico — UNIVESP

**Identificação de insetos via aprendizado de máquina** (2023), trabalho coletivo do curso de Ciência de Dados da UNIVESP. O documento de 22 páginas identifica-se na folha de rosto como pré-projeto de pesquisa submetido à disciplina Trabalho de Conclusão de Curso; Ricardo confirma que este é o seu documento de TCC. A autoria coletiva e o conteúdo original estão preservados.

[Consultar o documento acadêmico (PDF, 22 páginas)](docs/tcc-univesp-identificacao-de-insetos-2023.pdf)

A V2 é uma implementação didática individual distinta do modelo acadêmico original, não uma reprodução de seus resultados.

## Executar no Windows ou Linux, sem Docker

Tenha Python 3.12. Para iniciar, execute `iniciar-windows.bat` no Windows ou `bash iniciar-linux.sh` no Linux; o navegador deve ser aberto em http://127.0.0.1:8000. Alternativamente, no Windows (Prompt de Comando):

```bat
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q
.venv\Scripts\python app.py
```

No Linux, use `python3.12` para criar o ambiente e `.venv/bin/python` no lugar de `.venv\Scripts\python`. Abra **http://127.0.0.1:8000**. Use os botões **Testar** para experimentar os cinco desenhos no classificador, ou baixe um exemplo e carregue-o no formulário. O serviço também recebe multipart com campo `imagem` em `POST /api/classificar`.

## O que foi otimizado

| Fluxo original consultado | Releitura entregue |
|---|---|
| React, API Django e persistência de imagens/status ligada a e-mail | Um processo local, sem cadastro, e-mail, banco ou integração externa |
| Distribuição de pesos e imagens cuja licença não foi localizada no ZIP | Ilustrações geradas pelo próprio código; nenhum peso, foto ou código original redistribuído |
| Classes de insetos e de folhas no mesmo diretório | Cinco categorias didáticas de insetos apenas; escopo explicitamente distinto de identificação de espécies |
| Resultado categórico | Web e API informam “Inconclusivo” quando aparência é ambígua ou fora do padrão; distância não é probabilidade |

Não houve benchmark entre versões; otimização significa simplificação operacional, não ganho percentual de velocidade ou acurácia.

## Segurança e validação V2

OpenCV Headless e NumPy substituem Pillow; Flask continua sendo a interface. A V2 valida assinatura, dimensões, CRC e animação de PNG e cabeçalhos JPEG antes da decodificação, limita tamanho e não persiste o upload. O portal está vinculado ao loopback e usa cabeçalhos de segurança; não é um serviço de produção.

A validação local em Python 3.12 inclui **28 testes, 100% de cobertura de instruções (211/211)**, análise estática Bandit e auditoria de dependências sem vulnerabilidades conhecidas na data de revisão. O status da validação remota é apresentado pelo badge do GitHub Actions no topo. Consulte também o [relatório de validação local](docs/validacao-v2.md).

Para repetir: `python -m coverage run --source=app,modelo,avaliar -m pytest -q -W error`, depois `python -m coverage report -m --fail-under=100` e `python -m pip_audit --local`.

## Validação dos desenhos

`python avaliar.py` gera matriz em JSON. Nesta execução, **150 de 150 desenhos sintéticos** de sementes separadas foram classificados como o rótulo esperado (30 por classe, sem abstenção nesse lote); uma imagem uniforme foi rejeitada no teste da API. Treino e avaliação compartilham o mesmo gerador. **Esse número mede só consistência de regressão controlada:** não valida novas fontes visuais, não prova qualidade biológica e não se compara ao modelo original.

[Metodologia e limites](docs/metodo.md) · [Proveniência e licença](docs/proveniencia.md)
