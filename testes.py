# -*- coding: utf-8 -*-
"""
Testes para validar os calculos da calculadora ML
"""

from calculadora_ml import CalculadoraML

def testar_cenario_basico():
    """Teste com o cenario base das especificacoes"""
    calc = CalculadoraML()
    
    # Dados do exemplo
    preco_venda = 99.90
    custo_produto = 3.23
    unidades_compradas = 50
    frete_fornecedor = 19.38
    modalidade = "Premium"
    
    resultados = calc.calcular_completo(preco_venda, custo_produto, unidades_compradas, frete_fornecedor, modalidade)
    
    print("=== TESTE CENARIO BASICO ===")
    print(f"Preco de venda: R$ {preco_venda:.2f}")
    print(f"Modalidade: {modalidade}")
    print(f"Custo produto unitario: R$ {custo_produto:.2f}")
    print(f"Unidades compradas: {unidades_compradas}")
    print(f"Frete fornecedor: R$ {frete_fornecedor:.2f}")
    print(f"Custo total do lote: R$ {resultados['custos']['custo_produto_total']:.2f}")
    print()
    
    print("--- Taxas ML ---")
    print(f"Tarifa de venda (16.5%): R$ {resultados['custos']['tarifa_venda']:.2f}")
    print(f"Taxa fixa: R$ {resultados['custos']['taxa_fixa']:.2f}")
    print(f"Frete gratis: R$ {resultados['custos']['frete_gratis']:.2f}")
    print(f"Imposto (4%): R$ {resultados['custos']['imposto_simples']:.2f}")
    print()
    
    print("--- Resultados ---")
    print(f"Repasse liquido: R$ {resultados['resultados']['repasse_liquido']:.2f}")
    print(f"Margem contribuicao: R$ {resultados['resultados']['margem_contribuicao']:.2f}")
    print(f"Margem percentual: {resultados['resultados']['margem_percentual']:.1f}%")
    print()

def testar_modalidade_classico():
    """Teste com modalidade classico"""
    calc = CalculadoraML()
    
    # Dados para teste
    preco_venda = 50.00
    custo_produto = 10.00
    unidades_compradas = 20
    frete_fornecedor = 15.00
    modalidade = "Clássico"
    
    resultados = calc.calcular_completo(preco_venda, custo_produto, unidades_compradas, frete_fornecedor, modalidade)
    
    print("=== TESTE MODALIDADE CLASSICO ===")
    print(f"Preco de venda: R$ {preco_venda:.2f}")
    print(f"Modalidade: {modalidade}")
    print(f"Tarifa de venda (14%): R$ {resultados['custos']['tarifa_venda']:.2f}")
    print(f"Taxa fixa (< R$ 79): R$ {resultados['custos']['taxa_fixa']:.2f}")
    print(f"Frete gratis: R$ {resultados['custos']['frete_gratis']:.2f}")
    print(f"Margem: R$ {resultados['resultados']['margem_contribuicao']:.2f}")
    print()

def testar_produto_caro():
    """Teste com produto acima de R$ 79"""
    calc = CalculadoraML()
    
    # Dados para teste
    preco_venda = 150.00
    custo_produto = 50.00
    unidades_compradas = 10
    frete_fornecedor = 20.00
    modalidade = "Premium"
    
    resultados = calc.calcular_completo(preco_venda, custo_produto, unidades_compradas, frete_fornecedor, modalidade)
    
    print("=== TESTE PRODUTO CARO (>= R$ 79) ===")
    print(f"Preco de venda: R$ {preco_venda:.2f}")
    print(f"Modalidade: {modalidade}")
    print(f"Taxa fixa: R$ {resultados['custos']['taxa_fixa']:.2f}")
    print(f"Frete gratis (Premium >= R$ 79): R$ {resultados['custos']['frete_gratis']:.2f}")
    print(f"Margem: R$ {resultados['resultados']['margem_contribuicao']:.2f}")
    print()

def testar_validacao():
    """Teste das validacoes de input"""
    calc = CalculadoraML()
    
    print("=== TESTE VALIDACOES ===")
    
    # Teste com valores invalidos
    erros = calc.validar_inputs(-10, 5, 10, 5, "Premium")
    print("Erros para preco negativo:", erros)
    
    erros = calc.validar_inputs(100, 5, 0, 5, "Premium")
    print("Erros para unidades zero:", erros)
    
    erros = calc.validar_inputs(100, 5, 10, 5, "Outro")
    print("Erros para modalidade invalida:", erros)
    
    # Teste com valores validos
    erros = calc.validar_inputs(100, 5, 10, 5, "Premium")
    print("Erros para dados validos:", erros)
    print()

def main():
    """Executa todos os testes"""
    print("🧪 EXECUTANDO TESTES DA CALCULADORA ML\n")
    
    testar_cenario_basico()
    testar_modalidade_classico()
    testar_produto_caro()
    testar_validacao()
    
    print("✅ Todos os testes executados!")

if __name__ == "__main__":
    main()