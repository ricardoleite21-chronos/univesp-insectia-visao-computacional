![InsectIA Lab — visão computacional em sala de aula](assets/banner.svg)

![Python](assets/python.svg) ![Flask](assets/flask.svg) ![Pillow](assets/pillow.svg) ![Dados sintéticos](assets/sintetico.svg) ![Execução local](assets/local.svg)

# InsectIA Lab | Visão computacional

**Releitura autoral individual** de uma proposta acadêmica coletiva da UNIVESP. O laboratório ensina o percurso imagem → pré-processamento → classificação → abstenção. Reconhece cinco categorias de **ilustrações sintéticas**: borboleta, gafanhoto, joaninha, libélula e mosquito. Não identifica espécies ou comprova desempenho em fotos de campo.

## Executar no Windows ou Linux, sem Docker

Tenha Python 3.12. No Windows (Prompt de Comando):

```bat
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m unittest -v
.venv\Scripts\python app.py
```

No Linux, use `python3.12` para criar o ambiente e `.venv/bin/python` no lugar de `.venv\Scripts\python`. Abra **http://127.0.0.1:8000**. Baixe uma amostra do próprio portal e carregue no formulário. O serviço também recebe multipart com campo `imagem` em `POST /api/classificar`.

## O que foi otimizado

| Fluxo original consultado | Releitura entregue |
|---|---|
| React, API Django e persistência de imagens/status ligada a e-mail | Um processo local, sem cadastro, e-mail, banco ou integração externa |
| Distribuição de pesos e imagens cuja licença não foi localizada no ZIP | Ilustrações geradas pelo próprio código; nenhum peso, foto ou código original redistribuído |
| Classes de insetos e de folhas no mesmo diretório | Cinco categorias didáticas de insetos apenas; escopo explicitamente distinto de identificação de espécies |
| Resultado categórico | Web e API informam “Inconclusivo” quando aparência é ambígua ou fora do padrão; distância não é probabilidade |

Não houve benchmark entre versões; otimização significa simplificação operacional, não ganho percentual de velocidade ou acurácia.

## Validação

`python avaliar.py` gera matriz em JSON. Nesta execução, **150 de 150 desenhos sintéticos** de sementes separadas foram classificados como o rótulo esperado (30 por classe, sem abstenção nesse lote); uma imagem uniforme foi rejeitada no teste da API. Treino e avaliação compartilham o mesmo gerador. **Esse número mede só consistência de regressão controlada:** não valida novas fontes visuais, não prova qualidade biológica e não se compara ao modelo original.

[Metodologia e limites](docs/metodo.md) · [Proveniência e licença](docs/proveniencia.md)
