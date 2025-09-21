# 🚀 Guia de Deploy no Streamlit Cloud

## ✅ **Agora SIM pode fazer o deploy!**

### 📋 **Pré-requisitos:**
1. Repositório Git (GitHub, GitLab, etc.)
2. Conta no [Streamlit Cloud](https://share.streamlit.io/)

### 🔧 **Passos para Deploy:**

#### 1. **Fazer Commit dos Arquivos**
```bash
git add .
git commit -m "Dashboard ML - pronto para deploy"
git push origin main
```

#### 2. **Configurar no Streamlit Cloud**
- Acesse: https://share.streamlit.io/
- Conecte seu repositório GitHub
- Escolha o arquivo: **`app.py`**
- Branch: `main`

#### 3. **Configurar Secrets**
No painel do Streamlit Cloud, vá em **Settings > Secrets** e adicione:

```toml
[secrets]
SUPABASE_URL = "https://yfxtyouhngjlzxfommfx.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlmeHR5b3VobmdqbHp4Zm9tbWZ4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTc1MjI5MDQsImV4cCI6MjA3MzA5ODkwNH0.mbzOTAZN2z9kp0BhQ88Vm36aztCY83cGtHHCIA5sjfA"
```

#### 4. **Deploy Automático**
- O Streamlit Cloud fará o deploy automaticamente
- Aguarde alguns minutos para instalação das dependências
- O app estará disponível na URL fornecida

### 🎯 **Arquivos Importantes:**
- ✅ `app.py` - Arquivo principal do Streamlit
- ✅ `requirements.txt` - Dependências
- ✅ `backend_supabase.py` - Backend Supabase
- ✅ `calculadora_ml.py` - Calculadora (fallback)
- ✅ `controle_estoque.py` - Estoque local (fallback)
- ✅ `.gitignore` - Arquivos ignorados

### ⚡ **Sistema de Fallback Automático:**
- **1ª Opção**: Backend Supabase (nuvem)
- **2ª Opção**: Sistema local (arquivos JSON)
- **Resultado**: App sempre funciona!

### 🔍 **Testando Localmente Antes do Deploy:**
```bash
# Instalar dependências
pip install -r requirements.txt

# Executar
streamlit run app.py
```

### 🚨 **Importantes:**
1. **NÃO** commite o arquivo `.env` (está no .gitignore)
2. **SIM** use as secrets do Streamlit Cloud
3. **SIM** pode fazer deploy direto - tudo está configurado!

### 🎉 **Pronto!**
Seu dashboard estará disponível 24/7 na URL do Streamlit Cloud com:
- ✅ Backend Supabase funcionando
- ✅ Todas as funcionalidades preservadas
- ✅ Sistema de fallback para alta disponibilidade
- ✅ Interface responsiva e profissional