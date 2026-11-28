# GUIA DO DIAGRAMA — DIAB-READ

## Como abrir e editar no Draw.io

1. No Streamlit, clique em **Baixar diagrama editável (.drawio)**. O botão baixa o arquivo, não abre um projeto na nuvem.
2. Acesse https://app.diagrams.net/ e escolha **Dispositivo**.
3. Selecione **Arquivo → Abrir de → Dispositivo**, escolha o arquivo `fluxograma.drawio` baixado e confirme.
4. Você verá oito caixas conectadas. Clique duas vezes em qualquer caixa para editar o texto.
5. Para guardar suas alterações, use **Arquivo → Salvar como** e mantenha a extensão `.drawio`.

Se preferir não editar nada, abra `fluxograma.png` ou visualize a segunda aba do Streamlit.

## Como explicar cada etapa, sem termos complicados

**01 — Base bruta.** Partimos de uma base pública com 101.766 registros de internações de pacientes com diabetes. Cada linha é um atendimento, e uma pessoa pode ter várias internações.

**02 — Auditoria e limpeza.** Conferimos se existem campos vazios, registros repetidos e situações que precisam ser tratadas. O objetivo é evitar usar informações incorretas ou inadequadas.

**03 — Divisão entre treino e teste.** Reservamos aproximadamente 20% dos pacientes para verificar o resultado ao final. Uma mesma pessoa nunca pode aparecer nos dois grupos.

**04 — Seleção de variáveis.** Escolhemos quais características serão consideradas pelo modelo e justificamos as exclusões. Fazemos essa escolha olhando somente os dados de treinamento.

**05 — Pré-processamento.** Os computadores precisam receber os dados no formato correto. Por isso tratamos campos ausentes, convertemos categorias em números e padronizamos medidas. Esses ajustes são aprendidos dentro do treinamento e da validação, sem olhar o teste final.

**06 — Modelos.** Comparamos três formas de aprendizado: Regressão Logística, Árvore de Decisão e Floresta Aleatória.

**07 — Validação cruzada e Grid Search.** O Grid Search testa configurações diferentes; a validação cruzada repete o treinamento em três divisões, sempre mantendo os pacientes separados. Assim escolhemos a melhor configuração sem depender de um único resultado.

**08 — Avaliação final.** Usamos o conjunto reservado de teste e calculamos métricas como F1-macro, acurácia, AUROC e matriz de confusão. Elas mostram o que o modelo acerta e onde mais se confunde.

## Fala pronta para apresentação (aprox. 1 a 2 minutos)

> Este diagrama mostra o caminho que seguimos, desde a obtenção dos dados até a comparação dos modelos. Primeiro, usamos a base pública de internações de pacientes com diabetes e verificamos a qualidade dos registros. Depois, dividimos os pacientes entre treinamento e teste para evitar que a mesma pessoa aparecesse nos dois grupos. Selecionamos as informações relevantes e tratamos os dados para que os algoritmos conseguissem utilizá-los. Em seguida, comparamos Regressão Logística, Árvore de Decisão e Floresta Aleatória. Usamos validação cruzada e Grid Search para escolher as configurações. Por último, avaliamos o desempenho no grupo de teste, com métricas como F1-macro e matriz de confusão. O objetivo é entender como esses modelos distinguem as três categorias de readmissão; não substituir uma decisão médica.

## Dúvidas que podem aparecer

- **Por que dividir treino e teste por paciente?** Para não testar o modelo com registros de alguém que ele já viu durante o treinamento.
- **Por que fazer pré-processamento dentro da validação?** Para evitar que informações da etapa de avaliação influenciem o aprendizado.
- **O que é Grid Search?** É uma comparação automática de configurações do modelo.
- **O que significa F1-macro?** É uma nota de desempenho que considera igualmente as três classes, equilibrando precisão e sensibilidade.
- **Qual é o melhor modelo?** A escolha deve ser justificada principalmente pela validação cruzada; os resultados no teste mostram o desempenho final. Não basta olhar somente a acurácia.
