# Método e limites

A partir de desenhos próprios, 28 variações por categoria com sementes 1000–1027 formam a referência do vizinho mais próximo. A avaliação usa sementes 3000–3029 e os exemplos web usam sementes 5800–5804. Não é separação por domínio; as silhuetas-base permanecem as mesmas.

1. Verificar formato real, tamanho comprimido (2 MiB), imagem estática, dimensões de 24–2.500 px e leitura completa.
2. Respeitar orientação EXIF em JPEG, compor transparência sobre fundo branco, transformar em cinza, limitar resolução e isolar pixels escuros pelo ponto médio do contraste.
3. Preservar proporção, centralizar forma em 24 × 24 e comparar distância quadrática média com exemplos determinísticos em cache.
4. Distância acima de 0,14 ou margem inferior a 0,018 produz abstenção. São limites heurísticos; não houve calibração externa.

Formas sobre fundo escuro, ruído, oclusão, múltiplos objetos ou fotos de campo podem produzir resultados incorretos. Distância e margem não medem probabilidade. Não use para decisões clínicas, agrícolas ou ambientais. O código não incorpora plano de captura, coleta ou datas do pré-projeto original.

A aplicação recebe o arquivo localmente, em memória. Não grava o upload nem o envia a terceiros, mas esse desenho não é garantia sobre logs da infraestrutura ou cópias no dispositivo. Não hospede a demonstração nem a exponha à rede.

Uma extensão com fotos exige licenças verificadas por imagem, trilha de autoria, divisão por fonte ou observação para evitar vazamento, validação em campo separado e nova calibração. Esta versão não inclui importação nem treina esse conjunto.

**Evidência V2:** 28 testes automatizados, 211/211 instruções cobertas, 150/150 desenhos sintéticos classificados corretamente e auditoria sem vulnerabilidades conhecidas. O portal local permite teste direto por categoria. O teste HTTP real confirmou página, CSS, upload, API, botões de exemplo e rejeição de arquivos ausentes. A validação visual em navegador e a execução remota do CI ainda estão pendentes. O decodificador é OpenCV, com verificação de estrutura anterior à leitura, e não há uso de Pillow.
