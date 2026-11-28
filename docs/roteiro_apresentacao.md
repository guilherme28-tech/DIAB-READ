# Roteiro de apresentação para cinco integrantes

**Duração sugerida:** 12–15 minutos, ajustar conforme orientação do professor.  
**Objetivo:** explicar cada etapa do projeto sem afirmar que o modelo tem validade clínica.

## Integrante 1: Fábio Guilherme de Lima Monteiro — problema, contexto e objetivo (2 minutos)

> "Nosso projeto investiga a readmissão hospitalar de pacientes com diabetes. A base pública que usamos reúne 101.766 encontros de 130 hospitais e redes de saúde dos Estados Unidos, entre 1999 e 2008. Cada registro é uma internação. Queremos classificar a variável `readmitted` em três categorias: retorno antes de 30 dias, retorno depois de 30 dias e nenhum retorno registrado. A aplicação é acadêmica e visa compreender padrões dos dados."

**Mostrar:** primeira parte da interface, contexto e variável-alvo.

## Integrante 2: João Filipe Monteiro Rocha — base e análise exploratória (2–3 minutos)

> "Antes de usar qualquer modelo, precisamos entender a base. Conferimos o número de colunas, a distribuição da variável-alvo, a ausência de informações e possíveis outliers. O arquivo original utiliza `?` para informações desconhecidas. Alguns dados, como peso, têm muitos registros ausentes e exigem justificativa antes da modelagem. Na interface, conseguimos selecionar cada atributo e visualizar sua relação com a readmissão."

**Mostrar:** terceira parte, distribuição do alvo e gráfico de `number_inpatient` por classe. **Usar números calculados** somente após treino.

## Integrante 3: Matheus Rhyan Mota Barros — escolha das features e pré-processamento (2–3 minutos)

> "Nós justificamos a seleção dos atributos, descartando identificadores e algumas variáveis muito incompletas ou sensíveis. Agrupamos códigos de diagnósticos e aplicamos transformação logarítmica, imputação e codificação categórica. Essas transformações são aprendidas apenas com dados de treino. Como um paciente pode aparecer em várias internações, separamos os conjuntos por identificador de paciente para evitar vazamento."

**Mostrar:** segunda parte, fluxograma e tabela de seleção.

## Integrante 4: Vinícius Gabriel Fonsêca Magalhães — treinamento, cross-validation e Grid Search (2–3 minutos)

> "Comparamos Regressão Logística, Árvore de Decisão e Floresta Aleatória. Em vez de escolher arbitrariamente um conjunto de hiperparâmetros, utilizamos Grid Search com validação cruzada de três divisões, preservando o agrupamento por paciente. A métrica principal foi F1 macro porque nossas três classes não têm a mesma frequência. O melhor modelo é selecionado pela validação cruzada, antes de examinar o teste."

**Mostrar:** linha de modelagem do fluxograma e tabela de melhores hiperparâmetros.

## Integrante 5: Roberto Bezerra Magalhães Junior — resultados, limites e conclusão (3–4 minutos)

> "Finalmente, avaliamos os modelos no conjunto de teste reservado, mostrando F1 macro, acurácia, AUROC e matriz de confusão. É importante olhar separadamente para a classe de retorno em menos de 30 dias, pois ela pode ser mais difícil de identificar. Nossos gráficos mostram padrões e associações, não causas. Esta base é histórica e não validamos os modelos para uso com pacientes atuais. Concluímos que a principal contribuição do trabalho é um processo reproduzível de ciência de dados, que vai desde a análise do problema até a avaliação crítica das previsões."

**Mostrar:** quarta parte, F1 macro, matriz de confusão e ROC de cada modelo. **Substituir esta fala pelos valores reais** quando forem calculados.

## Perguntas que o professor pode fazer

- **Por que a base não está pronta para ML?** Porque possui faltantes, atributos categóricos, identificadores, diagnósticos codificados e decisões de seleção a justificar.
- **Por que multiclasse?** Porque o alvo original da planilha contém três categorias, e preservar a distinção faz parte do objetivo.
- **Por que não usar somente acurácia?** Ela pode ocultar desempenho ruim na classe `<30`; F1 macro dá peso igual às classes.
- **Para que serve o Grid Search?** Compara combinações de hiperparâmetros com validação cruzada dentro do treino.
- **O que evita vazamento de dados?** Separação por paciente e transformações de dados ajustadas dentro de cada fold.
- **Por que eliminar `weight` e IDs?** Peso é muito incompleto; IDs não representam uma causa clínica e facilitam memorização indevida.
- **Por que não remover todos os outliers?** Extremos de histórico hospitalar podem ser reais, então somente identificamos e transformamos contagens.
- **Pode ser usado pelo hospital amanhã?** Não. Precisaria de validação externa e temporal, auditoria de vieses e avaliação clínica.
- **O modelo com maior acurácia é o melhor?** Não necessariamente. Escolhemos o melhor por F1 macro na validação cruzada e discutimos métricas por classe.

## Antes da apresentação

1. Nomes dos cinco integrantes preenchidos. Confirmar os períodos acadêmicos e se a composição atende à diretriz.
2. Confirmar que modelos escolhidos foram abordados na disciplina.
3. Rodar treinamento sem `--quick` nos CSVs oficiais.
4. Gerar o relatório DOCX atualizado, ensaiar a navegação pelas quatro abas e conferir conexão com o projetor.
5. Nunca apresentar uma métrica sem ter visto a saída de `reports/resultados.json`.
