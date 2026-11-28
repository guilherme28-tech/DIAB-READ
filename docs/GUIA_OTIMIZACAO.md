# DIAB-READ — revisão e otimização metodológica (23/11/2026)

## 1. Descobertas na auditoria do projeto

- O arquivo `projeto_diabetes_readmissao-TopBigData.xlsx` é um resumo e dicionário, não o CSV clínico.
- A tarefa continua sendo multiclasse: `<30`, `>30`, `NO`.
- O projeto separa os registros **por paciente** antes de ajustar transformações e modelos, evitando vazamento por identidade.
- O Grid Search anterior buscava **apenas** `balanced` ou `balanced_subsample` para Árvore e Floresta. Isso pode piorar a acurácia global, mesmo que ajude a detectar a classe rara.
- Agora o perfil `otimizado` inclui a opção **sem pesos** (`class_weight=None`), além de profundidades e folhas mínimas diferentes.
- O painel agora apresenta uma baseline: sempre prever a classe mais frequente. Ela mostra quanto é possível acertar sem aprender nada útil.
- O resultado `acuracia_cv` é medido na mesma validação cruzada agrupada por paciente que o F1-macro. O melhor algoritmo é definido pela métrica escolhida na CV, **não** pelo teste final.
- O relatório e slides são atualizados pelos scripts de geração *após* o treinamento. Não reutilize números de outra execução.

## 2. Comandos (Windows / terminal VS Code)

Instale os requisitos e obtenha a base como descrito em `COMO_EXECUTAR.txt`. Para a busca de **acurácia**:

```powershell
.\.venv\Scripts\python.exe -m scripts.treinar_modelos --perfil otimizado --criterio acuracia --tuning-max-rows 15000 --n-jobs 2
.\.venv\Scripts\python.exe -m scripts.gerar_relatorio
.\.venv\Scripts\python.exe -m scripts.gerar_slides
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Para buscar equilíbrio nas três classes, use `--criterio f1_macro` (recomendado como critério principal acadêmico).

O perfil `original` mantém o Grid Search de referência anterior. `--quick` executa uma configuração por modelo e é apenas teste de funcionamento.

- `--tuning-max-rows 15000` limita **só** a amostra de procura dos hiperparâmetros; a configuração selecionada é treinada novamente no treino completo.
- `--n-jobs 2` executa duas buscas em paralelo. Se a RAM for pouca, prefira `--n-jobs 1`.
- O CSV original e o conjunto de teste **não são reduzidos** pela opção de amostragem do Grid Search.
- Resultados antigos são preservados como *histórico de números* em `reports/historico/`. Os modelos e gráficos ativos são os da última execução.

## 3. Como saber se melhorou

Compare a nova acurácia de teste com a do projeto anterior (~55,8%, segundo execução informada anteriormente). Essa comparação serve como diagnóstico; os hiperparâmetros foram escolhidos sem consultar o teste, mas múltiplas tentativas acompanhadas de teste podem gerar viés. Guarde um teste verdadeiramente final ou valide em uma nova amostra para confirmar o ganho.

Avalie também:

1. Acurácia na validação cruzada (`acuracia_cv`) e no teste (`acuracia`).
2. F1-macro e acurácia balanceada, que evitam mascarar erros na classe rara.
3. Sensibilidade da classe `<30`, que deve ser relatada **mesmo se cair**.
4. Matriz de confusão e comparação com a baseline ingênua.
5. Frequência de classes no treino, busca e teste no arquivo de auditoria.

**Não há evidência de que uma configuração garanta 85% de acurácia multiclasse confiável nesta base.**
Um resultado acima de 85% deve ser investigado quanto a diferença de alvo (binário vs três classes), vazamento de dados, grupo de pacientes, seleção depois de consultar teste ou desequilíbrio de classes.

## 4. Por que a acurácia é enganosa em readmissões

No dataset original, apenas cerca de 11% dos registros correspondem a readmissão em até 30 dias. Se a tarefa fosse simplificada para `readmissão <30` vs `não <30`, sempre predizer `não <30` poderia produzir quase 89% de acurácia e **0% de sensibilidade para readmissão precoce**. Isso **não atende ao projeto de três classes** e não é um bom modelo.

## 5. Pesquisas e fontes

- UCI #296 — https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008
- Predição de readmissão de 30 dias, limitações de desbalanceamento e avaliação: https://doi.org/10.3390/healthcare14091185
- Estudos sobre modelagem e definições binária/multiclasse: https://www.mdpi.com/2079-9292/14/1/174
- Pesquisa metodológica, vazamento e avaliação por paciente: https://www.mdpi.com/2673-4540/7/10/197
- Documentação Scikit-learn para validação agrupada: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html

## 6. Evidência e limitações desta atualização

O código foi testado com uma base **sintética** só para verificar a execução do fluxo; isso não constitui evidência de desempenho em pacientes reais. Este ambiente não conseguiu obter o CSV original da UCI, portanto os novos hiperparâmetros ainda precisam ser avaliados no conjunto clínico original antes de divulgar percentuais de melhora.
