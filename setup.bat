@echo off
echo 🚀 Configurando Dashboard de Precificação Mercado Livre
echo ==================================================

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado. Instale Python 3.8+ primeiro.
    pause
    exit /b 1
)

echo ✅ Python encontrado
python --version

REM Verificar se pip está instalado
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip não encontrado. Instale pip primeiro.
    pause
    exit /b 1
)

echo ✅ pip encontrado

REM Instalar dependências
echo.
echo 📦 Instalando dependências...
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ Erro ao instalar dependências
    pause
    exit /b 1
)

echo ✅ Dependências instaladas

REM Verificar arquivo .env
if not exist ".env" (
    echo.
    echo ⚙️ Configurando arquivo .env...
    copy .env.example .env
    echo 📝 Arquivo .env criado. EDITE-O com suas credenciais Supabase!
    echo    SUPABASE_URL=https://seu-projeto.supabase.co
    echo    SUPABASE_ANON_KEY=sua_anon_key_aqui
) else (
    echo ✅ Arquivo .env já existe
)

REM Executar testes
echo.
echo 🧪 Executando testes de integração...
python teste_integracao.py

REM Oferecer opções
echo.
echo 🎯 Próximos passos:
echo 1. Edite o arquivo .env com suas credenciais Supabase
echo 2. Execute: streamlit run dashboard_novo.py
echo 3. Para migrar dados existentes: python migrar_dados.py
echo.
echo 📚 Documentação completa: README.md
echo 🎉 Configuração concluída!
pause