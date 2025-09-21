"""
Controle de Estoque usando Supabase PostgreSQL
Substitui o sistema baseado em JSON local por um backend em nuvem
"""

import os
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional, Any
from supabase import create_client, Client
import streamlit as st
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

class ControleEstoqueSupabase:
    def __init__(self):
        """Inicializa conexão com Supabase"""
        # Configurações do Supabase
        self.url = os.getenv('SUPABASE_URL')
        self.key = os.getenv('SUPABASE_ANON_KEY')
        
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL e SUPABASE_ANON_KEY devem estar configurados no arquivo .env")
        
        self.supabase: Client = create_client(self.url, self.key)
        self.user_id = self._get_user_id()
    
    def _get_user_id(self) -> str:
        """Obtém ID do usuário autenticado ou usa ID de sessão temporário"""
        # Por enquanto, usa session_state para simular usuário
        # Futuramente será substituído por auth real
        if 'user_id' not in st.session_state:
            st.session_state.user_id = f"temp_user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        return st.session_state.user_id
    
    def adicionar_compra(self, dados_compra: Dict[str, Any]) -> bool:
        """Adiciona uma nova compra ao banco de dados"""
        try:
            # Adiciona user_id aos dados
            dados_compra['user_id'] = self.user_id
            dados_compra['created_at'] = datetime.now().isoformat()
            
            result = self.supabase.table('compras').insert(dados_compra).execute()
            return len(result.data) > 0
        except Exception as e:
            st.error(f"Erro ao adicionar compra: {str(e)}")
            return False
    
    def listar_compras(self, filtros: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Lista compras do usuário com filtros opcionais"""
        try:
            query = self.supabase.table('compras').select('*').eq('user_id', self.user_id)
            
            if filtros:
                if 'produto' in filtros and filtros['produto']:
                    query = query.ilike('produto', f"%{filtros['produto']}%")
                
                if 'data_inicio' in filtros and filtros['data_inicio']:
                    query = query.gte('data_compra', filtros['data_inicio'])
                
                if 'data_fim' in filtros and filtros['data_fim']:
                    query = query.lte('data_compra', filtros['data_fim'])
            
            result = query.order('created_at', desc=True).execute()
            return result.data
        except Exception as e:
            st.error(f"Erro ao listar compras: {str(e)}")
            return []
    
    def obter_compra(self, compra_id: str) -> Optional[Dict[str, Any]]:
        """Obtém uma compra específica por ID"""
        try:
            result = self.supabase.table('compras').select('*').eq('id', compra_id).eq('user_id', self.user_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            st.error(f"Erro ao obter compra: {str(e)}")
            return None
    
    def atualizar_compra(self, compra_id: str, novos_dados: Dict[str, Any]) -> bool:
        """Atualiza uma compra existente"""
        try:
            novos_dados['updated_at'] = datetime.now().isoformat()
            result = self.supabase.table('compras').update(novos_dados).eq('id', compra_id).eq('user_id', self.user_id).execute()
            return len(result.data) > 0
        except Exception as e:
            st.error(f"Erro ao atualizar compra: {str(e)}")
            return False
    
    def deletar_compra(self, compra_id: str) -> bool:
        """Remove uma compra do banco de dados"""
        try:
            result = self.supabase.table('compras').delete().eq('id', compra_id).eq('user_id', self.user_id).execute()
            return len(result.data) > 0
        except Exception as e:
            st.error(f"Erro ao deletar compra: {str(e)}")
            return False
    
    def carregar_dataframe(self, filtros: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """Carrega dados como DataFrame para compatibilidade com código existente"""
        compras = self.listar_compras(filtros)
        if not compras:
            # Retorna DataFrame vazio com colunas esperadas
            return pd.DataFrame(columns=[
                'id', 'produto', 'custo_produto', 'preco_venda_produto', 
                'tipo_frete', 'custo_frete', 'quantidade', 'data_compra',
                'observacoes', 'created_at', 'updated_at'
            ])
        
        df = pd.DataFrame(compras)
        
        # Converte datas para datetime se necessário
        if 'data_compra' in df.columns:
            df['data_compra'] = pd.to_datetime(df['data_compra'])
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at'])
        if 'updated_at' in df.columns:
            df['updated_at'] = pd.to_datetime(df['updated_at'])
        
        return df
    
    def obter_produtos_unicos(self) -> List[str]:
        """Obtém lista de produtos únicos do usuário"""
        try:
            result = self.supabase.table('compras').select('produto').eq('user_id', self.user_id).execute()
            produtos = list(set([item['produto'] for item in result.data if item['produto']]))
            return sorted(produtos)
        except Exception as e:
            st.error(f"Erro ao obter produtos únicos: {str(e)}")
            return []
    
    def obter_estatisticas(self) -> Dict[str, Any]:
        """Obtém estatísticas básicas do estoque"""
        try:
            compras = self.listar_compras()
            
            if not compras:
                return {
                    'total_compras': 0,
                    'valor_total_investido': 0,
                    'produtos_unicos': 0,
                    'compra_mais_recente': None
                }
            
            df = pd.DataFrame(compras)
            
            stats = {
                'total_compras': len(compras),
                'valor_total_investido': df['custo_produto'].sum() if 'custo_produto' in df.columns else 0,
                'produtos_unicos': df['produto'].nunique() if 'produto' in df.columns else 0,
                'compra_mais_recente': df['data_compra'].max() if 'data_compra' in df.columns else None
            }
            
            return stats
        except Exception as e:
            st.error(f"Erro ao obter estatísticas: {str(e)}")
            return {}
    
    def migrar_dados_json(self, arquivo_json: str) -> bool:
        """Migra dados do arquivo JSON local para Supabase"""
        try:
            import json
            
            if not os.path.exists(arquivo_json):
                st.warning(f"Arquivo {arquivo_json} não encontrado para migração")
                return True  # Não é erro se não existir
            
            with open(arquivo_json, 'r', encoding='utf-8') as f:
                dados_json = json.load(f)
            
            # Converte cada item para formato Supabase
            migradas = 0
            for item in dados_json:
                dados_compra = {
                    'produto': item.get('produto', ''),
                    'custo_produto': float(item.get('custo_produto', 0)),
                    'preco_venda_produto': float(item.get('preco_venda_produto', 0)),
                    'tipo_frete': item.get('tipo_frete', 'PAC'),
                    'custo_frete': float(item.get('custo_frete', 0)),
                    'quantidade': int(item.get('quantidade', 1)),
                    'data_compra': item.get('data_compra', datetime.now().strftime('%Y-%m-%d')),
                    'observacoes': item.get('observacoes', '')
                }
                
                if self.adicionar_compra(dados_compra):
                    migradas += 1
            
            st.success(f"Migração concluída: {migradas} compras transferidas para Supabase")
            return True
            
        except Exception as e:
            st.error(f"Erro na migração: {str(e)}")
            return False


def testar_conexao_supabase() -> bool:
    """Testa se a conexão com Supabase está funcionando"""
    try:
        controle = ControleEstoqueSupabase()
        # Tenta fazer uma consulta simples
        compras = controle.listar_compras()
        return True
    except Exception as e:
        st.error(f"Erro na conexão com Supabase: {str(e)}")
        return False


# Função de compatibilidade para código existente
def ControleEstoque():
    """Wrapper para manter compatibilidade com código existente"""
    return ControleEstoqueSupabase()