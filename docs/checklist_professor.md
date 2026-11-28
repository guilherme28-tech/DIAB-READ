# Checklist de adequação às 13 etapas do professor

Data prevista da apresentação: **30/11/2026**.

| Nº | Exigência na diretriz | Status / evidência |
|---|---|---|
| 1 | Exatamente 5 estudantes; diversidade de períodos | **Parcial:** os cinco nomes constam no projeto; confirmar os períodos acadêmicos (a diretriz exige diversidade) |
| 2 | Um integrante preenche formulário por equipe | **Pendente:** organização administrativa |
| 3 | Problema real, base pública não preparada, target de classificação | **Atendido no planejamento:** UCI #296, CSV bruto, readmitted multiclasse |
| 4 | Acompanhamento de 31/08/2026 com contexto e dimensões | **Conferir com equipe:** data já passou; resumo da planilha contém os dados de apresentação |
| 5 | Análise de valores ausentes, outliers, irrelevância | **Código pronto:** `src/data.py`; resultados aguardam CSV e execução |
| 6 | Seleção metodologicamente justificada de variáveis | **Código e justificativa prontos:** `feature_selection`, JSON pós-treino |
| 7 | Gráfico de cada variável relacionado ao alvo | **Interface pronta:** seletor permite plotar cada atributo, sem gerar centenas de gráficos estáticos |
| 8 | Pré-processamento justificado | **Código pronto:** Pipeline com imputação, log1p, escala e One-Hot |
| 9 | Modelos de sala, cross-validation, Grid Search, métricas | **Código pronto:** três modelos comuns; confirmar se exatamente estes foram vistos em sala; métricas reais aguardam treino |
| 10 | Teste, AUROC, F1, sensibilidade, especificidade etc. | **Código pronto:** F1, AUC multiclasse, acurácia, precisão, sensibilidade, matriz. Especificidade por classe calculada automaticamente a partir da matriz |
| 11 | Interface em quatro partes e fluxograma autoral Draw.io | **Pronta:** `app.py`, `docs/fluxograma.svg`, `docs/fluxograma.drawio`; resultados aguardam CSV |
| 12 | Documento com Introdução, Metodologia, Resultados, Referências | **Relatório DOCX inicial pronto:** seção Resultados atualiza após treino via `scripts/gerar_relatorio.py` |
| 13 | Apresentação de todos os integrantes em 30/11/2026 | **Preparação pronta:** roteiro de 5 falas; exige presença e ensaio da equipe |

**Importante:** a diretriz recomenda utilizar os modelos vistos em sala. Como a lista exata não foi fornecida, os três modelos estão sujeitos à confirmação do professor. As atividades administrativas e o treinamento final precisam ser realizados pelos integrantes.

**Materiais de apoio adicionados:** slides editáveis em `docs/Apresentacao_DIAB_READ.pptx`, demonstração e perguntas em `docs/PLANO_DE_DEMONSTRACAO.md`. Word e PDF são atualizados no mesmo comando após o treinamento.
