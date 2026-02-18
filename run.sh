#!/bin/bash

# ============================================================
# run.sh - PoleFinancesAZ
# Verifica, cria e ativa o ambiente virtual, depois roda o app
# ============================================================

VENV_DIR=".venv"
REQUIREMENTS="requirements.txt"
APP="app.py"
SQL_SCRIPT="setup_database.sql"

# Cores para mensagens
GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
CYAN="\033[0;36m"
NC="\033[0m" # No Color

echo -e "${GREEN}🚀 PoleFinancesAZ - Iniciando...${NC}"
echo ""

# --- 1. Verificar se o ambiente virtual existe ---
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}⚠️  Ambiente virtual '$VENV_DIR' não encontrado. Criando...${NC}"
    python3 -m venv "$VENV_DIR"

    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Erro ao criar o ambiente virtual. Verifique se o python3-venv está instalado:${NC}"
        echo -e "${RED}   sudo apt install python3-venv  (Debian/Ubuntu)${NC}"
        echo -e "${RED}   sudo dnf install python3-venv  (Fedora)${NC}"
        exit 1
    fi

    echo -e "${GREEN}✅ Ambiente virtual criado com sucesso!${NC}"
    echo ""
fi

# --- 2. Verificar se já está ativo ---
if [ -z "$VIRTUAL_ENV" ] || [ "$VIRTUAL_ENV" != "$(realpath "$VENV_DIR")" ]; then
    echo -e "${YELLOW}🔄 Ativando ambiente virtual '$VENV_DIR'...${NC}"
    source "$VENV_DIR/bin/activate"

    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Erro ao ativar o ambiente virtual.${NC}"
        exit 1
    fi

    echo -e "${GREEN}✅ Ambiente virtual ativado: $VIRTUAL_ENV${NC}"
    echo ""
else
    echo -e "${GREEN}✅ Ambiente virtual já está ativo: $VIRTUAL_ENV${NC}"
    echo ""
fi

# --- 3. Verificar e instalar dependências se necessário ---
if [ -f "$REQUIREMENTS" ]; then
    NEEDS_INSTALL=false

    while IFS= read -r package || [ -n "$package" ]; do
        # Ignora linhas vazias e comentários
        package=$(echo "$package" | sed 's/#.*//' | xargs)
        [ -z "$package" ] && continue

        # Extrai só o nome do pacote (sem versão)
        pkg_name=$(echo "$package" | sed 's/[>=<!\[].*//;s/-/_/g')

        if ! pip show "$pkg_name" > /dev/null 2>&1; then
            NEEDS_INSTALL=true
            break
        fi
    done < "$REQUIREMENTS"

    if [ "$NEEDS_INSTALL" = true ]; then
        echo -e "${YELLOW}📦 Instalando/atualizando dependências...${NC}"
        pip install --upgrade pip -q
        pip install -r "$REQUIREMENTS" -q

        if [ $? -ne 0 ]; then
            echo -e "${RED}❌ Erro ao instalar dependências.${NC}"
            exit 1
        fi

        echo -e "${GREEN}✅ Dependências instaladas com sucesso!${NC}"
        echo ""
    else
        echo -e "${GREEN}✅ Todas as dependências já estão instaladas.${NC}"
        echo ""
    fi
else
    echo -e "${YELLOW}⚠️  Arquivo '$REQUIREMENTS' não encontrado. Pulando instalação de dependências.${NC}"
    echo ""
fi

# --- 4. Verificar se o arquivo .env existe ---
if [ ! -f ".env" ]; then
    echo -e "${RED}⚠️  Arquivo '.env' não encontrado! Crie-o com as credenciais do Azure SQL Server.${NC}"
    echo -e "${YELLOW}   Exemplo:${NC}"
    echo "   SQL_SERVER_NAME=seu_servidor.database.windows.net"
    echo "   SQL_DATABASE_NAME=seu_banco"
    echo "   SQL_USERNAME=seu_usuario"
    echo "   SQL_PASSWORD=sua_senha"
    echo ""
    echo -e "${RED}❌ Não é possível continuar sem o arquivo '.env'. Abortando.${NC}"
    exit 1
fi

# --- 5. Verificar se o script SQL já foi executado ---
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}📋 VERIFICAÇÃO DO BANCO DE DADOS${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

if [ -f "$SQL_SCRIPT" ]; then
    echo -e "${YELLOW}📄 Script SQL encontrado: ${SQL_SCRIPT}${NC}"
else
    echo -e "${YELLOW}⚠️  Script '${SQL_SCRIPT}' não encontrado no diretório atual.${NC}"
fi

echo ""
echo -e "${YELLOW}❓ Você já executou o script SQL (${SQL_SCRIPT}) no Azure SQL Server?${NC}"
echo -e "${YELLOW}   Este script cria a tabela 'Recursos' e insere os dados iniciais.${NC}"
echo ""
echo -e "   ${GREEN}[S/s]${NC} Sim, já executei. Continuar normalmente."
echo -e "   ${RED}[N/n]${NC} Não, ainda não executei."
echo -e "   ${CYAN}[P/p]${NC} Pular esta verificação e continuar mesmo assim."
echo ""

while true; do
    read -rp "👉 Sua resposta (S/N/P): " resposta
    case "$resposta" in
        [Ss])
            echo ""
            echo -e "${GREEN}✅ Ótimo! Continuando com a inicialização do app...${NC}"
            echo ""
            break
            ;;
        [Nn])
            echo ""
            echo -e "${RED}⚠️  O banco de dados precisa ser configurado antes de rodar o app.${NC}"
            echo ""
            echo -e "${YELLOW}   Execute o script '${SQL_SCRIPT}' no seu Azure SQL Server usando uma das opções:${NC}"
            echo ""
            echo -e "   ${CYAN}Opção 1 - DBeaver:${NC}"
            echo "     1. Abra o DBeaver e crie uma nova conexão (Database > New Connection)"
            echo "     2. Selecione 'SQL Server' como driver"
            echo "     3. Preencha Host, Database, Username e Password conforme o .env"
            echo "     4. Clique em 'Test Connection' para validar"
            echo "     5. Abra o arquivo ${SQL_SCRIPT} (File > Open File)"
            echo "     6. Execute com Ctrl+Enter ou clique no botão ▶ (Execute SQL)"
            echo ""
            echo -e "   ${CYAN}Opção 2 - Azure Data Studio:${NC}"
            echo "     Abra o arquivo, conecte ao servidor e execute (F5)"
            echo ""
            echo -e "   ${CYAN}Opção 3 - sqlcmd (linha de comando):${NC}"
            echo "     sqlcmd -S seu_servidor.database.windows.net \\"
            echo "            -U seu_usuario \\"
            echo "            -P sua_senha \\"
            echo "            -d seu_banco \\"
            echo "            -i ${SQL_SCRIPT}"
            echo ""
            echo -e "   ${CYAN}Opção 4 - Portal Azure:${NC}"
            echo "     Acesse o Query Editor no portal do Azure SQL Database"
            echo "     e cole o conteúdo do arquivo ${SQL_SCRIPT}"
            echo ""
            echo -e "${YELLOW}   Após executar o script, rode novamente:${NC}"
            echo -e "   ${GREEN}./run.sh${NC}"
            echo ""
            exit 0
            ;;
        [Pp])
            echo ""
            echo -e "${YELLOW}⏭️  Pulando verificação. Se o banco não estiver configurado, o app pode apresentar erros.${NC}"
            echo ""
            break
            ;;
        *)
            echo -e "${RED}   Resposta inválida. Digite S, N ou P.${NC}"
            ;;
    esac
done

# --- 6. Rodar a aplicação ---
echo -e "${GREEN}🌐 Iniciando Streamlit...${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

streamlit run "$APP" --server.headless true
