#!/bin/bash

# Script de inicialização do Dashboard Mercado Livre
echo "🚀 Configurando Dashboard de Precificação Mercado Livre"
echo "=================================================="

# Verificar se Python está instalado
if ! command -v python &> /dev/null; then
    echo "❌ Python não encontrado. Instale Python 3.8+ primeiro."
    exit 1
fi

echo "✅ Python encontrado: $(python --version)"

# Verificar se pip está instalado
if ! command -v pip &> /dev/null; then
    echo "❌ pip não encontrado. Instale pip primeiro."
    exit 1
fi

echo "✅ pip encontrado"

# Instalar dependências
echo ""
echo "📦 Instalando dependências..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Erro ao instalar dependências"
    exit 1
fi

echo "✅ Dependências instaladas"

# Verificar arquivo .env
if [ ! -f ".env" ]; then
    echo ""
    echo "⚙️ Configurando arquivo .env..."
    cp .env.example .env
    echo "📝 Arquivo .env criado. EDITE-O com suas credenciais Supabase!"
    echo "   SUPABASE_URL=https://seu-projeto.supabase.co"
    echo "   SUPABASE_ANON_KEY=sua_anon_key_aqui"
else
    echo "✅ Arquivo .env já existe"
fi

# Executar testes
echo ""
echo "🧪 Executando testes de integração..."
python teste_integracao.py

# Oferecer opções
echo ""
echo "🎯 Próximos passos:"
echo "1. Edite o arquivo .env com suas credenciais Supabase"
echo "2. Execute: streamlit run dashboard_novo.py"
echo "3. Para migrar dados existentes: python migrar_dados.py"
echo ""
echo "📚 Documentação completa: README.md"
echo "🎉 Configuração concluída!"