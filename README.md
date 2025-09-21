# Dashboard de Precificação Mercado Livre

Sistema completo de precificação e controle de estoque para vendas no Mercado Livre, com frontend em Streamlit e backend/banco de dados no Supabase.

## 🏗️ Arquitetura

- **Frontend**: Streamlit (dashboard_novo.py)
- **Backend**: Supabase Edge Functions
- **Banco de Dados**: PostgreSQL (Supabase)
- **APIs**: REST via Edge Functions

## 🚀 Configuração Inicial

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar Supabase

1. Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

2. Edite o arquivo `.env` com suas credenciais do Supabase:
```env
SUPABASE_URL=https://seu-projeto.supabase.co
SUPABASE_ANON_KEY=sua_anon_key_aqui
```

### 3. Configurar Banco de Dados

As tabelas já foram criadas via migrations. Se precisar recriar:

```sql
-- Tabela principal de compras
CREATE TABLE compras (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    produto VARCHAR(500) NOT NULL,
    data_compra DATE NOT NULL,
    data_chegada DATE,
    custo_produto_unidade DECIMAL(10,2) NOT NULL,
    unidades_compradas INTEGER NOT NULL,
    frete_fornecedor DECIMAL(10,2) DEFAULT 0,
    custo_total DECIMAL(10,2) NOT NULL,
    observacoes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 4. Migrar Dados Existentes (Opcional)

Se você tem dados no arquivo `estoque_dados.json`:

```bash
python migrar_dados.py
```

## 🖥️ Executar o Sistema

### Executar Frontend Streamlit

```bash
streamlit run dashboard_novo.py
```

O dashboard estará disponível em: http://localhost:8501

## 📋 Funcionalidades

### 🧮 Simulador de Custos
- Cálculo de rentabilidade para produtos
- Suporte para modalidades Clássico e Premium
- Cálculo automático de taxas ML, impostos e margem
- Integração com dados do estoque

### 📦 Controle de Estoque  
- Cadastro de compras com detalhes completos
- Listagem e filtros avançados
- Estatísticas e relatórios visuais
- Histórico completo de movimentações

### 📊 Relatórios
- Dashboards interativos com Plotly
- Análises de rentabilidade
- Estatísticas de compras e vendas
- Exportação de dados

## 🔧 Estrutura dos Arquivos

```
├── dashboard_novo.py          # Frontend principal (Streamlit)
├── backend_supabase.py        # Interface para backend Supabase
├── calculadora_ml.py          # Calculadora local (fallback)
├── controle_estoque_supabase.py  # Controle local (fallback)
├── migrar_dados.py           # Script de migração de dados
├── requirements.txt          # Dependências Python
├── .env.example             # Exemplo de configuração
└── README.md               # Este arquivo
```

## 🌐 Edge Functions (Backend)

### Compras API (`/functions/v1/compras-api`)
- `GET /compras-api` - Listar compras
- `POST /compras-api` - Criar compra
- `PUT /compras-api/{id}` - Atualizar compra  
- `DELETE /compras-api/{id}` - Deletar compra

### Calculadora ML (`/functions/v1/calculadora-ml`)
- `POST /calculadora-ml` - Calcular rentabilidade

## 🔄 Sistema de Fallback

O sistema possui fallback automático:

1. **Prioridade 1**: Supabase (backend_supabase.py)
2. **Prioridade 2**: Sistema local (controle_estoque.py + calculadora_ml.py)

Se o Supabase não estiver disponível, o sistema automaticamente usa os arquivos locais.

## 📊 Banco de Dados

### Tabela `compras`
- `id` (UUID) - Identificador único
- `user_id` (VARCHAR) - ID do usuário
- `produto` (VARCHAR) - Nome do produto
- `data_compra` (DATE) - Data da compra
- `data_chegada` (DATE) - Data prevista de chegada
- `custo_produto_unidade` (DECIMAL) - Custo por unidade
- `unidades_compradas` (INTEGER) - Quantidade comprada
- `frete_fornecedor` (DECIMAL) - Valor do frete
- `custo_total` (DECIMAL) - Custo total calculado
- `observacoes` (TEXT) - Observações adicionais
- `created_at` (TIMESTAMP) - Data de criação
- `updated_at` (TIMESTAMP) - Data de atualização

## 🔒 Segurança

- Row Level Security (RLS) habilitado
- Autenticação via session_state (temporário)
- Validação de dados no frontend e backend
- Sanitização de inputs

## 🛠️ Desenvolvimento

### Executar Testes

```bash
python teste_completo.py
```

### Contribuir

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs do Streamlit
2. Confirme as configurações do .env
3. Teste a conectividade com Supabase
4. Verifique se as Edge Functions estão ativas

## 🔮 Próximos Passos

- [ ] Implementar autenticação real
- [ ] Adicionar mais relatórios
- [ ] Sistema de alertas de estoque
- [ ] Integração com APIs do Mercado Livre
- [ ] Backup automático de dados
- [ ] Temas personalizáveis