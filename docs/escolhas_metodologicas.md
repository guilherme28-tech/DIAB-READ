# Justificativa das decisões metodológicas

## Contexto e definição da tarefa

A planilha fornecida define `readmitted` como alvo **multiclasse**, com `<30`, `>30` e `NO`. Portanto a abordagem original é mantida, apesar de parte da literatura avaliar apenas readmissões em menos de 30 dias contra os demais casos. Cada linha é uma internação, e pacientes podem ter várias linhas.

## Tratamento dos dados

- **Aquisição:** dados públicos originais, disponibilizados pela UCI sem uma preparação específica do projeto; o script não usa dataset didático já normalizado.
- **Qualidade:** contar ausências por atributo (`?` como NaN), duplicatas de `encounter_id`, distribuição de classes e outliers IQR. Registro dos diagnósticos ICD-9 como categorias clínicas amplas.
- **Exclusões de linhas:** altas de óbito e hospice (11,13,14,19,20,21). A categoria `NO` nesses casos não seria comparável às altas comuns. Documentar quantidade de linhas excluídas. Necessário conferir estes códigos com `IDS_mapping.csv` (disponível junto ao dataset).
- **Não excluir outliers clínicos apenas pelo IQR:** muitos valores altos de frequência de internações, procedimentos ou medicamentos podem representar casos reais. Escalonamento e transformação `log1p` ajudam a modelagem.
- **Exclusões de colunas:** IDs sem valor preditivo; `race` e `gender` para não participar de classificação; `payer_code` para evitar proxy socioeconômico; `weight` por ausência extrema; diagnósticos brutos substituídos por macrogrupos. Outras colunas constantes ou ausentes em ≥90% são descartadas com verificação **no treino**, evitando olhar o teste para seleção.
- **Variáveis retidas:** quantidade de internações anteriores (`number_inpatient`), emergências (`number_emergency`), dias hospitalizado (`time_in_hospital`), medicações (`num_medications`), laboratórios, HbA1c, origem/tipo/alta, medicações específicas e diagnósticos agrupados, conforme variabilidade dos dados de treino.

## Prevenção de vazamento de dados

O identificador `patient_nbr` define grupos: nenhum paciente entra em treino e teste ao mesmo tempo. `StratifiedGroupKFold` é utilizado **só na porção de treino**. A imputação e a codificação são aprendidas em cada fold por `Pipeline`, nunca antes do split. Os parâmetros são selecionados pela validação cruzada, **não** pelo teste.

## Modelos e Grid Search

A Regressão Logística é a referência interpretável; a Árvore de Decisão capta relações não lineares; a Floresta Aleatória reduz a variância de uma árvore única. Testar regularização e pesos de classe, profundidades e folhas mínimas, mediante grade explícita no código. A métrica principal é **F1 macro**, devido ao desbalanceamento multiclasse. Acurácia, acurácia balanceada, sensibilidade e AUROC OvR complementam a interpretação.

## Riscos e limitações

A base é de 1999–2008, de hospitais dos EUA, com possível viés de seleção, lacunas e recaptura incompleta fora da mesma rede de saúde. Classes não garantem reincidência clínica real e a variável-alvo reflete registros observados. A divisão agrupada não é uma validação temporal nem multicêntrica externa. Não fazer inferências causais com correlações, nem usar a solução para decidir tratamentos.

## Fontes

1. UCI Machine Learning Repository #296: https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008
2. Clore, J.; Cios, K.; DeShazo, J.; Strack, B. (2014). https://doi.org/10.24432/C5230J
3. Strack et al. (2014). *Impact of HbA1c Measurement on Hospital Readmission Rates*. https://doi.org/10.1155/2014/781670
4. Scikit-learn StratifiedGroupKFold: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html
5. Scikit-learn GridSearchCV: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GridSearchCV.html
