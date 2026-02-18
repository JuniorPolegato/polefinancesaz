# 💰 PoleFinancesAZ

**Plataforma de curadoria de recursos financeiros** construída com Streamlit, Azure SQL Database e Azure Blob Storage.

> Domine sua jornada financeira com recursos selecionados para o sucesso financeiro pessoal.

![PoleFinancesAZ - Tela Principal](assets/images/businessman-header.png)

---

## 📋 Índice

- [Sobre o Projeto](#-sobre-o-projeto)
- [Screenshots](#-screenshots)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Arquitetura](#-arquitetura)
- [Funcionalidades](#-funcionalidades)
- [Pré-requisitos](#-pré-requisitos)
- [Configuração do Ambiente](#-configuração-do-ambiente)
- [Como Executar](#-como-executar)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Aprendizados e Insights](#-aprendizados-e-insights)
- [Possibilidades de Expansão](#-possibilidades-de-expansão)
- [Autor](#-autor)

---

## 🎯 Sobre o Projeto

O **PoleFinancesAZ** é uma aplicação web fullstack para curadoria e gestão de recursos sobre educação financeira. O projeto foi desenvolvido como parte de um desafio da [DIO](https://dio.me), integrando serviços do **Microsoft Azure** com uma interface moderna em **Streamlit**.

A plataforma permite cadastrar, organizar, pesquisar e compartilhar recursos financeiros como livros, canais do YouTube, podcasts, ferramentas e artigos — tudo com suporte bilíngue (PT-BR / EN-US).

---

## 📸 Screenshots

### Tela Principal — Catálogo de Recursos

![Catálogo de Recursos](assets/screenshots/home.png)

### Script de Inicialização Inteligente

O `run.sh` verifica ambiente virtual, dependências e configuração do banco antes de iniciar:

![run.sh - Inicialização](assets/screenshots/run_start.png)

### Verificação do Banco de Dados

Caso o banco ainda não esteja configurado, o script orienta o usuário com múltiplas opções:

![run.sh - Setup do Banco](assets/screenshots/run_db_setup.png)

### Confirmação de Exclusão com Preview

Modal de confirmação exibe todos os detalhes do recurso antes da exclusão irreversível:

![Confirmação de Exclusão](assets/screenshots/delete_confirm.png)

### Barra de Ferramentas

Pesquisa, filtros, ordenação, importação/exportação e adição de recursos em uma interface compacta:

![Toolbar](assets/screenshots/toolbar.png)

---

## 🛠 Tecnologias Utilizadas

| Tecnologia | Uso |
|---|---|
| **Python 3.13** | Linguagem principal |
| **Streamlit** | Framework web / UI |
| **Azure SQL Database** | Banco de dados relacional (SQL Server) |
| **Azure Blob Storage** | Armazenamento de imagens |
| **pymssql** | Conexão com SQL Server |
| **azure-storage-blob** | SDK do Azure Blob Storage |
| **Bash** | Script de inicialização (`run.sh`) |

---

## 🏗 Arquitetura

```
┌─────────────────┐     ┌───────────────────────┐
│   Streamlit UI  │────▶│   Azure SQL Database  │
│   (Frontend)    │     │   (Tabela Recursos)   │
└────────┬────────┘     └───────────────────────┘
         │
         │              ┌───────────────────────┐
         └─────────────▶│  Azure Blob Storage   │
                        │  (Imagens/Uploads)    │
                        └───────────────────────┘
```

---

## ✨ Funcionalidades

### CRUD Completo

- ➕ **Adicionar** recursos com título, descrição, URL, tipo, autor, tags e imagem
- 📝 **Editar** recursos existentes
- 🗑️ **Excluir** com modal de confirmação e preview do recurso
- 🔍 **Buscar** por texto (título, descrição, tags)

### Organização e Filtros

- 📂 Filtro por **tipo** (Livro, YouTube, Podcast, Ferramenta, etc.)
- 🏷️ Sistema de **tags** com armazenamento JSON
- 🔄 **Ordenação** (Mais Recentes, Mais Antigos, A-Z, Z-A)

### Importação e Exportação

- 📥 **Importar** recursos via JSON/CSV (popover compacto)
- 📤 **Exportar** catálogo completo
- 🔗 **Compartilhar** recursos individuais

### Internacionalização

- 🇧🇷 Português (PT-BR)
- 🇺🇸 Inglês (EN-US)
- Troca dinâmica de idioma com flag no header

### DevOps e DX

- 🚀 Script `run.sh` com verificação automatizada do ambiente
- 🔐 Variáveis sensíveis via `.env`
- 📋 Orientação interativa para setup do banco de dados

---

## 📦 Pré-requisitos

- **Python** 3.10+
- Conta no **Microsoft Azure** com:
  - Azure SQL Database provisionado
  - Azure Blob Storage configurado
- **Git** instalado

---

## ⚙ Configuração do Ambiente

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/PoleFinancesAZ.git
cd PoleFinancesAZ
```

### 2. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Azure SQL Database
DB_SERVER=seu_servidor.database.windows.net
DB_DATABASE=seu_banco
DB_USERNAME=seu_usuario
DB_PASSWORD=sua_senha

# Azure Blob Storage
AZURE_STORAGE_CONNECTION_STRING=sua_connection_string
AZURE_STORAGE_CONTAINER_NAME=seu_container
```

### 3. Execute o script de setup do banco

Utilize uma das opções abaixo para executar o `setup_database.sql`:

| Opção | Ferramenta |
|---|---|
| 1 | **DBeaver** — Database > New Connection > SQL Server |
| 2 | **Azure Data Studio** — Conectar e executar (F5) |
| 3 | **sqlcmd** — Linha de comando |
| 4 | **Portal Azure** — Query Editor |

---

## 🚀 Como Executar

```bash
# Dê permissão ao script (apenas na primeira vez)
chmod +x run.sh

# Execute
./run.sh
```

O script automaticamente:

1. ✅ Ativa o ambiente virtual (`.venv`)
2. ✅ Instala/verifica dependências
3. ✅ Verifica configuração do banco de dados
4. ✅ Inicia o Streamlit

Acesse: **http://localhost:8501**

---

## 📁 Estrutura do Projeto

```
PoleFinancesAZ/
├── app.py                  # Aplicação principal Streamlit
├── run.sh                  # Script de inicialização
├── setup_database.sql      # Schema + dados iniciais
├── requirements.txt        # Dependências Python
├── .env                    # Variáveis de ambiente (não versionado)
├── .gitignore
├── README.md
└── assets/
    ├── screenshots/        # Prints para documentação
    |   ├── home.png
    |   ├── toolbar.png
    |   ├── delete_confirm.png
    |   ├── run_start.png
    |   └── run_db_setup.png
    └── images/              # Imagens e uploads
        ├── businessman-header.png
        └── favicon.png
```

---

## 💡 Aprendizados e Insights

Este projeto proporcionou aprendizados valiosos em diversas frentes:

### 🔗 Integração com Azure

- Provisionamento e configuração de **Azure SQL Database** (firewall, connection strings, DTUs)
- Uso do **Azure Blob Storage** para upload e gerenciamento de imagens
- Compreensão prática do modelo de **responsabilidade compartilhada** na nuvem

### 🎨 Frontend com Streamlit

- Construção de interfaces ricas com `st.columns`, `st.container`, `st.popover` e `st.dialog`
- Gerenciamento de estado com `st.session_state` para fluxos complexos (modais, confirmações)
- Customização visual com CSS injetado via `st.markdown`
- Limitações do Streamlit e como contorná-las criativamente

### 🗄️ Modelagem de Dados

- Armazenamento de **arrays como JSON** em colunas `NVARCHAR(MAX)` no SQL Server
- Parse e serialização de tags entre Python e banco
- Uso de `IDENTITY` para auto-incremento e `DATETIME2` com `GETDATE()` para timestamps

### 🐚 Automação com Bash

- Criação de scripts interativos com **prompts coloridos** e validação de entrada
- Verificação automatizada de dependências e ambiente
- Experiência de **onboarding do desenvolvedor** simplificada

### 🧠 Boas Práticas

- Separação de responsabilidades (funções `db_*` para banco, `upload_blob`/`delete_blob` para storage)
- Tratamento de erros com `try/except` e feedback visual ao usuário
- Internacionalização desde o início (i18n com dicionários PT-BR/EN-US)

---

## 🚀 Possibilidades de Expansão

| Feature | Descrição |
|---|---|
| 🔐 **Autenticação** | Login com Azure AD / OAuth para múltiplos usuários |
| ⭐ **Favoritos** | Sistema de favoritar recursos por usuário |
| 📊 **Dashboard** | Gráficos com métricas (recursos por tipo, tags populares, crescimento) |
| 🤖 **IA Generativa** | Resumo automático de recursos com Azure OpenAI |
| 🔎 **Busca Semântica** | Azure AI Search para busca inteligente por contexto |
| 📱 **PWA** | Transformar em Progressive Web App para acesso mobile |
| 🔔 **Notificações** | Alertas de novos recursos via Azure Functions + email |
| 🏷️ **Auto-tagging** | Sugestão automática de tags com NLP |
| 📈 **Analytics** | Tracking de cliques e recursos mais acessados |
| 🐳 **Docker** | Containerização para deploy simplificado no Azure Container Apps |

---

## 👨‍💻 Autor

Desenvolvido por **Claudio Polegato Junior** como parte do bootcamp da [DIO](https://dio.me).

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/claudio-polegato-junior)
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/JuniorPolegato)

---

<div align="center">

Feito com 💚 e ☁️ Azure

</div>
