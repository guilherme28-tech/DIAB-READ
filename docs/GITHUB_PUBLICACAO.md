# Publicação do DIAB-READ no GitHub (Windows / PowerShell)

Este pacote está preparado para versionamento, mas **não contém uma pasta `.git` nem histórico de commits**.

## Antes de publicar

1. Extraia o arquivo compactado e abra a pasta `projeto_diabetes_bigdata` no VS Code.
2. Confira que `app.py`, `.gitignore` e `README.md` aparecem nessa pasta.
3. Abra o terminal: **Terminal > Novo Terminal**.
4. Certifique-se de que o Git esteja instalado: `git --version`.
5. Não mova o conteúdo de `data/raw/`, `models/` ou `reports/` para fora da estrutura só para subir ao GitHub.

## Criar repositório no GitHub

1. Abra https://github.com/new e crie `DIAB-READ`.
2. Se a intenção for trabalhar apenas em grupo, escolha **Private**.
3. Não marque para gerar README, licença ou .gitignore: os dois primeiros itens necessários (README e .gitignore) já estão no projeto; não foi escolhida uma licença para o código.

## Primeiro envio

Abra o PowerShell na pasta raiz do projeto:

```powershell
git init
git branch -M main
git status
git add .
git status
# Confirme que NAO aparecem data/raw/*.csv, *.zip, models/*.joblib,
# reports/*.json, .venv/ ou arquivos .env.
git commit -m "feat: publica estrutura inicial do DIAB-READ"
git remote add origin https://github.com/SEU_USUARIO/DIAB-READ.git
git push -u origin main
```

**Troque `SEU_USUARIO`** pelo seu usuário GitHub. Se já existe um repositório Git local, não execute `git init` novamente: consulte `git status` e `git remote -v`.

## Convidar integrantes

No repositório: **Settings > Collaborators > Add people**. Convide os usuários e peça que aceitem o convite. Colegas podem clonar usando `git clone <URL>`, instalar as dependências, obter o CSV oficial da UCI e treinar localmente.

## Fluxo de trabalho depois do primeiro envio

```powershell
git pull --rebase
git status
git add .
git commit -m "docs: atualiza documentação do projeto"
git push
```

Em tarefas maiores, use branches e Pull Requests conforme `CONTRIBUTING.md`.

## Se você já adicionou CSV ou dados sensíveis antes do .gitignore

`.gitignore` não remove arquivos já versionados. Antes de publicar, revise `git status` e o histórico. Se necessário, remova arquivos do índice usando `git rm --cached CAMINHO_DO_ARQUIVO` e faça commit. Dados sensíveis previamente publicados exigem revisão do histórico e, quando pertinente, rotação de credenciais. Não force-push sem combinar com o grupo.

## Compartilhar resultados sem compartilhar modelos e CSVs

O código, os fluxogramas, a apresentação, o relatório e o roteiro de estudo já estão no repositório. Os **resultados finais dependem de treino local** com a base oficial. Para uma demonstração em navegador, seria necessário hospedar o Streamlit e providenciar os artefatos necessários de forma segura; publicar código no GitHub não torna o painel automaticamente acessível pela web.
