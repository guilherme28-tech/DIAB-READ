# DIAB-READ | Classificação de Readmissão Hospitalar em Pacientes com Diabetes

**Disciplina:** WYD6399 — Tópicos em Big Data em Python  
**Professor:** Mestre Melquezedeque Lima  
**Instituição:** Unifavip Wyden  
**Data de apresentação:** 30/11/2026  
**Tema da planilha-base:** Projeto de Readmissão Hospitalar em Pacientes com Diabetes

> **Situação dos artefatos:** código, interface, metodologia, relatório, apresentações e diagrama estão incluídos. A planilha fornecida contém **resumo + dicionário de dados**, não os registros clínicos. Para reproduzir métricas é necessário baixar a base original da UCI e executar o treinamento. Materiais acadêmicos preparados anteriormente podem trazer resultados de uma execução anterior: confira antes de apresentar.

## Como executar no Windows (PowerShell / VS Code)

**Leia `COMO_EXECUTAR.txt` na raiz para o passo a passo detalhado.** Não é necessário usar atalhos ou executar arquivos `.bat`.

1. Extraia completamente o ZIP e abra a pasta `projeto_diabetes_bigdata` no VS Code.
2. Instale Python 3.11 ou 3.12 de 64 bits.
3. Abra **Terminal > Novo Terminal** na pasta principal, onde está `app.py`.
4. Execute, em sequência, os comandos abaixo (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.baixar_dados
.\.venv\Scripts\python.exe -m scripts.treinar_modelos
.\.venv\Scripts\python.exe -m scripts.gerar_relatorio
.\.venv\Scripts\python.exe -m scripts.gerar_slides
.\.venv\Scripts\python.exe -m scripts.diagnostico
.\.venv\Scripts\python.exe -m streamlit run app.py
```

O painel normalmente abre em `http://localhost:8501`. Os comandos utilizam diretamente o Python do ambiente virtual e **não exigem ativar a `.venv`**, evitando problemas com a política de execução do PowerShell.

Se preferir instalar manualmente a base, coloque o ZIP oficial da UCI em `data/raw/` e repita o comando `python -m scripts.baixar_dados` com o Python do ambiente virtual. Também são aceitos os arquivos CSV extraídos.

Para **reabrir a interface** em outra ocasião, basta abrir um terminal na pasta principal e executar:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Para **treinar novamente**, execute os três comandos de treinamento e atualização de documentos (`treinar_modelos`, `gerar_relatorio`, `gerar_slides`) do bloco acima. Os resultados completos anteriores não precisam ser recalculados para somente abrir o painel.

**A base clínica não acompanha este ZIP.** A planilha original é somente o planejamento e o dicionário de colunas. Sem acesso à rede, é indispensável obter o ZIP/CSV público da UCI. O projeto não inventa métricas.

**Equipe registrada:**
- Fábio Guilherme de Lima Monteiro
- João Filipe Monteiro Rocha
- Matheus Rhyan Mota Barros
- Vinícius Gabriel Fonsêca Magalhães
- Roberto Bezerra Magalhães Junior

## Publicação e colaboração no GitHub

Este pacote foi organizado para publicar o **código e a documentação** no GitHub. A publicação **não foi feita** e **nenhum commit foi criado**: veja [`docs/GITHUB_PUBLICACAO.md`](docs/GITHUB_PUBLICACAO.md) para os comandos de `git init`, `git add`, `git commit` e `git push`, além de instruções para convidar colegas. Para regras de contribuição e mensagens de commit, veja [`CONTRIBUTING.md`](CONTRIBUTING.md).

O `.gitignore` exclui CSV/ZIP clínicos, ambientes virtuais, modelos `.joblib`, resultados em `reports/`, senhas e arquivos temporários. Os diretórios necessários são mantidos por arquivos `LEIA_AQUI.txt`.

**Importante:** o GitHub exibe o código e os documentos, mas não inicia o Streamlit sozinho. Quem clonar o repositório precisa baixar a base oficial e treinar os modelos para reproduzir os resultados. Os slides/relatórios fornecidos são materiais acadêmicos e podem conter números de uma execução anterior; execute o treinamento e os geradores antes de usar novas métricas.

**Materiais para o grupo:**
- `docs/apresentacoes/Apresentacao_17_Slides_Equipe_Atualizada.pptx` (e PDF);
- `docs/apresentacoes/Guia_de_Estudos_Grupo.pptx` (e PDF);
- `docs/apresentacoes/Abertura_Encerramento_2_Slides.pptx` (e PDF).

**Perfil alternativo de otimização:** para testar busca de hiperparâmetros focada em acurácia use `--perfil acuracia_focada --criterio acuracia --tuning-max-rows 12000 --n-jobs 2`. Isso não garante melhoria; compare também F1-macro e sensibilidade da classe `<30`.

## 1. Objetivo

Estudar associações entre atributos de internação de pacientes com diabetes e o desfecho `readmitted`, preservando as três categorias originais da planilha:

- `<30`: readmissão registrada em menos de 30 dias;
- `>30`: readmissão registrada após 30 dias;
- `NO`: readmissão não registrada.

Não é uma ferramenta de diagnóstico, previsão clínica validada ou apoio à decisão médica. Dados históricos dos EUA de 1999–2008 não devem ser extrapolados a pacientes atuais sem estudos externos.

## 2. Fonte e uso dos dados

- [UCI Machine Learning Repository #296](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008)
- **Base:** *Diabetes 130-US Hospitals for Years 1999–2008*.
- **Observações originais:** 101.766 encontros; **50 colunas** no CSV (2 IDs, 47 variáveis preditoras, 1 target), conforme a planilha recebida.
- **Licença:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Citação:** Clore, J.; Cios, K.; DeShazo, J.; Strack, B. (2014). DOI [10.24432/C5230J](https://doi.org/10.24432/C5230J).
- **Artigo científico:** Strack et al. (2014), *Impact of HbA1c Measurement on Hospital Readmission Rates*. DOI [10.1155/2014/781670](https://doi.org/10.1155/2014/781670).

As colunas de referência estão documentadas na aba **Dicionario de Dados** do arquivo `referencias/projeto_diabetes_readmissao-TopBigData.xlsx`.

## 3. Execução com ambiente virtual

Use a sequência da seção **Como executar no Windows** ou o arquivo `COMO_EXECUTAR.txt`. A instalação usa o executável `.\.venv\Scripts\python.exe` dentro do projeto para evitar conflitos com outras instalações.

Se `py` não existir no sistema, verifique `python --version` e, se funcionar, crie o ambiente com `python -m venv .venv`.

### Se o download automático falhar

1. Abra o endereço oficial da UCI indicado acima.
2. Clique em **Download** e extraia o ZIP.
3. Coloque `diabetic_data.csv` e `IDS_mapping.csv` em `data/raw/`.
4. No terminal, execute novamente `.\.venv\Scripts\python.exe -m scripts.baixar_dados` e `.\.venv\Scripts\python.exe -m scripts.treinar_modelos`.

### Verificação rápida de infraestrutura (não equivale ao experimento final)

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe -m scripts.treinar_modelos --quick
```

O `--quick` faz uma busca abreviada de hiperparâmetros, útil apenas para testar o fluxo. O **treinamento final** é o comando sem `--quick`.

### Atualizar relatório após treinar

```powershell
.\.venv\Scripts\python.exe -m scripts.gerar_relatorio
.\.venv\Scripts\python.exe -m scripts.gerar_slides
```

Isso atualiza Word, PDF e PowerPoint com resultados calculados (se o treinamento já estiver completo). O relatório inicial do pacote já contém introdução, metodologia e referências, mas assinala a ausência de métricas enquanto não há CSV.

## 4. Estrutura do projeto

```text
projeto_diabetes_bigdata/
├── app.py                          # Streamlit, interface em 4 partes
├── requirements.txt                # Dependências
├── README.md                       # Este guia
├── COMO_EXECUTAR.txt               # Passo a passo do terminal
├── src/
│   ├── config.py                   # Variáveis, classes e fontes
│   └── data.py                     # Leitura, auditoria, limpeza, seleção
├── scripts/
│   ├── baixar_dados.py             # ZIP oficial da UCI
│   ├── treinar_modelos.py          # CV, GridSearchCV, teste, imagens, JSON
│   ├── criar_fluxograma.py         # SVG e source diagrams.net
│   ├── gerar_relatorio.py          # Relatório Word + PDF
│   ├── gerar_slides.py             # Slides atualizados
│   └── diagnostico.py              # Verificação de prontidão
├── data/raw/                       # Coloque CSVs originais aqui
├── docs/
│   ├── fluxograma.svg              # Figura original da metodologia
│   ├── fluxograma.drawio           # Arquivo editável no Draw.io
│   ├── Relatorio_Tecnico.docx      # Relatório inicial
│   ├── roteiro_apresentacao.md     # Falas para os 5 integrantes
│   ├── checklist_professor.md      # Exigências com status
│   └── escolhas_metodologicas.md   # Justificativas detalhadas
├── reports/
│   ├── auditoria_dados.json        # Gerado após treinamento
│   ├── resultados.json             # Gerado após treinamento
│   └── figures/matriz_*.png        # Geradas após treinamento
├── models/*.joblib                 # Modelos treinados (gerados localmente)
├── tests/
└── referencias/                    # Planilha e diretriz originais do professor
```

### Como editar o fluxograma

No painel Streamlit, clique em **Baixar diagrama editável (.drawio)**. Depois acesse [app.diagrams.net](https://app.diagrams.net/), escolha **Dispositivo** e use **Arquivo → Abrir de → Dispositivo** para abrir `fluxograma.drawio`. O link antigo abria apenas o editor vazio; agora o painel fornece o arquivo correto. Para uma explicação simples, leia `docs/GUIA_DO_DIAGRAMA.md`.

## 5. Etapas da metodologia

1. **Problema:** classificação multiclasse de readmissão.
2. **Coleta:** usar o CSV bruto (não uma versão preparada para ML).
3. **Auditoria:** contar registros, pessoas, classes, ausência, duplicatas e outliers; registrar alterações e decisões.
4. **Elegibilidade:** excluir óbitos e alta para hospice (`discharge_disposition_id` 11, 13, 14, 19, 20, 21). Registrar o número de exclusões. Internações do mesmo paciente são preservadas, mas nunca distribuídas entre treino e teste.
5. **Features:** eliminar IDs da predição, `weight` (ausência extrema), `payer_code` (proxy socioeconômico), `race` e `gender` (uso apenas descritivo), agrupar códigos ICD-9 e eliminar variáveis constantes ou com 90%+ de ausência identificadas **somente no conjunto de treino**.
6. **Pré-processamento por Pipeline:** imputação numérica mediana, `log1p` para contagens, `StandardScaler`, imputação categórica “Sem registro” e `OneHotEncoder` com agrupamento de categorias infrequentes.
7. **Treino/teste:** `GroupShuffleSplit` 80/20 por paciente, semente 42.
8. **Validação cruzada:** `StratifiedGroupKFold(n_splits=3)` sobre treino, com grupos sem sobreposição.
9. **Otimização:** `GridSearchCV` para modelos e hiperparâmetros, com `f1_macro` como critério principal. Em máquinas comuns, a busca usa amostra por grupos de até 25.000 registros do treino; o modelo escolhido é **reajustado em todo o treino**.
10. **Avaliação:** teste final isolado, F1 macro, precisão/sensibilidade macro, acurácia, acurácia balanceada, AUROC OvR macro e matriz de confusão, além de métricas por classe. Não selecionar o vencedor pelos números do teste.

### Pontos de atenção

- Os valores da classe `<30` são minoritários; acurácia sozinha é insuficiente.
- O modelo pode não prever bem a classe `<30` mesmo com acurácia aparentemente boa. Verificar sensibilidade e F1 por classe.
- Na divisão por grupos, a proporção das classes é **aproximada**, não garantida exatamente em 80/20.
- A base não representa todas as populações nem tem informações sobre readmissões fora das redes observadas.
- O modelo usa variáveis disponíveis até a alta, e sua validade depende da disponibilidade real de cada variável no momento proposto de aplicação.
- `None` em HbA1c e glicose sérica é **não realizado**, não deve ser substituído como se fosse um valor clínico nulo.
- Gráficos mostram associação, **não causalidade**.

## 6. Interface: quatro partes obrigatórias

1. **Contexto:** problema, motivação, objetivo, fonte, target.
2. **Metodologia:** fluxograma autoral + decisões e seleção documentada.
3. **Análise:** histograma de classes, ausências, outliers e gráficos de **qualquer** variável original/derivada vs `readmitted` (por seletor).
4. **Resultados:** tabela comparativa, F1 CV/teste, matrizes de confusão, ROC OvR, relatório por classe e auditoria agregada por grupos.

## 7. Equipe e apresentação

O documento do professor exige **exatamente 5 estudantes**, sem grupo composto apenas por alunos dos 1º e 2º períodos. Integrantes informados e registrados no projeto; é necessário confirmar a diversidade de períodos acadêmicos exigida pelo professor. A inscrição deve ser feita por apenas um integrante. Verificar registro do acompanhamento indicado em 31/08/2026 e preparar a apresentação de 30/11/2026.

Veja `docs/roteiro_apresentacao.md` (divisão de fala) e `docs/checklist_professor.md`.

## 8. Ética e uso acadêmico

O trabalho é experimental e extensionista. Não inserir informações reais identificáveis de pacientes na interface. Dados históricos agregados e métricas do conjunto de teste não constituem recomendação de conduta clínica. Usar e creditar a fonte da UCI (CC BY 4.0). A base contém características demográficas sensíveis; tratamento descrito no código.

## Atualização para a apresentação — versão 2026.11.16-r4

**Modo de execução:** somente por comandos documentados; foram retirados os arquivos de inicialização automática. Consulte `COMO_EXECUTAR.txt` e a primeira seção deste README.

- `docs/Apresentacao_DIAB_READ.pptx`: 17 slides editáveis com roteiro para os cinco integrantes; são atualizados pelo comando `python -m scripts.gerar_slides`.
- `docs/Relatorio_Tecnico.docx` e `docs/Relatorio_Tecnico.pdf`: atualizados juntos por `python -m scripts.gerar_relatorio`.
- `docs/PLANO_DE_DEMONSTRACAO.md`: falas, tempos, navegação, perguntas e plano alternativo.
- `python -m scripts.diagnostico`: confere base, resultados completos, modelos e materiais para a apresentação.

**Verificação de coerência:** o importador confere as 50 colunas e as 101.766 linhas do CSV oficial; o treino padrão recusa arquivos incompletos; resultados são associados ao hash da base e dos modelos, e a interface oculta métricas antigas/incompatíveis. Os documentos precisam ser regenerados por comando manual após o treinamento para mostrar os resultados atuais. Nenhuma métrica sintética é apresentada como resultado clínico.

**Limites de verificação:** o código foi testado automaticamente em ambiente Linux, usando dados sintéticos exclusivamente para verificar a execução. O treinamento completo com o CSV clínico oficial ainda deve ser realizado no computador do grupo. A base original não acompanha o ZIP. As métricas reais só aparecerão depois desse treinamento.


## Pesquisa de hiperparâmetros — 23/11/2026

O projeto oferece dois perfis de Grade Search: `original` (reproduz a experiência anterior)
 e `otimizado` (testa pesos de classe `None` e `balanced`, profundidades e tamanhos mínimos de folhas).

Para testar a **acurácia**, sem alterar os três rótulos e preservando o teste independente:

```powershell
.\.venv\Scripts\python.exe -m scripts.treinar_modelos --perfil otimizado --criterio acuracia --tuning-max-rows 15000 --n-jobs 2
.\.venv\Scripts\python.exe -m scripts.gerar_relatorio
.\.venv\Scripts\python.exe -m scripts.gerar_slides
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Para priorizar **F1-macro** em vez da acurácia: altere `--criterio acuracia` para `--criterio f1_macro`.
Resultados anteriores são arquivados como números de referência em `reports/historico/`, antes de uma nova execução.
O modelo e as matrizes da execução ativa serão substituídos; não misture relatórios de execuções diferentes.

**Não há garantia de alcançar 85%** de acurácia em três classes. Confira a baseline ingênua,
as três métricas por classe e a sensibilidade da classe `<30` antes de divulgar resultados.
Explicação detalhada em `docs/GUIA_OTIMIZACAO.md`.
