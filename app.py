import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date
import os

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Vendas Mercado Livre",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Função para obter credenciais (funciona tanto local quanto Streamlit Cloud)
def get_credentials():
    """Obtém credenciais do .env local ou secrets do Streamlit Cloud"""
    # Tentar primeiro secrets do Streamlit Cloud
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_ANON_KEY"]
        return url, key
    except:
        # Fallback para arquivo .env local
        try:
            from dotenv import load_dotenv
            load_dotenv()
            url = os.getenv('SUPABASE_URL')
            key = os.getenv('SUPABASE_ANON_KEY')
            return url, key
        except:
            return None, None

# Importações condicionais para backend
def initialize_backend():
    """Inicializa backend com fallback hierárquico"""
    url, key = get_credentials()
    
    if url and key:
        # Configurar variáveis de ambiente temporariamente
        os.environ['SUPABASE_URL'] = url
        os.environ['SUPABASE_ANON_KEY'] = key
        
        try:
            from backend_supabase import ControleEstoqueSupabase, CalculadoraMLSupabase
            
            # Testar conexão
            estoque = ControleEstoqueSupabase()
            calc = CalculadoraMLSupabase()
            
            # Teste básico
            estoque.listar_compras()
            st.success("✅ Conectado ao Supabase!")
            return calc, estoque, "supabase"
            
        except Exception as e:
            st.warning(f"⚠️ Erro na conexão Supabase: {str(e)}")
    
    # Fallback para sistema local
    try:
        from calculadora_ml import CalculadoraML
        from controle_estoque import ControleEstoque
        
        st.info("📁 Usando sistema local como fallback...")
        calc = CalculadoraML()
        estoque = ControleEstoque()
        return calc, estoque, "local"
        
    except Exception as e:
        st.error(f"❌ Erro no sistema local: {str(e)}")
        return None, None, "error"

# CSS customizado
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6600;
    }
    .profit-positive {
        color: #28a745;
        font-weight: bold;
    }
    .profit-negative {
        color: #dc3545;
        font-weight: bold;
    }
    .main-header {
        color: #ff6600;
        text-align: center;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Função principal do dashboard"""
    st.markdown("<h1 class='main-header'>💰 Dashboard de Vendas - Mercado Livre</h1>", unsafe_allow_html=True)
    
    # Inicializar sistema
    calc, estoque, sistema_tipo = initialize_backend()
    
    if not calc or not estoque:
        st.error("❌ Não foi possível inicializar o sistema!")
        st.info("🔧 Verifique as configurações do Supabase nas secrets do Streamlit Cloud")
        return
    
    # Mostrar tipo de sistema em uso
    if sistema_tipo == "supabase":
        st.sidebar.success("🌐 Usando Supabase")
    elif sistema_tipo == "local":
        st.sidebar.info("🏠 Usando sistema local")
    
    # Navegação por abas
    tab1, tab2, tab3 = st.tabs(["🧮 Simulador de Custos", "📦 Controle de Estoque", "📊 Relatórios"])
    
    with tab1:
        simulador_custos(calc, estoque)
    
    with tab2:
        controle_estoque_interface(estoque)
    
    with tab3:
        relatorios_interface(estoque, calc)

def simulador_custos(calc, estoque):
    """Interface do simulador de custos"""
    
    # Opção para usar dados do estoque
    st.subheader("🔄 Fonte dos Dados")
    
    col_opcao1, col_opcao2 = st.columns(2)
    
    with col_opcao1:
        usar_estoque = st.checkbox("📦 Usar produto do estoque", help="Selecionar produto já cadastrado")
    
    with col_opcao2:
        if usar_estoque:
            try:
                compras = estoque.obter_compras() if hasattr(estoque, 'obter_compras') else estoque.listar_compras()
                if compras:
                    opcoes_produtos = [f"{compra.get('produto', 'Produto sem nome')} (ID: {compra.get('id', 'N/A')})" for compra in compras]
                    produto_selecionado = st.selectbox("Selecione o produto:", opcoes_produtos)
                    
                    if produto_selecionado:
                        # Extrair ID do produto selecionado
                        produto_id = produto_selecionado.split("(ID: ")[-1].replace(")", "")
                        compra_selecionada = next((c for c in compras if str(c.get('id', '')) == produto_id), None)
                else:
                    st.info("Nenhum produto encontrado no estoque.")
                    compra_selecionada = None
                    usar_estoque = False
            except Exception as e:
                st.warning(f"Erro ao carregar produtos: {str(e)}")
                compra_selecionada = None
                usar_estoque = False
        else:
            compra_selecionada = None
    
    st.subheader("💰 Dados do Produto")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if usar_estoque and compra_selecionada:
            custo_produto_unidade = st.number_input(
                "Custo por unidade (R$):",
                value=float(compra_selecionada.get('custo_produto_unidade', 0)),
                min_value=0.01,
                step=0.01,
                format="%.2f"
            )
            unidades_compradas = st.number_input(
                "Unidades compradas:",
                value=int(compra_selecionada.get('unidades_compradas', 1)),
                min_value=1,
                step=1
            )
            frete_fornecedor = st.number_input(
                "Frete total do fornecedor (R$):",
                value=float(compra_selecionada.get('frete_fornecedor', 0)),
                min_value=0.0,
                step=0.01,
                format="%.2f"
            )
        else:
            custo_produto_unidade = st.number_input(
                "Custo por unidade (R$):",
                value=10.0,
                min_value=0.01,
                step=0.01,
                format="%.2f"
            )
            unidades_compradas = st.number_input(
                "Unidades compradas:",
                value=1,
                min_value=1,
                step=1
            )
            frete_fornecedor = st.number_input(
                "Frete total do fornecedor (R$):",
                value=0.0,
                min_value=0.0,
                step=0.01,
                format="%.2f"
            )
    
    with col2:
        preco_venda = st.number_input(
            "Preço de venda no ML (R$):",
            value=50.0,
            min_value=0.01,
            step=0.01,
            format="%.2f"
        )
        
        modalidade = st.selectbox(
            "Modalidade do anúncio:",
            ["Clássico", "Premium"],
            help="Clássico: 14% de taxa | Premium: 16.5% de taxa"
        )
        
        imposto_opcional = st.number_input(
            "Imposto opcional (R$):",
            value=0.0,
            min_value=0.0,
            step=0.01,
            format="%.2f",
            help="Para quando não tiver MEI, deixe em 0"
        )
    
    # Botão para calcular
    if st.button("🧮 Calcular Rentabilidade", type="primary"):
        with st.spinner("Calculando..."):
            try:
                resultado = calc.calcular_completo_com_imposto_opcional(
                    preco_venda, custo_produto_unidade, unidades_compradas,
                    frete_fornecedor, modalidade, imposto_opcional
                )
                
                exibir_resultados(resultado, preco_venda)
                
            except Exception as e:
                st.error(f"Erro no cálculo: {str(e)}")

def exibir_resultados(resultado, preco_venda):
    """Exibe os resultados dos cálculos"""
    
    st.subheader("📊 Resultados da Análise")
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💰 Margem de Contribuição",
            f"R$ {resultado['margem_contribuicao']:.2f}",
            delta=f"{resultado['margem_percentual']:.1f}%"
        )
    
    with col2:
        st.metric(
            "💸 Repasse Líquido ML",
            f"R$ {resultado['repasse_liquido']:.2f}",
            delta=f"{((resultado['repasse_liquido']/preco_venda)*100):.1f}% do preço"
        )
    
    with col3:
        st.metric(
            "🏷️ Custo Total",
            f"R$ {resultado['custo_produto_total']:.2f}"
        )
    
    with col4:
        st.metric(
            "📋 Impostos Totais",
            f"R$ {resultado['imposto_total']:.2f}"
        )
    
    # Detalhamento das taxas
    st.subheader("🔍 Detalhamento das Taxas")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Taxas do Mercado Livre:**")
        st.write(f"• Tarifa de venda: R$ {resultado['tarifa_venda']:.2f}")
        st.write(f"• Taxa fixa: R$ {resultado['taxa_fixa']:.2f}")
        st.write(f"• Frete grátis: R$ {resultado['frete_gratis']:.2f}")
    
    with col2:
        st.markdown("**Impostos:**")
        st.write(f"• Simples Nacional (4%): R$ {resultado['imposto_simples']:.2f}")
        st.write(f"• Imposto opcional: R$ {resultado['imposto_opcional']:.2f}")
        st.write(f"• **Total impostos: R$ {resultado['imposto_total']:.2f}**")
    
    # Gráfico de composição do preço
    criar_grafico_composicao(resultado, preco_venda)
    
    # Análise de viabilidade
    if resultado['margem_contribuicao'] > 0:
        st.success(f"✅ **Produto VIÁVEL** - Margem de {resultado['margem_percentual']:.1f}%")
    else:
        st.error(f"❌ **Produto INVIÁVEL** - Prejuízo de R$ {abs(resultado['margem_contribuicao']):.2f}")

def criar_grafico_composicao(resultado, preco_venda):
    """Cria gráfico de composição do preço de venda"""
    
    # Dados para o gráfico
    categorias = ['Margem', 'Custo Total', 'Tarifa ML', 'Taxa Fixa', 'Frete Grátis', 'Impostos']
    valores = [
        max(0, resultado['margem_contribuicao']),  # Só mostrar margem positiva
        resultado['custo_produto_total'],
        resultado['tarifa_venda'],
        resultado['taxa_fixa'],
        resultado['frete_gratis'],
        resultado['imposto_total']
    ]
    
    cores = ['#28a745', '#6c757d', '#ff6600', '#ffc107', '#17a2b8', '#dc3545']
    
    # Gráfico de barras horizontais
    fig = go.Figure(data=[
        go.Bar(
            y=categorias,
            x=valores,
            orientation='h',
            marker_color=cores,
            text=[f'R$ {v:.2f}' for v in valores],
            textposition='inside'
        )
    ])
    
    fig.update_layout(
        title="Composição do Preço de Venda",
        xaxis_title="Valor (R$)",
        yaxis_title="Componentes",
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

def controle_estoque_interface(estoque):
    """Interface do controle de estoque"""
    
    st.subheader("📦 Controle de Estoque")
    
    # Abas do controle de estoque
    tab_novo, tab_listar, tab_estatisticas = st.tabs(["➕ Nova Compra", "📋 Listar Compras", "📊 Estatísticas"])
    
    with tab_novo:
        cadastrar_nova_compra(estoque)
    
    with tab_listar:
        listar_compras_interface(estoque)
    
    with tab_estatisticas:
        exibir_estatisticas_estoque(estoque)

def cadastrar_nova_compra(estoque):
    """Interface para cadastrar nova compra"""
    
    st.markdown("### ➕ Cadastrar Nova Compra")
    
    with st.form("nova_compra"):
        col1, col2 = st.columns(2)
        
        with col1:
            produto = st.text_input("Nome do produto *", placeholder="Ex: Fita Isolante 3M...")
            custo_unidade = st.number_input("Custo por unidade (R$) *", min_value=0.01, step=0.01, format="%.2f")
            unidades = st.number_input("Unidades compradas *", min_value=1, step=1)
            frete = st.number_input("Frete total (R$)", min_value=0.0, step=0.01, format="%.2f")
        
        with col2:
            data_compra = st.date_input("Data da compra *", value=datetime.now().date())
            data_chegada = st.date_input("Data prevista chegada", value=None)
            observacoes = st.text_area("Observações", placeholder="Informações adicionais...")
        
        custo_total = custo_unidade * unidades + frete
        st.info(f"💰 Custo total calculado: R$ {custo_total:.2f}")
        
        submitted = st.form_submit_button("💾 Cadastrar Compra", type="primary")
        
        if submitted:
            if not produto or custo_unidade <= 0 or unidades <= 0:
                st.error("❌ Preencha todos os campos obrigatórios (*)")
            else:
                dados_compra = {
                    'produto': produto,
                    'custo_produto_unidade': custo_unidade,
                    'unidades_compradas': unidades,
                    'frete_fornecedor': frete,
                    'custo_total': custo_total,
                    'data_compra': data_compra.strftime('%Y-%m-%d'),
                    'data_chegada': data_chegada.strftime('%Y-%m-%d') if data_chegada else None,
                    'observacoes': observacoes
                }
                
                try:
                    if estoque.adicionar_compra(dados_compra):
                        st.success("✅ Compra cadastrada com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao cadastrar compra. Tente novamente.")
                except Exception as e:
                    st.error(f"❌ Erro ao cadastrar: {str(e)}")

def listar_compras_interface(estoque):
    """Interface para listar e gerenciar compras"""
    
    st.markdown("### 📋 Compras Cadastradas")
    
    try:
        # Tentar método do backend Supabase primeiro
        if hasattr(estoque, 'carregar_dataframe'):
            df = estoque.carregar_dataframe()
        else:
            # Fallback para sistema local
            compras = estoque.listar_compras() if hasattr(estoque, 'listar_compras') else estoque.obter_compras()
            df = pd.DataFrame(compras) if compras else pd.DataFrame()
        
        if df.empty:
            st.info("📭 Nenhuma compra cadastrada ainda.")
            return
        
        # Exibir tabela
        colunas_exibir = []
        if 'produto' in df.columns:
            colunas_exibir.append('produto')
        if 'data_compra' in df.columns:
            colunas_exibir.append('data_compra')
        if 'custo_produto_unidade' in df.columns:
            colunas_exibir.append('custo_produto_unidade')
        elif 'valor_unitario' in df.columns:  # Fallback JSON
            colunas_exibir.append('valor_unitario')
        if 'unidades_compradas' in df.columns:
            colunas_exibir.append('unidades_compradas')
        if 'custo_total' in df.columns:
            colunas_exibir.append('custo_total')
        elif 'valor_total' in df.columns:  # Fallback JSON
            colunas_exibir.append('valor_total')
        
        if colunas_exibir:
            st.dataframe(
                df[colunas_exibir],
                use_container_width=True
            )
        
        st.caption(f"📊 Total de {len(df)} compra(s) exibida(s)")
        
    except Exception as e:
        st.error(f"❌ Erro ao carregar compras: {str(e)}")

def exibir_estatisticas_estoque(estoque):
    """Exibe estatísticas do estoque"""
    
    st.markdown("### 📊 Estatísticas do Estoque")
    
    try:
        if hasattr(estoque, 'calcular_estatisticas'):
            stats = estoque.calcular_estatisticas()
        else:
            # Calcular manualmente para sistema local
            compras = estoque.obter_compras() if hasattr(estoque, 'obter_compras') else estoque.listar_compras()
            df = pd.DataFrame(compras) if compras else pd.DataFrame()
            
            if df.empty:
                stats = {
                    'total_compras': 0,
                    'valor_total_investido': 0.0,
                    'total_produtos': 0,
                    'ticket_medio': 0.0
                }
            else:
                custo_col = 'custo_total' if 'custo_total' in df.columns else 'valor_total'
                unidades_col = 'unidades_compradas' if 'unidades_compradas' in df.columns else 'unidades_compradas'
                
                stats = {
                    'total_compras': len(df),
                    'valor_total_investido': float(df[custo_col].sum()),
                    'total_produtos': int(df[unidades_col].sum()) if unidades_col in df.columns else len(df),
                    'ticket_medio': float(df[custo_col].mean())
                }
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("🛒 Total de Compras", stats['total_compras'])
        
        with col2:
            st.metric("💰 Valor Investido", f"R$ {stats['valor_total_investido']:.2f}")
        
        with col3:
            st.metric("📦 Total de Produtos", stats['total_produtos'])
        
        with col4:
            st.metric("🎯 Ticket Médio", f"R$ {stats['ticket_medio']:.2f}")
        
    except Exception as e:
        st.error(f"❌ Erro ao calcular estatísticas: {str(e)}")

def relatorios_interface(estoque, calc):
    """Interface de relatórios"""
    
    st.subheader("📊 Relatórios e Análises")
    
    st.info("🚧 Seção de relatórios básicos")
    
    try:
        # Obter dados
        if hasattr(estoque, 'carregar_dataframe'):
            df = estoque.carregar_dataframe()
        else:
            compras = estoque.obter_compras() if hasattr(estoque, 'obter_compras') else estoque.listar_compras()
            df = pd.DataFrame(compras) if compras else pd.DataFrame()
        
        if not df.empty:
            st.markdown("### 📈 Resumo Geral")
            
            # Adaptar nomes das colunas
            custo_col = 'custo_total' if 'custo_total' in df.columns else 'valor_total'
            produto_col = 'produto' if 'produto' in df.columns else 'nome_produto'
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                total_investido = df[custo_col].sum()
                st.metric("💰 Total Investido", f"R$ {total_investido:.2f}")
            
            with col2:
                produto_mais_caro = df.loc[df[custo_col].idxmax(), produto_col]
                valor_mais_caro = df[custo_col].max()
                st.metric("💎 Produto Mais Caro", f"R$ {valor_mais_caro:.2f}")
                st.caption(produto_mais_caro)
            
            with col3:
                custo_medio_col = 'custo_produto_unidade' if 'custo_produto_unidade' in df.columns else 'valor_unitario'
                if custo_medio_col in df.columns:
                    custo_medio = df[custo_medio_col].mean()
                    st.metric("📊 Custo Médio Unitário", f"R$ {custo_medio:.2f}")
    
    except Exception as e:
        st.error(f"❌ Erro ao gerar relatórios: {str(e)}")

if __name__ == "__main__":
    main()