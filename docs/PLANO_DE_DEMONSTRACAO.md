# DIAB-READ — Plano de demonstração ao público

**Apresentação:** 30 de novembro de 2026, disciplina WYD6399, professor Melquezedeque Lima.  
**Duração recomendada pelo grupo:** 12 a 15 minutos; a diretriz não define limite.  
**Obrigatório pela diretriz:** demonstrar interface interativa com quatro partes e documentar o projeto; todos os cinco integrantes devem estar presentes para explicar e responder perguntas.

## Preparação na véspera

- [ ] Confirme com o professor se os três algoritmos correspondem aos estudados em sala.
- [ ] Confirme que a equipe possui ao menos um estudante do 3º período ou superior (a diretriz veda equipe composta apenas por estudantes do 1º e 2º períodos).
- [ ] Siga `COMO_EXECUTAR.txt` com Python 3.11/3.12 de 64 bits e prepare o projeto com a base oficial.
- [ ] Confira `data/raw/diabetic_data.csv` (101.766 registros), `reports/resultados.json`, três `models/*.joblib` e três matrizes em `reports/figures/`.
- [ ] Certifique-se de que o modo em `reports/resultados.json` seja **`completo`**, nunca `rapido_exploratorio`.
- [ ] Execute os comandos `scripts.gerar_relatorio` e `scripts.gerar_slides` conforme `COMO_EXECUTAR.txt`, e confira que Word, PDF, PPTX e aba 04 coincidem.
- [ ] Execute o comando Streamlit de `COMO_EXECUTAR.txt`, navegue pelas quatro abas e ensaie o seletor de atributos na aba 03.
- [ ] Teste notebook, carregador, projetor, extensão e zoom do navegador (Ctrl+0 / F11).
- [ ] Mantenha PPTX, relatório PDF e `docs/fluxograma.png` acessíveis localmente, para eventual falha do navegador.
- [ ] Não apresente métricas fictícias, do modo rápido ou de outra base.

## Script de navegação e falas

| Tempo sugerido | Pessoa | Onde clicar/mostrar | Mensagem essencial |
|---|---|---|---|
| 0–2 min | **Fábio Guilherme de Lima Monteiro** | Aba 01 • Contexto | Problema, relevância, 101.766 registros originais, três classes do target `readmitted` |
| 2–5 min | **João Filipe Monteiro Rocha** | Aba 03 • Análise | Qualidade da base, ausências, distribuição das classes; seletor `number_inpatient`; associação não é causalidade |
| 5–8 min | **Matheus Rhyan Mota Barros** | Aba 02 • Metodologia | Fluxograma e seleção; `?`→ausente, One-Hot, log1p, exclusões justificadas e ausência de vazamento |
| 8–11 min | **Vinícius Gabriel Fonsêca Magalhães** | Aba 02 • Modelagem | GroupShuffleSplit por paciente, 3 folds StratifiedGroupKFold, GridSearchCV e seleção por F1 macro |
| 11–15 min | **Roberto Bezerra Magalhães Junior** | Aba 04 • Resultados | Resultados reais, comparação CV/teste, matriz, sensibilidade de `<30`, conclusão e limitações |

**Dica de transição:** cada pessoa encerra citando a próxima etapa: “Agora vamos ver a qualidade dos registros” → “Eis como os tratamos” → “Depois treinamos” → “Por fim avaliamos”.

## Falas para o dia

**Fábio — começo:** “O nosso objetivo não é substituir um médico. Queremos aplicar ciência de dados a um problema real: a readmissão hospitalar. Usamos a base pública da UCI sobre pacientes com diabetes em 130 hospitais e redes dos Estados Unidos entre 1999 e 2008. São 101.766 encontros hospitalares originais. A variável que vamos classificar tem três resultados: menos de 30 dias, mais de 30 dias e ausência de readmissão registrada.”

**João — exploração:** “Um modelo não deve ser treinado antes de compreendermos o material que recebemos. Por isso analisamos ausências, registros repetidos, extremos e distribuição das classes. Aqui podemos escolher qualquer atributo para verificar visualmente sua relação com `readmitted`. O gráfico é descritivo, não diz que uma característica causou o retorno ao hospital.”

**Matheus — engenharia:** “O identificador do paciente não entra na predição. Transformamos códigos de diagnóstico em grupos, tratamos `?` como ausência e preservamos categorias como `None` quando significam exame não realizado. Variáveis numéricas e categóricas recebem tratamentos diferentes em pipelines, para evitar aprender transformações a partir do teste.”

**Vinícius — métodos:** “Confrontamos uma regressão logística, uma árvore de decisão e uma floresta aleatória. Uma pessoa pode ter vários encontros na base, por isso garantimos que seus registros fiquem em apenas um dos conjuntos. Dentro do treino, aplicamos validação cruzada por grupos e Grid Search, buscando parâmetros com o maior F1 macro. Essa métrica considera as três classes de forma equilibrada.”

**Roberto — fechamento:** “A tabela mostra o F1 da validação cruzada e do teste reservado. A matriz de confusão mostra erros e acertos por classe. Nosso foco é interpretar também a sensibilidade para retorno antes de 30 dias, mesmo que a acurácia total seja alta. Esses resultados descrevem o histórico disponível e não comprovam utilidade clínica atual. A principal entrega é uma análise reproduzível e explicada ao público.”

## Perguntas frequentes (respostas curtas)

**Por que não usar acurácia sozinha?** Porque classes desbalanceadas podem produzir acurácia alta mesmo com muitos erros em `<30`. O F1 macro pondera as classes igualmente.

**O que é Grid Search?** Um teste sistemático de combinações predefinidas de hiperparâmetros, avaliado por validação cruzada.

**Por que dividir por paciente?** A mesma pessoa pode aparecer em várias linhas. Misturar encontros dela em treino e teste favoreceria memorização e métricas excessivamente otimistas.

**O que significa `NO`?** Nenhum retorno foi registrado no conjunto observado, não uma garantia universal de que a pessoa nunca foi readmitida.

**Por que manter outliers?** Frequências hospitalares altas podem refletir casos reais; contagens extremas são analisadas e transformadas, não eliminadas automaticamente.

**Como tratar ausências sem contaminar o teste?** Os imputadores são ajustados exclusivamente nos folds de treino dentro dos pipelines.

**A base está pronta para ML?** Não: contém categorias textuais, diagnósticos codificados, ausências e escolhas metodológicas de seleção.

**O melhor modelo foi escolhido pelo teste?** Não. Ele é escolhido por F1 macro na validação cruzada; o teste é usado uma única vez para avaliação final.

**A aplicação faz previsões clínicas individuais?** Não. É uma demonstração científica educacional, sem validação externa, temporal ou clínica.

**Por que não usar raça e gênero como preditores?** Para evitar utilizar essas características sensíveis diretamente na predição; elas são auditadas descritivamente em nível agregado.

**O que é a matriz de confusão?** Uma tabela que compara as classes reais (linhas) e previstas (colunas), mostrando erros específicos por classe.

**Qual foi a maior dificuldade do projeto?** Tratar a heterogeneidade dos dados sem vazamento, escolher uma métrica adequada e interpretar criticamente a classe menos frequente.

## Plano alternativo se houver imprevisto

1. Se a **internet cair**, o Streamlit continua funcionando se o Python e as dependências já estiverem instalados e os dados/modelos já tiverem sido treinados; execute o comando Streamlit indicado em `COMO_EXECUTAR.txt` na pasta principal, com o ambiente configurado.
2. Se o **painel não iniciar**, use `docs/Apresentacao_DIAB_READ.pptx` (deve ter sido regenerado após o treino) e `docs/Relatorio_Tecnico.pdf`.
3. Se o **CSV faltar**, **não invente resultados**. Mostre problema, metodologia e análise planejada; explique que a avaliação depende da execução efetiva.
4. Se um modelo falhar, registre a mensagem de erro e não exiba métricas parciais como se fossem a comparação final.

## Critérios de preparação no dia

É possível apontar na tela onde o aluno encontra: fonte + variável-alvo; desenho metodológico; justificativa de variáveis; seleção e pré-processamento; gráfico de relação com cada atributo; resultados por modelo; matriz de confusão; métricas do `<30`; limitações; relatório e referências.

## Para apresentar o fluxograma

Abra a aba **Metodologia**, aponte cada caixa na ordem 01 a 08 e explique com o texto de `docs/GUIA_DO_DIAGRAMA.md`. Se alguém quiser editar o diagrama, use o botão **Baixar diagrama editável** no Streamlit e abra o arquivo no Draw.io por **Arquivo → Abrir de → Dispositivo**. Não basta abrir a página inicial do Draw.io.
