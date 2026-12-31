# Relatório de validação V2 — 30/12/2026 (BRT)

| Verificação | Resultado local |
|---|---|
| Ambiente | Python 3.12.16, Linux |
| Testes funcionais | 28/28 (100%) |
| Cobertura de instruções | 211/211 (100%): app.py 51, modelo.py 156, avaliar.py 4 |
| Avaliação sintética | 150/150, 30 por categoria; 0 abstenções no lote de regressão |
| Testes HTTP em loopback | Página, CSS, PNG, API multipart, formulário, teste direto de amostra e erro 400 aprovados |
| Bandit | Nenhum problema identificado; justificativa explícita para aleatoriedade determinística de ilustração (B311) |
| pip-audit | Nenhuma vulnerabilidade conhecida reportada na data da auditoria |
| pip check | Dependências compatíveis |
| Pillow | Removido; substituído por OpenCV Headless e NumPy |
| GitHub Actions | Workflow preparado para Python 3.12 e ações Node.js 24; execução remota pendente |
| Windows e validação visual no navegador | Não executados neste ambiente |

A avaliação mede exclusivamente consistência das ilustrações produzidas pelo gerador. Não representa qualidade de classificação de insetos reais, identificação taxonômica ou equivalência com o trabalho acadêmico coletivo. Nenhum material privado original do grupo foi incorporado. A aplicação é um laboratório local, não um serviço de produção.

## Reproduzir

```sh
python -m pip install -r requirements-dev.txt
python -m coverage run --source=app,modelo,avaliar -m pytest -q -W error
python -m coverage report -m --fail-under=100
python -m bandit app.py modelo.py avaliar.py
python -m pip_audit --local
python -m pip check
python avaliar.py
```
