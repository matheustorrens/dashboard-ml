"""
Backend Supabase - Interface para comunicar com Edge Functions
Substitui a lógica local por chamadas para o backend em Supabase
"""

import os
import requests
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional, Any
import streamlit as st
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

class BackendSupabase:
    def __init__(self):
        """Inicializa conexão com Supabase Edge Functions"""
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.supabase_anon_key = os.getenv('SUPABASE_ANON_KEY')
        
        if not self.supabase_url or not self.supabase_anon_key:
            raise ValueError("SUPABASE_URL e SUPABASE_ANON_KEY devem estar configurados no arquivo .env")
        
        # URLs das Edge Functions
        self.compras_api_url = f"{self.supabase_url}/functions/v1/compras-api"
        self.calculadora_api_url = f"{self.supabase_url}/functions/v1/calculadora-ml"
        
        # Headers padrão
        self.headers = {
            'Authorization': f'Bearer {self.supabase_anon_key}',
            'Content-Type': 'application/json',
            'x-user-id': self._get_user_id()
        }
    
    def _get_user_id(self) -> str:
        """Obtém ID do usuário da sessão"""
        if 'user_id' not in st.session_state:
            st.session_state.user_id = f"temp_user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        return st.session_state.user_id
    
    def _make_request(self, method: str, url: str, data: Optional[Dict] = None) -> Optional[Dict]:
        """Executa requisição HTTP com tratamento de erro"""
        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=self.headers)
            elif method.upper() == 'POST':
                response = requests.post(url, headers=self.headers, json=data)
            elif method.upper() == 'PUT':
                response = requests.put(url, headers=self.headers, json=data)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=self.headers)
            else:
                raise ValueError(f"Método HTTP {method} não suportado")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            st.error(f"Erro na requisição: {str(e)}")
            return None
        except Exception as e:
            st.error(f"Erro inesperado: {str(e)}")
            return None

class ControleEstoqueSupabase:
    """Interface compatível com a classe original usando o backend Supabase"""
    
    def __init__(self):
        self.backend = BackendSupabase()
    
    def adicionar_compra(self, dados_compra: Dict[str, Any]) -> bool:
        """Adiciona uma nova compra ao banco de dados"""
        # Mapear campos para estrutura esperada pelo backend
        compra_data = {
            'produto': dados_compra.get('produto', ''),
            'data_compra': dados_compra.get('data_compra', datetime.now().strftime('%Y-%m-%d')),
            'data_chegada': dados_compra.get('data_chegada'),
            'custo_produto_unidade': float(dados_compra.get('custo_produto_unidade', 0)),
            'unidades_compradas': int(dados_compra.get('unidades_compradas', 1)),
            'frete_fornecedor': float(dados_compra.get('frete_fornecedor', 0)),
            'custo_total': float(dados_compra.get('custo_total', 0)),
            'observacoes': dados_compra.get('observacoes', '')
        }
        
        result = self.backend._make_request('POST', self.backend.compras_api_url, compra_data)
        return result is not None
    
    def listar_compras(self, filtros: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Lista compras do usuário com filtros opcionais"""
        # Por enquanto, ignora filtros na API - implementar depois se necessário
        result = self.backend._make_request('GET', self.backend.compras_api_url)
        return result if result else []
    
    def obter_compras(self) -> List[Dict[str, Any]]:
        """Método compatível com código existente"""
        return self.listar_compras()
    
    def obter_compra(self, compra_id: str) -> Optional[Dict[str, Any]]:
        """Obtém uma compra específica por ID"""
        url = f"{self.backend.compras_api_url}/{compra_id}"
        return self.backend._make_request('GET', url)
    
    def atualizar_compra(self, compra_id: str, novos_dados: Dict[str, Any]) -> bool:
        """Atualiza uma compra existente"""
        url = f"{self.backend.compras_api_url}/{compra_id}"
        result = self.backend._make_request('PUT', url, novos_dados)
        return result is not None
    
    def deletar_compra(self, compra_id: str) -> bool:
        """Remove uma compra do banco de dados"""
        url = f"{self.backend.compras_api_url}/{compra_id}"
        result = self.backend._make_request('DELETE', url)
        return result is not None
    
    def carregar_dataframe(self, filtros: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """Carrega dados como DataFrame pandas"""
        compras = self.listar_compras(filtros)
        if not compras:
            return pd.DataFrame()
        
        # Converter para DataFrame
        df = pd.DataFrame(compras)
        
        # Converter tipos de dados
        if not df.empty:
            if 'data_compra' in df.columns:
                df['data_compra'] = pd.to_datetime(df['data_compra'])
            if 'data_chegada' in df.columns:
                df['data_chegada'] = pd.to_datetime(df['data_chegada'])
            
            # Converter colunas numéricas
            numeric_columns = ['custo_produto_unidade', 'unidades_compradas', 'frete_fornecedor', 'custo_total']
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def calcular_estatisticas(self) -> Dict[str, Any]:
        """Calcula estatísticas do estoque"""
        df = self.carregar_dataframe()
        
        if df.empty:
            return {
                'total_compras': 0,
                'valor_total_investido': 0.0,
                'total_produtos': 0,
                'ticket_medio': 0.0
            }
        
        return {
            'total_compras': len(df),
            'valor_total_investido': float(df['custo_total'].sum()),
            'total_produtos': int(df['unidades_compradas'].sum()),
            'ticket_medio': float(df['custo_total'].mean())
        }

class CalculadoraMLSupabase:
    """Interface para calculadora usando Edge Function"""
    
    def __init__(self):
        self.backend = BackendSupabase()
    
    def calcular_completo_com_imposto_opcional(self, preco_venda_produto, custo_produto_unidade, 
                         unidades_compradas_fornecedor, frete_fornecedor, modalidade_anuncio, imposto_opcional=0.0):
        """
        Realiza todos os cálculos via Edge Function
        """
        data = {
            'preco_venda_produto': float(preco_venda_produto),
            'custo_produto_unidade': float(custo_produto_unidade),
            'unidades_compradas_fornecedor': int(unidades_compradas_fornecedor),
            'frete_fornecedor': float(frete_fornecedor),
            'modalidade_anuncio': modalidade_anuncio,
            'imposto_opcional': float(imposto_opcional)
        }
        
        result = self.backend._make_request('POST', self.backend.calculadora_api_url, data)
        
        if result:
            return result
        else:
            # Fallback para cálculo local em caso de erro
            st.warning("⚠️ Usando cálculo local como fallback")
            from calculadora_ml import CalculadoraML
            calc_local = CalculadoraML()
            return calc_local.calcular_completo_com_imposto_opcional(
                preco_venda_produto, custo_produto_unidade, unidades_compradas_fornecedor,
                frete_fornecedor, modalidade_anuncio, imposto_opcional
            )