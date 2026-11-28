# Como contribuir com o DIAB-READ

O projeto foi desenvolvido em grupo para a disciplina de Tópicos em Big Data com Python.

## Preparação

1. Leia o `README.md` e `COMO_EXECUTAR.txt`.
2. Instale as dependências em ambiente virtual.
3. Execute `python -m pytest tests -q` antes de enviar alterações.
4. Não envie dados brutos, pastas `.venv/`, resultados em `reports/` ou modelos de `models/`.

## Sugestão de fluxo colaborativo

- Use uma branch por tarefa: `feature/graficos`, `fix/download-uci`, `docs/explicacoes`.
- Faça alterações pequenas, escreva commits descritivos e abra um Pull Request.
- Peça a revisão de outro integrante antes de integrar mudanças em `main`.
- Não inclua chaves, senhas ou dados de pacientes.

## Convenção de commits (exemplos)

- `feat: adiciona novo gráfico de readmissões`
- `fix: corrige tratamento de categorias ausentes`
- `docs: melhora instruções de execução`
- `test: adiciona testes para divisão por paciente`
- `refactor: organiza funções do pré-processamento`

## Resultados experimentais

Os modelos e métricas devem ser gerados novamente após o clone com a base oficial UCI. Não modifique a metodologia apenas para inflar a acurácia; registre qualquer comparação e suas limitações.
