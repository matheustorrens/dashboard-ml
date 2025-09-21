# -*- coding: utf-8 -*-
"""
Módulo de Controle de Estoque
Gerencia o cadastro e consulta de compras de produtos
"""

import pandas as pd
import os
from datetime import datetime
import json

class ControleEstoque:
    def __init__(self, arquivo_dados="estoque_dados.json"):
        self.arquivo_dados = arquivo_dados
        self.dados = self.carregar_dados()
    
    def carregar_dados(self):
        """Carrega os dados do arquivo JSON"""
        if os.path.exists(self.arquivo_dados):
            try:
                with open(self.arquivo_dados, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def salvar_dados(self):
        """Salva os dados no arquivo JSON"""
        with open(self.arquivo_dados, 'w', encoding='utf-8') as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=2)
    
    def adicionar_compra(self, nome_produto, data_compra, data_chegada, valor_unitario, 
                        unidades_compradas, frete_total, valor_total, observacoes=""):
        """Adiciona uma nova compra ao estoque"""
        nova_compra = {
            "id": len(self.dados) + 1,
            "nome_produto": nome_produto,
            "data_compra": data_compra,
            "data_chegada": data_chegada,
            "valor_unitario": valor_unitario,
            "unidades_compradas": unidades_compradas,
            "frete_total": frete_total,
            "valor_total": valor_total,
            "observacoes": observacoes,
            "data_cadastro": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.dados.append(nova_compra)
        self.salvar_dados()
        return nova_compra["id"]
    
    def obter_compras(self, filtro_periodo=None, filtro_produto=None):
        """Obtém lista de compras com filtros opcionais"""
        compras_filtradas = self.dados.copy()
        
        # Filtro por período
        if filtro_periodo:
            data_inicio, data_fim = filtro_periodo
            compras_filtradas = [
                compra for compra in compras_filtradas
                if data_inicio <= compra["data_compra"] <= data_fim
            ]
        
        # Filtro por produto
        if filtro_produto:
            compras_filtradas = [
                compra for compra in compras_filtradas
                if filtro_produto.lower() in compra["nome_produto"].lower()
            ]
        
        return compras_filtradas
    
    def obter_compra_por_id(self, compra_id):
        """Obtém uma compra específica pelo ID"""
        for compra in self.dados:
            if compra["id"] == compra_id:
                return compra
        return None
    
    def obter_produtos_unicos(self):
        """Retorna lista de nomes de produtos únicos"""
        produtos = set()
        for compra in self.dados:
            produtos.add(compra["nome_produto"])
        return sorted(list(produtos))
    
    def obter_dataframe(self, filtros=None):
        """Converte os dados para DataFrame do pandas"""
        compras = self.obter_compras()
        if filtros:
            if "periodo" in filtros:
                compras = self.obter_compras(filtro_periodo=filtros["periodo"])
            if "produto" in filtros:
                compras = self.obter_compras(filtro_produto=filtros["produto"])
        
        if not compras:
            return pd.DataFrame()
        
        df = pd.DataFrame(compras)
        
        # Formatação das colunas
        df["Produto"] = df["nome_produto"]
        df["Data Compra"] = df["data_compra"]
        df["Data Chegada"] = df["data_chegada"]
        df["Valor/Unidade"] = df["valor_unitario"].apply(lambda x: f"R$ {x:.2f}")
        df["Unidades"] = df["unidades_compradas"]
        df["Frete Total"] = df["frete_total"].apply(lambda x: f"R$ {x:.2f}")
        df["Valor Total"] = df["valor_total"].apply(lambda x: f"R$ {x:.2f}")
        df["Observações"] = df["observacoes"]
        
        # Selecionar apenas as colunas para exibição
        colunas_exibicao = ["id", "Produto", "Data Compra", "Data Chegada", 
                           "Valor/Unidade", "Unidades", "Frete Total", "Valor Total", "Observações"]
        
        return df[colunas_exibicao]
    
    def deletar_compra(self, compra_id):
        """Remove uma compra pelo ID"""
        self.dados = [compra for compra in self.dados if compra["id"] != compra_id]
        self.salvar_dados()
    
    def atualizar_compra(self, compra_id, dados_atualizados):
        """Atualiza uma compra existente"""
        for i, compra in enumerate(self.dados):
            if compra["id"] == compra_id:
                self.dados[i].update(dados_atualizados)
                self.salvar_dados()
                return True
        return False