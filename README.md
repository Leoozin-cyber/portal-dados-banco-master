# Projeto 0 — CRUD de Dados Abertos do Banco Master (Aiven + Terraform + Render)

Aplicação web CRUD construída em Python/Flask para catalogar e monitorar recursos de **Dados Abertos do Banco Master S.A.** (CNPJ `33.923.798/0001-00`), integrados ao conjunto oficial do Sistema Financeiro Nacional no Portal de Dados Abertos do Banco Central do Brasil (`ir-33923798000100`), rodando sobre **PostgreSQL gerenciado na Aiven (`equipe-05-pg`)** provisionado via **Terraform** e **GitHub Actions**.

- **URL Pública (Render):** `https://portal-dados-banco-master.onrender.com`
- **Health Check:** `https://portal-dados-banco-master.onrender.com/healthz`

## Arquitetura e Fluxo de Segredos

![Diagrama de Arquitetura](docs/arquitetura.png)

### Onde cada segredo fica guardado
- `AIVEN_API_TOKEN`: GitHub Repository Secrets (usado apenas pelo Actions para provisionar a Aiven).
- `GITLAB_TOKEN`: GitHub Repository Secrets (autentica a leitura/gravação do state remoto no GitLab).
- `AIVEN_DB_URL`: Environment Variable no painel do Render (conecta a aplicação ao PostgreSQL com `sslmode=require`).
- Nenhum segredo existe no código-fonte ou no histórico do Git.

## Como Reproduzir do Zero em Menos de 1 Hora (100% no Navegador)

### 1. Criar contas gratuitas (sem cartão)
1. **GitHub:** crie um repositório a partir deste código (use a tecla `.` para editar arquivos no navegador).
2. **Aiven:** crie sua conta em `console.aiven.io`, anote o nome do projeto e gere um token em *User Profile → Tokens*.
3. **GitLab:** crie um projeto vazio privado em `gitlab.com`, anote o **Project ID** e gere um Personal Access Token com escopo `api`.
4. **Render:** crie sua conta em `render.com` vinculada ao GitHub.

### 2. Configurar GitHub Secrets, Variables e Environment
Em **Settings → Secrets and variables → Actions**:
- **Secrets:** `AIVEN_API_TOKEN` e `GITLAB_TOKEN`.
- **Variables:** `AIVEN_PROJECT` (`portal-dados-banco-master`), `EQUIPE_NUMERO` (`05`), `GITLAB_PROJECT_ID` e `GITLAB_USERNAME`.

Em **Settings → Environments**:
- Crie o ambiente **`production`**, marque **Required reviewers** e adicione um revisor para exigir aprovação manual antes de todo `apply` e `destroy`.

### 3. Provisionar o Banco com Terraform
1. Crie uma branch nova, faça uma pequena alteração em `terraform/variables.tf` e abra um **Pull Request** para `main`.
2. Verifique na aba **Actions** o `fmt`, `validate` e `plan` ficarem verdes.
3. Faça o merge para `main`, aprove a execução no Environment `production` e aguarde o `terraform apply` concluir.
4. Confirme no console da Aiven que o serviço `equipe-05-pg` está **Running**.

### 4. Publicar a Aplicação no Render
1. No Render, clique em **New + → Web Service** e selecione este repositório.
2. Configure:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r app/requirements.txt`
   - **Start Command:** `gunicorn --chdir app app:app`
   - **Instance Type:** Free
3. Em **Environment Variables**, adicione `AIVEN_DB_URL` (Service URI da Aiven apontando para o banco `banco_master_dados_abertos` com `?sslmode=require`) e `FLASK_SECRET_KEY`.
4. Acesse `https://<sua-url>.onrender.com/healthz` e confirme resposta HTTP `200` com `{"status": "ok", "database": "connected"}`.

### 5. Destruir a Infraestrutura
No GitHub, acesse **Actions → Terraform Destroy (Manual) → Run workflow** e aprove no ambiente `production`.
