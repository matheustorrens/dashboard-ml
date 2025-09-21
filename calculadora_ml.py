"""
Calculadora de Vendas Mercado Livre
Módulo responsável por todos os cálculos relacionados às vendas no ML
"""

class CalculadoraML:
    def __init__(self):
        # Taxas de comissão por modalidade
        self.comissoes = {
            "Clássico": 0.14,  # 14%
            "Premium": 0.165   # 16.5%
        }
        
        # Taxa fixa ML
        self.limite_taxa_fixa = 79.00
        self.valor_taxa_fixa = 6.75
        
        # Frete grátis ML
        self.limite_frete_gratis = 79.00
        self.valor_frete_gratis = 25.00
        
        # Imposto Simples Nacional
        self.aliquota_simples = 0.04  # 4%
    
    def calcular_custo_produto_total(self, custo_produto_unidade, unidades_compradas, frete_fornecedor):
        """
        Calcula o custo total do lote (unidades × custo unitário + frete total)
        """
        custo_total_produtos = unidades_compradas * custo_produto_unidade
        return custo_total_produtos + frete_fornecedor
    
    def calcular_tarifa_venda(self, preco_venda, modalidade_anuncio):
        """
        Calcula a tarifa de venda (comissão ML) baseada na modalidade
        """
        comissao = self.comissoes.get(modalidade_anuncio, 0.14)
        return preco_venda * comissao
    
    def calcular_taxa_fixa(self, preco_venda):
        """
        Calcula a taxa fixa ML baseada no preço de venda
        """
        if preco_venda < self.limite_taxa_fixa:
            return self.valor_taxa_fixa
        return 0.00
    
    def calcular_frete_gratis(self, preco_venda, modalidade_anuncio):
        """
        Calcula o custo do frete grátis ML
        """
        if modalidade_anuncio == "Premium" and preco_venda >= self.limite_frete_gratis:
            return self.valor_frete_gratis
        return 0.00
    
    def calcular_imposto_simples(self, preco_venda):
        """
        Calcula o imposto Simples Nacional
        """
        return preco_venda * self.aliquota_simples
    
    def calcular_repasse_liquido(self, preco_venda, tarifa_venda, taxa_fixa, frete_gratis):
        """
        Calcula o repasse líquido após deduções do ML
        """
        return preco_venda - tarifa_venda - taxa_fixa - frete_gratis
    
    def calcular_margem_contribuicao(self, repasse_liquido, custo_produto_total, imposto):
        """
        Calcula a margem de contribuição (lucro líquido)
        Fórmula: Repasse Líquido - Custo Total do Produto - Imposto
        """
        return repasse_liquido - custo_produto_total - imposto
    
    def calcular_margem_percentual(self, margem_contribuicao, preco_venda):
        """
        Calcula a margem de contribuição em percentual
        """
        if preco_venda > 0:
            return (margem_contribuicao / preco_venda) * 100
        return 0
    
    def calcular_completo_com_imposto_opcional(self, preco_venda_produto, custo_produto_unidade, 
                         unidades_compradas_fornecedor, frete_fornecedor, modalidade_anuncio, imposto_opcional=0.0):
        """
        Realiza todos os cálculos com imposto opcional (para quando tiver MEI)
        """
        # Cálculo do custo total do lote
        custo_produto_total = self.calcular_custo_produto_total(
            custo_produto_unidade, unidades_compradas_fornecedor, frete_fornecedor
        )
        
        # Cálculos das taxas ML
        tarifa_venda = self.calcular_tarifa_venda(preco_venda_produto, modalidade_anuncio)
        taxa_fixa = self.calcular_taxa_fixa(preco_venda_produto)
        frete_gratis = self.calcular_frete_gratis(preco_venda_produto, modalidade_anuncio)
        
        # Cálculo do repasse líquido
        repasse_liquido = self.calcular_repasse_liquido(
            preco_venda_produto, tarifa_venda, taxa_fixa, frete_gratis
        )
        
        # Cálculo da margem de contribuição (usando imposto opcional)
        margem_contribuicao = repasse_liquido - custo_produto_total - imposto_opcional
        
        # Cálculo da margem percentual
        margem_percentual = self.calcular_margem_percentual(margem_contribuicao, preco_venda_produto)
        
        return {
            'inputs': {
                'preco_venda_produto': preco_venda_produto,
                'custo_produto_unidade': custo_produto_unidade,
                'unidades_compradas_fornecedor': unidades_compradas_fornecedor,
                'frete_fornecedor': frete_fornecedor,
                'modalidade_anuncio': modalidade_anuncio,
                'imposto_opcional': imposto_opcional
            },
            'custos': {
                'custo_produto_total': custo_produto_total,
                'custo_produtos_sem_frete': unidades_compradas_fornecedor * custo_produto_unidade,
                'frete_fornecedor': frete_fornecedor,
                'tarifa_venda': tarifa_venda,
                'taxa_fixa': taxa_fixa,
                'frete_gratis': frete_gratis,
                'imposto_opcional': imposto_opcional
            },
            'resultados': {
                'repasse_liquido': repasse_liquido,
                'margem_contribuicao': margem_contribuicao,
                'margem_percentual': margem_percentual,
                'total_custos': custo_produto_total + tarifa_venda + taxa_fixa + frete_gratis + imposto_opcional
            }
        }
    
    def validar_inputs(self, preco_venda_produto, custo_produto_unidade, 
                      unidades_compradas_fornecedor, frete_fornecedor, modalidade_anuncio):
        """
        Valida os inputs fornecidos pelo usuário
        """
        erros = []
        
        if preco_venda_produto <= 0:
            erros.append("Preço de venda deve ser maior que zero")
        
        if custo_produto_unidade < 0:
            erros.append("Custo do produto não pode ser negativo")
        
        if unidades_compradas_fornecedor <= 0:
            erros.append("Quantidade de unidades deve ser maior que zero")
        
        if frete_fornecedor < 0:
            erros.append("Frete do fornecedor não pode ser negativo")
        
        if modalidade_anuncio not in ["Clássico", "Premium"]:
            erros.append("Modalidade deve ser 'Clássico' ou 'Premium'")
        
        return erros