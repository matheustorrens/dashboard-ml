import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date
from calculadora_ml import CalculadoraML
from controle_estoque_supabase import ControleEstoqueSupabase as ControleEstoque
import os

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Vendas Mercado Livre",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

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

def inicializar_estoque():
    """Inicializa o controle de estoque com fallback para JSON local"""
    try:
        # Tenta usar Supabase
        estoque = ControleEstoque()
        # Testa a conexão
        estoque.listar_compras()
        st.success("✅ Conectado ao Supabase!")
        return estoque
    except Exception as e:
        st.warning(f"⚠️ Erro na conexão Supabase: {str(e)}")
        st.info("📁 Usando sistema local como fallback...")
        # Fallback para sistema local
        try:
            from controle_estoque import ControleEstoque as ControleEstoqueLocal
            return ControleEstoqueLocal()
        except ImportError:
            st.error("❌ Sistema local também não disponível!")
            return None

def main():
    """Função principal do dashboard"""
    st.markdown("<h1 class='main-header'>💰 Dashboard de Vendas - Mercado Livre</h1>", unsafe_allow_html=True)
    
    # Inicializar classes
    calc = CalculadoraML()
    estoque = inicializar_estoque()
    
    if estoque is None:
        st.error("❌ Não foi possível inicializar o sistema de estoque!")
        return
    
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
            compras = estoque.obter_compras()
            if compras:
                opcoes_compras = [f"ID {c['id']} - {c['nome_produto']} ({c['data_compra']})" for c in compras]
                
                # Permitir seleção múltipla
                compras_selecionadas = st.multiselect(
                    "Selecionar compra(s):",
                    opcoes_compras,
                    help="Você pode selecionar múltiplas compras para simular em lote"
                )
                
                # Se houver seleções, processar apenas a primeira para exibição inicial
                if compras_selecionadas:
                    compra_id = int(compras_selecionadas[0].split(" ")[1])
                    dados_compra = estoque.obter_compra_por_id(compra_id)
                    
                    # Mostrar quantas compras foram selecionadas
                    if len(compras_selecionadas) > 1:
                        st.info(f"📦 {len(compras_selecionadas)} produtos selecionados. Exibindo dados do primeiro para configuração.")
            else:
                st.info("Nenhuma compra cadastrada no estoque")
                usar_estoque = False
    
    # Layout em duas colunas
    col_sidebar, col_main = st.columns([1, 3])
    
    with col_sidebar:
        st.subheader("📊 Dados do Produto")
        
        # Se usar estoque, preencher automaticamente
        if usar_estoque and 'dados_compra' in locals() and dados_compra:
            st.info(f"📦 Produto: {dados_compra['nome_produto']}")
            preco_venda = st.number_input(
                "💵 Preço de Venda (R$)",
                min_value=0.01,
                value=99.90,
                step=0.01,
                help="Valor final de venda do produto ao cliente"
            )
            
            custo_produto = dados_compra['valor_unitario']
            unidades_compradas = dados_compra['unidades_compradas']
            frete_fornecedor = dados_compra['frete_total']
            
            st.write(f"🏷️ **Custo por Unidade:** R$ {custo_produto:.2f}")
            st.write(f"📦 **Unidades Compradas:** {unidades_compradas:,}")
            st.write(f"🚚 **Frete Total:** R$ {frete_fornecedor:.2f}")
            
        else:
            # Inputs manuais
            preco_venda = st.number_input(
                "💵 Preço de Venda (R$)",
                min_value=0.01,
                value=99.90,
                step=0.01,
                help="Valor final de venda do produto ao cliente"
            )
            
            custo_produto = st.number_input(
                "🏷️ Custo do Produto por Unidade (R$)",
                min_value=0.00,
                value=3.23,
                step=0.01,
                help="Custo de aquisição de uma única unidade"
            )
            
            unidades_compradas = st.number_input(
                "📦 Unidades Compradas do Fornecedor",
                min_value=1,
                value=50,
                step=1,
                help="Número total de unidades no pedido"
            )
            
            frete_fornecedor = st.number_input(
                "🚚 Frete do Fornecedor (R$)",
                min_value=0.00,
                value=19.38,
                step=0.01,
                help="Custo total de frete do fornecedor"
            )
        
        modalidade = st.selectbox(
            "🏪 Modalidade ML",
            ["Clássico", "Premium"],
            help="Clássico: 14% de taxa | Premium: 16.5% de taxa"
        )
        
        incluir_imposto = st.checkbox(
            "🧾 Incluir Imposto (4%)",
            help="Marque se for MEI ou tiver que pagar impostos"
        )
        
        # Botão de cálculo
        if st.button("🧮 Calcular", type="primary", use_container_width=True):
            # Converter imposto para valor decimal se marcado
            imposto_opcional = 0.04 if incluir_imposto else 0.0
            
            # Verificar se há múltiplas compras selecionadas
            if usar_estoque and 'compras_selecionadas' in locals() and len(compras_selecionadas) > 1:
                # Processar múltiplas compras
                resultados_multiplos = []
                for compra_str in compras_selecionadas:
                    compra_id = int(compra_str.split(" ")[1])
                    dados_compra_lote = estoque.obter_compra_por_id(compra_id)
                    
                    resultado_lote = calc.calcular_completo_com_imposto_opcional(
                        preco_venda_produto=preco_venda,
                        custo_produto_unidade=dados_compra_lote['valor_unitario'],
                        unidades_compradas_fornecedor=dados_compra_lote['unidades_compradas'],
                        frete_fornecedor=dados_compra_lote['frete_total'],
                        modalidade_anuncio=modalidade,
                        imposto_opcional=imposto_opcional
                    )
                    
                    # Adicionar informações do produto ao resultado
                    resultado_lote['nome_produto'] = dados_compra_lote['nome_produto']
                    resultado_lote['id_compra'] = dados_compra_lote['id']
                    resultados_multiplos.append(resultado_lote)
                
                # Salvar resultados múltiplos
                st.session_state['resultados_multiplos'] = resultados_multiplos
                st.session_state['ultimo_resultado'] = resultados_multiplos[0]  # Primeiro para compatibilidade
            else:
                # Cálculo individual (lógica original)
                resultado = calc.calcular_completo_com_imposto_opcional(
                    preco_venda_produto=preco_venda,
                    custo_produto_unidade=custo_produto,
                    unidades_compradas_fornecedor=unidades_compradas,
                    frete_fornecedor=frete_fornecedor,
                    modalidade_anuncio=modalidade,
                    imposto_opcional=imposto_opcional
                )
                
                # Salvar resultado individual
                st.session_state['ultimo_resultado'] = resultado
                if 'resultados_multiplos' in st.session_state:
                    del st.session_state['resultados_multiplos']  # Limpar resultados múltiplos anteriores
    
    with col_main:
        st.subheader("📈 Resultados da Análise")
        
        # === EXIBIR RESULTADOS MÚLTIPLOS ===
        if 'resultados_multiplos' in st.session_state and len(st.session_state['resultados_multiplos']) > 1:
            st.markdown("### 📊 Comparação de Múltiplos Produtos")
            
            resultados_multiplos = st.session_state['resultados_multiplos']
            
            # Criar tabela comparativa
            dados_comparacao = []
            for i, resultado in enumerate(resultados_multiplos):
                custos = resultado['custos']
                resultados_calc = resultado['resultados']
                inputs = resultado['inputs']
                
                dados_comparacao.append({
                    'ID': resultado.get('id_compra', f'Item {i+1}'),
                    'Produto': resultado.get('nome_produto', 'N/A'),
                    'Preço Venda': f"R$ {inputs['preco_venda_produto']:.2f}",
                    'Repasse Líquido': f"R$ {resultados_calc['repasse_liquido']:.2f}",
                    'Margem': f"{resultados_calc['margem_percentual']:.1f}%",
                    'Margem R$': f"R$ {resultados_calc['margem_contribuicao']:.2f}",
                    'Total Custos': f"R$ {resultados_calc['total_custos']:.2f}"
                })
            
            # Exibir tabela
            df_comparacao = pd.DataFrame(dados_comparacao)
            st.dataframe(df_comparacao, use_container_width=True, hide_index=True)
            
            # Métricas resumo para múltiplos produtos
            col_res1, col_res2, col_res3, col_res4 = st.columns(4)
            
            total_repasse = sum(r['resultados']['repasse_liquido'] for r in resultados_multiplos)
            total_custos = sum(r['resultados']['total_custos'] for r in resultados_multiplos)
            total_margem = sum(r['resultados']['margem_contribuicao'] for r in resultados_multiplos)
            margem_media = sum(r['resultados']['margem_percentual'] for r in resultados_multiplos) / len(resultados_multiplos)
            
            with col_res1:
                st.metric("💰 Repasse Total", f"R$ {total_repasse:.2f}")
            
            with col_res2:
                st.metric("💸 Custos Totais", f"R$ {total_custos:.2f}")
            
            with col_res3:
                st.metric("🎯 Margem Total", f"R$ {total_margem:.2f}")
            
            with col_res4:
                st.metric("📊 Margem Média", f"{margem_media:.1f}%")
            
            # Gráfico comparativo
            st.markdown("#### 📊 Comparação Visual")
            
            nomes_produtos = [r.get('nome_produto', f"Produto {i+1}")[:20] + "..." if len(r.get('nome_produto', '')) > 20 else r.get('nome_produto', f"Produto {i+1}") for i, r in enumerate(resultados_multiplos)]
            margens = [r['resultados']['margem_percentual'] for r in resultados_multiplos]
            
            fig_comparacao = go.Figure()
            fig_comparacao.add_trace(go.Bar(
                x=nomes_produtos,
                y=margens,
                name="Margem %",
                text=[f"{m:.1f}%" for m in margens],
                textposition='outside'
            ))
            
            fig_comparacao.update_layout(
                title="Comparação de Margens entre Produtos",
                xaxis_title="Produtos",
                yaxis_title="Margem (%)",
                height=400
            )
            
            st.plotly_chart(fig_comparacao, use_container_width=True)
            
            # Seletor para escolher produto para análise detalhada
            st.markdown("#### � Escolha um produto para análise detalhada:")
            opcoes_detalhes = [f"ID {r.get('id_compra', i+1)} - {r.get('nome_produto', f'Produto {i+1}')}" for i, r in enumerate(resultados_multiplos)]
            
            produto_detalhado = st.selectbox(
                "Selecione o produto para ver detalhes:",
                opcoes_detalhes,
                key="produto_detalhado"
            )
            
            # Atualizar o resultado para exibição detalhada
            if produto_detalhado:
                indice_selecionado = opcoes_detalhes.index(produto_detalhado)
                st.session_state['ultimo_resultado'] = resultados_multiplos[indice_selecionado]
            
            st.markdown("---")
            st.markdown("### 📋 Análise Detalhada do Produto Selecionado")
            st.info(f"⬇️ Detalhes do produto: **{produto_detalhado}**")
        
        # === EXIBIR RESULTADO INDIVIDUAL OU PRIMEIRO DOS MÚLTIPLOS ===
        # Exibir resultado se existe no session_state
        if 'ultimo_resultado' in st.session_state:
            resultado = st.session_state['ultimo_resultado']
            
            # Extrair valores da estrutura aninhada
            custos = resultado['custos']
            resultados = resultado['resultados']
            inputs = resultado['inputs']
            
            # Métricas principais
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("💰 Repasse Líquido", f"R$ {resultados['repasse_liquido']:.2f}")
            
            with col2:
                margem_cor = "profit-positive" if resultados['margem_percentual'] > 0 else "profit-negative"
                st.metric("📊 Margem", f"{resultados['margem_percentual']:.1f}%")
            
            with col3:
                st.metric("💸 Total de Custos", f"R$ {resultados['total_custos']:.2f}")
            
            with col4:
                st.metric("🎯 Margem Contribuição", f"R$ {resultados['margem_contribuicao']:.2f}")
            
            # Gráfico de breakdown de custos
            st.subheader("📊 Breakdown de Custos")
            
            # Preparar dados para o gráfico
            labels = ['Custo Produtos', 'Frete Fornecedor', 'Taxa ML', 'Taxa Fixa ML', 'Frete Grátis ML']
            values = [
                custos['custo_produtos_sem_frete'],
                custos['frete_fornecedor'],
                custos['tarifa_venda'],
                custos['taxa_fixa'],
                custos['frete_gratis']
            ]
            
            if custos.get('imposto_opcional', 0) > 0:
                labels.append('Imposto (4%)')
                values.append(custos['imposto_opcional'])
            
            # Criar gráfico de pizza
            fig = go.Figure(data=[go.Pie(
                labels=labels,
                values=values,
                hole=0.3,
                textinfo='label+percent',
                textposition='outside'
            )])
            
            fig.update_layout(
                title="Distribuição de Custos",
                showlegend=True,
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Detalhamento dos valores
            st.subheader("💰 Detalhamento Financeiro")
            
            col_det1, col_det2 = st.columns(2)
            
            with col_det1:
                st.markdown("**📥 Custos:**")
                st.write(f"• Custo produtos: R$ {custos['custo_produtos_sem_frete']:.2f}")
                st.write(f"• Frete fornecedor: R$ {custos['frete_fornecedor']:.2f}")
                st.write(f"• Taxa ML ({inputs['modalidade_anuncio']}): R$ {custos['tarifa_venda']:.2f}")
                st.write(f"• Taxa fixa ML: R$ {custos['taxa_fixa']:.2f}")
                if custos['frete_gratis'] > 0:
                    st.write(f"• Frete grátis ML: R$ {custos['frete_gratis']:.2f}")
                if custos.get('imposto_opcional', 0) > 0:
                    st.write(f"• Imposto (4%): R$ {custos['imposto_opcional']:.2f}")
                st.write(f"**Total custos: R$ {resultados['total_custos']:.2f}**")
            
            with col_det2:
                st.markdown("**📤 Receitas:**")
                st.write(f"• Preço de venda: R$ {inputs['preco_venda_produto']:.2f}")
                st.write(f"• Repasse líquido: R$ {resultados['repasse_liquido']:.2f}")
                st.write(f"• Margem contribuição: R$ {resultados['margem_contribuicao']:.2f}")
                st.write(f"• Margem: {resultados['margem_percentual']:.1f}%")
        
        else:
            st.info("👆 Configure os dados do produto na barra lateral e clique em 'Calcular' para ver os resultados.")
        
        # Análise de cenários
        st.subheader("🎯 Análise de Cenários")
        
        if 'ultimo_resultado' in st.session_state:
            resultado = st.session_state['ultimo_resultado']
            custos = resultado['custos']
            inputs = resultado['inputs']
            
            # Se há múltiplos produtos, oferecer análise em lote
            if 'resultados_multiplos' in st.session_state and len(st.session_state['resultados_multiplos']) > 1:
                analise_tipo = st.radio(
                    "Tipo de análise de cenários:",
                    ["📋 Produto selecionado", "📊 Todos os produtos"],
                    help="Escolha se quer analisar apenas o produto selecionado ou todos os produtos de uma vez"
                )
                
                if analise_tipo == "📊 Todos os produtos":
                    st.markdown("**💡 Sugestões de preço para diferentes margens (todos os produtos):**")
                    
                    resultados_multiplos = st.session_state['resultados_multiplos']
                    margens_objetivo = [10, 20, 30, 40, 50]
                    
                    # Criar tabela com todos os produtos e cenários
                    dados_cenarios_multiplos = []
                    
                    for resultado_produto in resultados_multiplos:
                        custos_produto = resultado_produto['custos']
                        inputs_produto = resultado_produto['inputs']
                        nome_produto = resultado_produto.get('nome_produto', 'N/A')
                        
                        for margem in margens_objetivo:
                            custo_total = custos_produto['custo_produto_total']
                            preco_necessario = custo_total / (1 - margem/100)
                            
                            dados_cenarios_multiplos.append({
                                'Produto': nome_produto,
                                'Margem': f"{margem}%",
                                'Preço Atual': f"R$ {inputs_produto['preco_venda_produto']:.2f}",
                                'Preço Sugerido': f"R$ {preco_necessario:.2f}",
                                'Diferença': f"R$ {(preco_necessario - inputs_produto['preco_venda_produto']):.2f}",
                                'Lucro Total': f"R$ {(preco_necessario - custo_total):.2f}"
                            })
                    
                    df_cenarios_multiplos = pd.DataFrame(dados_cenarios_multiplos)
                    st.dataframe(df_cenarios_multiplos, use_container_width=True, hide_index=True)
                    
                    return  # Sair da função para não mostrar análise individual
            
            st.markdown("**💡 Sugestões de preço para diferentes margens:**")
            
            margens_objetivo = [10, 20, 30, 40, 50]
            cenarios = []
            
            for margem in margens_objetivo:
                # Calcular preço necessário para atingir a margem desejada
                custo_total = custos['custo_produto_total']
                preco_necessario = custo_total / (1 - margem/100)
                
                cenarios.append({
                    'Margem Objetivo': f"{margem}%",
                    'Preço Sugerido': f"R$ {preco_necessario:.2f}",
                    'Lucro Total': f"R$ {(preco_necessario - custo_total):.2f}",
                    'Lucro por Unidade': f"R$ {(preco_necessario - custo_total) / inputs['unidades_compradas_fornecedor']:.2f}"
                })
            
            # Exibir tabela de cenários
            df_cenarios = pd.DataFrame(cenarios)
            st.dataframe(df_cenarios, use_container_width=True, hide_index=True)
        else:
            st.info("📊 Faça um cálculo primeiro para ver as sugestões de cenários.")

def controle_estoque_interface(estoque):
    """Interface de controle de estoque"""
    st.subheader("📦 Controle de Estoque e Compras")
    
    # Abas para organizar o controle de estoque
    tab_cadastro, tab_listagem = st.tabs(["➕ Nova Compra", "📋 Listar Compras"])
    
    with tab_cadastro:
        st.subheader("🛒 Cadastrar Nova Compra")
        
        # Layout em duas colunas
        col1, col2 = st.columns(2)
        
        with col1:
            nome_produto = st.text_input("📦 Nome do Produto", help="Nome descritivo do produto")
            data_compra = st.date_input("📅 Data da Compra", value=date.today())
            data_chegada = st.date_input("📬 Data de Chegada", value=date.today())
            valor_unitario = st.number_input("💰 Valor por Unidade (R$)", min_value=0.01, step=0.01)
        
        with col2:
            unidades_compradas = st.number_input("📦 Quantidade de Unidades", min_value=1, step=1)
            frete_total = st.number_input("🚚 Frete Total (R$)", min_value=0.00, step=0.01)
            valor_total = st.number_input("💳 Valor Total Pago (R$)", min_value=0.01, step=0.01)
            observacoes = st.text_area("📝 Observações", help="Informações adicionais sobre a compra")
        
        if st.button("💾 Salvar Compra", type="primary"):
            if nome_produto:
                compra_id = estoque.adicionar_compra(
                    nome_produto=nome_produto,
                    data_compra=data_compra.strftime("%Y-%m-%d"),
                    data_chegada=data_chegada.strftime("%Y-%m-%d"),
                    valor_unitario=valor_unitario,
                    unidades_compradas=unidades_compradas,
                    frete_total=frete_total,
                    valor_total=valor_total,
                    observacoes=observacoes
                )
                st.success(f"✅ Compra cadastrada com sucesso! ID: {compra_id}")
                st.rerun()
            else:
                st.error("❌ Nome do produto é obrigatório!")
    
    with tab_listagem:
        st.subheader("📋 Compras Cadastradas")
        
        # Filtros
        col_filtro1, col_filtro2 = st.columns(2)
        
        with col_filtro1:
            produtos_unicos = estoque.obter_produtos_unicos()
            if produtos_unicos:
                filtro_produto = st.selectbox("Filtrar por produto:", ["Todos"] + produtos_unicos)
                if filtro_produto == "Todos":
                    filtro_produto = None
            else:
                filtro_produto = None
        
        with col_filtro2:
            usar_filtro_data = st.checkbox("Filtrar por período")
            if usar_filtro_data:
                data_inicio = st.date_input("Data início:", value=date.today().replace(day=1))
                data_fim = st.date_input("Data fim:", value=date.today())
                filtro_periodo = (data_inicio.strftime("%Y-%m-%d"), data_fim.strftime("%Y-%m-%d"))
            else:
                filtro_periodo = None
        
        # Obter compras filtradas
        filtros = {}
        if filtro_produto:
            filtros['produto'] = filtro_produto
        if filtro_periodo:
            filtros['periodo'] = filtro_periodo
        
        compras_filtradas = estoque.obter_compras(
            filtro_periodo=filtro_periodo,
            filtro_produto=filtro_produto
        )
        
        if compras_filtradas:
            # Converter para DataFrame para exibição
            df_compras = pd.DataFrame(compras_filtradas)
            
            # Formatação para exibição
            df_exibicao = df_compras.copy()
            df_exibicao['data_compra'] = pd.to_datetime(df_exibicao['data_compra']).dt.strftime('%d/%m/%Y')
            df_exibicao['data_chegada'] = pd.to_datetime(df_exibicao['data_chegada']).dt.strftime('%d/%m/%Y')
            df_exibicao['valor_unitario'] = df_exibicao['valor_unitario'].apply(lambda x: f"R$ {x:.2f}")
            df_exibicao['frete_total'] = df_exibicao['frete_total'].apply(lambda x: f"R$ {x:.2f}")
            df_exibicao['valor_total'] = df_exibicao['valor_total'].apply(lambda x: f"R$ {x:.2f}")
            
            # Renomear colunas
            colunas_exibir = {
                'id': 'ID',
                'nome_produto': '📦 Produto',
                'data_compra': '📅 Compra',
                'data_chegada': '📬 Chegada',
                'unidades_compradas': '📦 Qtd',
                'valor_unitario': '💰 Unit.',
                'frete_total': '🚚 Frete',
                'valor_total': '💳 Total'
            }
            
            df_final = df_exibicao[list(colunas_exibir.keys())].rename(columns=colunas_exibir)
            st.dataframe(df_final, use_container_width=True, hide_index=True)
            
            # Resumo das compras filtradas
            st.subheader("📊 Resumo")
            col_res1, col_res2, col_res3 = st.columns(3)
            
            with col_res1:
                st.metric("Total de Compras", len(compras_filtradas))
            
            with col_res2:
                total_investido = sum(c['valor_total'] for c in compras_filtradas)
                st.metric("Total Investido", f"R$ {total_investido:.2f}")
            
            with col_res3:
                total_unidades = sum(c['unidades_compradas'] for c in compras_filtradas)
                st.metric("Total de Unidades", f"{total_unidades:,}")
            
            # Opção para deletar compras
            if st.checkbox("🗑️ Modo exclusão"):
                st.warning("⚠️ Cuidado! Esta ação é irreversível.")
                
                compra_para_deletar = st.selectbox(
                    "Selecionar compra para deletar:",
                    options=[c['id'] for c in compras_filtradas],
                    format_func=lambda x: f"ID {x} - {next(c['nome_produto'] for c in compras_filtradas if c['id'] == x)}"
                )
                
                if st.button("🗑️ Deletar Compra", type="secondary"):
                    if estoque.deletar_compra(compra_para_deletar):
                        st.success("✅ Compra deletada com sucesso!")
                        st.rerun()
                    else:
                        st.error("❌ Erro ao deletar compra!")
        else:
            st.info("📝 Nenhuma compra encontrada com os filtros aplicados.")

def relatorios_interface(estoque, calc):
    """Interface de relatórios avançada com filtros de período"""
    st.subheader("📊 Relatórios e Análises de Investimento")
    
    compras = estoque.obter_compras()
    
    if not compras:
        st.info("📝 Cadastre algumas compras primeiro para ver os relatórios.")
        st.markdown("### 🚀 Como começar:")
        st.markdown("1. Vá para a aba **Controle de Estoque**")
        st.markdown("2. Cadastre suas primeiras compras")
        st.markdown("3. Retorne aqui para ver análises detalhadas")
        return
    
    # DataFrame para análises
    df_analise = pd.DataFrame(compras)
    df_analise['data_compra'] = pd.to_datetime(df_analise['data_compra'])
    df_analise = df_analise.sort_values('data_compra')
    
    # === FILTROS DE PERÍODO ===
    st.markdown("### 📅 Filtros de Período")
    
    # Layout em colunas para os filtros
    col_filtro1, col_filtro2 = st.columns([2, 1])
    
    with col_filtro1:
        # Opções de período
        periodo_opcoes = {
            "📅 Todo o período": "todos",
            "📆 Últimos 7 dias": "7d",
            "🗓️ Últimos 30 dias": "30d",
            "📊 Últimos 90 dias": "90d",
            "🗓️ Último ano": "365d",
            "📋 Mês específico": "mes_especifico",
            "📅 Período customizado": "customizado"
        }
        
        periodo_selecionado = st.selectbox(
            "Selecione o período:",
            list(periodo_opcoes.keys()),
            key="filtro_periodo_relatorios"
        )
    
    # Aplicar filtros
    df_filtrado = df_analise.copy()
    data_atual = pd.Timestamp.now()
    
    if periodo_opcoes[periodo_selecionado] == "7d":
        data_inicio = data_atual - pd.Timedelta(days=7)
        df_filtrado = df_filtrado[df_filtrado['data_compra'] >= data_inicio]
        periodo_nome = "Últimos 7 dias"
    elif periodo_opcoes[periodo_selecionado] == "30d":
        data_inicio = data_atual - pd.Timedelta(days=30)
        df_filtrado = df_filtrado[df_filtrado['data_compra'] >= data_inicio]
        periodo_nome = "Últimos 30 dias"
    elif periodo_opcoes[periodo_selecionado] == "90d":
        data_inicio = data_atual - pd.Timedelta(days=90)
        df_filtrado = df_filtrado[df_filtrado['data_compra'] >= data_inicio]
        periodo_nome = "Últimos 90 dias"
    elif periodo_opcoes[periodo_selecionado] == "365d":
        data_inicio = data_atual - pd.Timedelta(days=365)
        df_filtrado = df_filtrado[df_filtrado['data_compra'] >= data_inicio]
        periodo_nome = "Último ano"
    elif periodo_opcoes[periodo_selecionado] == "mes_especifico":
        with col_filtro2:
            mes_ano = st.date_input(
                "Selecione mês/ano:",
                value=data_atual.date(),
                format="MM/YYYY"
            )
        mes_selecionado = pd.Timestamp(mes_ano.year, mes_ano.month, 1)
        proximo_mes = mes_selecionado + pd.DateOffset(months=1)
        df_filtrado = df_filtrado[
            (df_filtrado['data_compra'] >= mes_selecionado) &
            (df_filtrado['data_compra'] < proximo_mes)
        ]
        periodo_nome = f"{mes_ano.strftime('%B de %Y')}"
    elif periodo_opcoes[periodo_selecionado] == "customizado":
        with col_filtro2:
            col_inicio, col_fim = st.columns(2)
            with col_inicio:
                data_inicio = st.date_input("Data início:", value=df_analise['data_compra'].min().date())
            with col_fim:
                data_fim = st.date_input("Data fim:", value=df_analise['data_compra'].max().date())
        
        df_filtrado = df_filtrado[
            (df_filtrado['data_compra'] >= pd.Timestamp(data_inicio)) &
            (df_filtrado['data_compra'] <= pd.Timestamp(data_fim) + pd.Timedelta(days=1))
        ]
        periodo_nome = f"{data_inicio.strftime('%d/%m/%Y')} a {data_fim.strftime('%d/%m/%Y')}"
    else:
        periodo_nome = "Todo o período"
    
    # Verificar se há dados no período
    if df_filtrado.empty:
        st.warning(f"😕 Nenhuma compra encontrada no período: **{periodo_nome}**")
        st.info("💡 Tente selecionar um período diferente ou cadastrar mais compras.")
        return
    
    # === HEADER COM PERÍODO SELECIONADO ===
    st.markdown(f"### 📊 Análise do período: **{periodo_nome}**")
    
    # === MÉTRICAS PRINCIPAIS ===
    st.markdown("---")
    
    # Calcular métricas do período
    total_compras = len(df_filtrado)
    total_investido = df_filtrado['valor_total'].sum()
    total_unidades = df_filtrado['unidades_compradas'].sum()
    produtos_unicos = df_filtrado['nome_produto'].nunique()
    ticket_medio = total_investido / total_compras if total_compras > 0 else 0
    
    # Métricas comparativas (vs período anterior)
    dias_periodo = (df_filtrado['data_compra'].max() - df_filtrado['data_compra'].min()).days + 1
    investimento_por_dia = total_investido / dias_periodo if dias_periodo > 0 else 0
    
    # Layout das métricas
    col1, col2, col3 = st.columns(3)
    col4, col5, col6 = st.columns(3)
    
    with col1:
        st.metric(
            "💰 Total Investido",
            f"R$ {total_investido:,.2f}",
            help="Soma de todos os investimentos no período"
        )
    
    with col2:
        st.metric(
            "🛒 Total de Compras",
            f"{total_compras:,}",
            help="Número de compras realizadas"
        )
    
    with col3:
        st.metric(
            "📦 Total de Unidades",
            f"{total_unidades:,}",
            help="Soma de todas as unidades compradas"
        )
    
    with col4:
        st.metric(
            "🏷️ Produtos Únicos",
            f"{produtos_unicos:,}",
            help="Número de produtos diferentes comprados"
        )
    
    with col5:
        st.metric(
            "🎯 Ticket Médio",
            f"R$ {ticket_medio:,.2f}",
            help="Valor médio por compra"
        )
    
    with col6:
        st.metric(
            "📅 Investimento/Dia",
            f"R$ {investimento_por_dia:,.2f}",
            help="Média de investimento por dia"
        )
    
    # === GRÁFICOS INTERATIVOS ===
    st.markdown("---")
    st.subheader("📈 Análises Visuais")
    
    # Abas para diferentes visualizações
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Evolução Temporal", "🏆 Top Produtos", "📈 Análise Mensal", "🔍 Detalhes"])
    
    with tab1:
        st.markdown("#### 📊 Evolução do Investimento ao Longo do Tempo")
        
        if len(df_filtrado) > 1:
            # Gráfico de linha temporal
            df_temp = df_filtrado.copy()
            df_temp['valor_acumulado'] = df_temp['valor_total'].cumsum()
            
            fig_evolucao = go.Figure()
            
            # Linha de investimento por compra
            fig_evolucao.add_trace(go.Scatter(
                x=df_temp['data_compra'],
                y=df_temp['valor_total'],
                mode='markers+lines',
                name='Investimento por Compra',
                line=dict(color='#1f77b4', width=2),
                marker=dict(size=8)
            ))
            
            # Linha de investimento acumulado
            fig_evolucao.add_trace(go.Scatter(
                x=df_temp['data_compra'],
                y=df_temp['valor_acumulado'],
                mode='lines',
                name='Investimento Acumulado',
                line=dict(color='#ff7f0e', width=3),
                yaxis='y2'
            ))
            
            fig_evolucao.update_layout(
                title="Evolução dos Investimentos",
                xaxis_title="Data",
                yaxis_title="Valor por Compra (R$)",
                yaxis2=dict(
                    title="Valor Acumulado (R$)",
                    overlaying='y',
                    side='right'
                ),
                hovermode='x unified',
                height=500
            )
            
            st.plotly_chart(fig_evolucao, use_container_width=True)
        else:
            st.info("📝 Adicione mais compras para ver a evolução temporal.")
    
    with tab2:
        st.markdown("#### 🏆 Produtos com Maior Investimento")
        
        # Top produtos por investimento
        investimento_por_produto = df_filtrado.groupby('nome_produto').agg({
            'valor_total': 'sum',
            'unidades_compradas': 'sum'
        }).sort_values('valor_total', ascending=False)
        
        fig_produtos = go.Figure()
        fig_produtos.add_trace(go.Bar(
            y=investimento_por_produto.index[:10],  # Top 10
            x=investimento_por_produto['valor_total'][:10],
            orientation='h',
            name="Investimento Total",
            text=[f"R$ {v:,.2f}" for v in investimento_por_produto['valor_total'][:10]],
            textposition='outside'
        ))
        
        fig_produtos.update_layout(
            title="Top 10 Produtos por Investimento",
            xaxis_title="Valor Investido (R$)",
            yaxis_title="Produtos",
            height=500
        )
        
        st.plotly_chart(fig_produtos, use_container_width=True)
        
        # Tabela detalhada
        st.markdown("##### 📋 Detalhes dos Top Produtos")
        tabela_produtos = investimento_por_produto.copy()
        tabela_produtos['valor_total'] = tabela_produtos['valor_total'].apply(lambda x: f"R$ {x:,.2f}")
        tabela_produtos.columns = ['💰 Investimento Total', '📦 Unidades Totais']
        st.dataframe(tabela_produtos, use_container_width=True)
    
    with tab3:
        st.markdown("#### 📈 Análise Mensal de Investimentos")
        
        if len(df_filtrado) > 0:
            # Agrupar por mês
            df_filtrado['mes_ano'] = df_filtrado['data_compra'].dt.to_period('M')
            investimento_mensal = df_filtrado.groupby('mes_ano').agg({
                'valor_total': 'sum',
                'id': 'count',
                'unidades_compradas': 'sum'
            })
            investimento_mensal.columns = ['Total Investido', 'Num Compras', 'Total Unidades']
            
            if len(investimento_mensal) > 0:
                fig_mensal = go.Figure()
                
                # Barras de investimento mensal
                fig_mensal.add_trace(go.Bar(
                    x=[str(m) for m in investimento_mensal.index],
                    y=investimento_mensal['Total Investido'],
                    name="Investimento Mensal",
                    text=[f"R$ {v:,.0f}" for v in investimento_mensal['Total Investido']],
                    textposition='outside'
                ))
                
                fig_mensal.update_layout(
                    title="Investimento por Mês",
                    xaxis_title="Mês/Ano",
                    yaxis_title="Valor Investido (R$)",
                    height=400
                )
                
                st.plotly_chart(fig_mensal, use_container_width=True)
                
                # Tabela mensal
                st.markdown("##### 📊 Resumo Mensal")
                tabela_mensal = investimento_mensal.copy()
                tabela_mensal['Total Investido'] = tabela_mensal['Total Investido'].apply(lambda x: f"R$ {x:,.2f}")
                tabela_mensal['Ticket Médio'] = (investimento_mensal['Total Investido'] / investimento_mensal['Num Compras']).apply(lambda x: f"R$ {x:,.2f}")
                st.dataframe(tabela_mensal, use_container_width=True)
            else:
                st.info("📝 Nenhum dado mensal disponível no período selecionado.")
    
    with tab4:
        st.markdown("#### 🔍 Detalhes de Todas as Compras")
        
        # Tabela detalhada de compras
        df_exibicao = df_filtrado.copy()
        df_exibicao['data_compra'] = df_exibicao['data_compra'].dt.strftime('%d/%m/%Y')
        df_exibicao['valor_total'] = df_exibicao['valor_total'].apply(lambda x: f"R$ {x:,.2f}")
        df_exibicao['valor_unitario'] = df_exibicao['valor_unitario'].apply(lambda x: f"R$ {x:,.2f}")
        df_exibicao['frete_total'] = df_exibicao['frete_total'].apply(lambda x: f"R$ {x:,.2f}")
        
        colunas_exibir = {
            'data_compra': '📅 Data',
            'nome_produto': '🏷️ Produto',
            'unidades_compradas': '📦 Unidades',
            'valor_unitario': '💰 Valor Unit.',
            'frete_total': '🚚 Frete',
            'valor_total': '💵 Total'
        }
        
        df_final = df_exibicao[list(colunas_exibir.keys())].rename(columns=colunas_exibir)
        st.dataframe(df_final, use_container_width=True, hide_index=True)
        
        # Estatísticas do período
        st.markdown("##### 📊 Estatísticas do Período")
        col_stats1, col_stats2 = st.columns(2)
        
        with col_stats1:
            st.markdown(f"- **Primeira compra:** {df_filtrado['data_compra'].min().strftime('%d/%m/%Y')}")
            st.markdown(f"- **Última compra:** {df_filtrado['data_compra'].max().strftime('%d/%m/%Y')}")
            st.markdown(f"- **Duração do período:** {dias_periodo} dias")
        
        with col_stats2:
            st.markdown(f"- **Maior compra:** R$ {df_filtrado['valor_total'].max():,.2f}")
            st.markdown(f"- **Menor compra:** R$ {df_filtrado['valor_total'].min():,.2f}")
            st.markdown(f"- **Valor médio por unidade:** R$ {(df_filtrado['valor_total'].sum() / df_filtrado['unidades_compradas'].sum()):,.2f}")

if __name__ == "__main__":
    main()