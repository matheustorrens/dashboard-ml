"""
Script para migrar dados do estoque_dados.json para o banco Supabase
Execute este script uma vez para transferir os dados existentes
"""

import json
import os
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

def migrar_dados():
    """Migra dados do JSON para Supabase"""
    
    # Configuração Supabase
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_ANON_KEY')
    
    if not supabase_url or not supabase_key:
        print("❌ Erro: SUPABASE_URL e SUPABASE_ANON_KEY devem estar configurados no .env")
        return False
    
    # Conectar ao Supabase
    supabase: Client = create_client(supabase_url, supabase_key)
    
    # Ler dados do JSON
    try:
        with open('estoque_dados.json', 'r', encoding='utf-8') as f:
            dados_json = json.load(f)
        
        print(f"📁 Encontrados {len(dados_json)} registros no JSON")
        
    except FileNotFoundError:
        print("❌ Arquivo estoque_dados.json não encontrado")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao ler JSON: {str(e)}")
        return False
    
    # Migrar cada registro
    user_id = "migrated_user"  # ID temporário para dados migrados
    sucessos = 0
    erros = 0
    
    for item in dados_json:
        try:
            # Mapear campos do JSON para estrutura Supabase
            compra_data = {
                'user_id': user_id,
                'produto': item.get('nome_produto', ''),
                'data_compra': item.get('data_compra', ''),
                'data_chegada': item.get('data_chegada'),
                'custo_produto_unidade': float(item.get('valor_unitario', 0)),
                'unidades_compradas': int(item.get('unidades_compradas', 1)),
                'frete_fornecedor': float(item.get('frete_total', 0)),
                'custo_total': float(item.get('valor_total', 0)),
                'observacoes': item.get('observacoes', ''),
                'created_at': item.get('data_cadastro', datetime.now().isoformat())
            }
            
            # Inserir no Supabase
            result = supabase.table('compras').insert(compra_data).execute()
            
            if result.data:
                print(f"✅ Migrado: {compra_data['produto']}")
                sucessos += 1
            else:
                print(f"❌ Erro ao migrar: {compra_data['produto']}")
                erros += 1
                
        except Exception as e:
            print(f"❌ Erro ao processar item {item.get('nome_produto', 'Desconhecido')}: {str(e)}")
            erros += 1
    
    print(f"\n📊 Migração concluída:")
    print(f"   ✅ Sucessos: {sucessos}")
    print(f"   ❌ Erros: {erros}")
    print(f"   📊 Total: {len(dados_json)}")
    
    return sucessos > 0

def verificar_dados_migrados():
    """Verifica se os dados foram migrados corretamente"""
    
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_ANON_KEY')
    
    if not supabase_url or not supabase_key:
        print("❌ Configuração Supabase não encontrada")
        return
    
    supabase: Client = create_client(supabase_url, supabase_key)
    
    try:
        result = supabase.table('compras').select('*').execute()
        
        print(f"\n🔍 Verificação no banco:")
        print(f"   📊 Total de registros: {len(result.data)}")
        
        if result.data:
            print("   📝 Primeiros registros:")
            for item in result.data[:3]:
                print(f"      • {item['produto']} - R$ {item['custo_total']}")
        
    except Exception as e:
        print(f"❌ Erro ao verificar dados: {str(e)}")

if __name__ == "__main__":
    print("🚀 Iniciando migração de dados...")
    print("=" * 50)
    
    if migrar_dados():
        print("\n🔍 Verificando dados migrados...")
        verificar_dados_migrados()
        print("\n✅ Migração concluída com sucesso!")
    else:
        print("\n❌ Falha na migração de dados")