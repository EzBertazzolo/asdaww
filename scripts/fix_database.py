"""
Script para corrigir o banco de dados:
1. Atualiza o banner para a nova imagem de folhas verdes
2. Atualiza os produtos com as imagens reais
3. Remove referências a placeholders

Execute este script uma vez para corrigir o banco de dados:
python scripts/fix_database.py
"""

import sqlite3
import os

def fix_database():
    print("🔧 Iniciando correção do banco de dados...")
    
    # Conectar ao banco
    conn = sqlite3.connect('ybyra.db')
    cursor = conn.cursor()
    
    # 1. CORRIGIR BANNER
    print("\n📸 Corrigindo banner...")
    cursor.execute("""
        UPDATE site_config 
        SET value = '/static/images/banner-folhas.jpeg' 
        WHERE key = 'banner_image'
    """)
    print("✅ Banner atualizado para: /static/images/banner-folhas.jpeg")
    
    # 2. CORRIGIR IMAGENS DOS PRODUTOS
    print("\n🖼️  Corrigindo imagens dos produtos...")
    
    # Mapeamento de produtos para suas imagens reais
    product_images = {
        'Colar Açaí Elegante': '/static/images/produtos/colar-acai-elegante.jpeg',
        'Conjunto Jupati': '/static/images/produtos/conjunto-jupati.jpeg',
        'Colar Sementes Verdes': '/static/images/produtos/colar-sementes-verdes.jpeg',
        'Colar Folha Pendente': '/static/images/produtos/colar-folha-pendente.jpeg',
        'Colares Pendentes Naturais': '/static/images/produtos/colares-pendentes-naturais.jpeg',
        'Brincos Jarina Delicados': '/static/images/produtos/conjunto-jupati.jpeg',  # Usar imagem do conjunto
        'Pulseira Buriti Natural': '/static/images/produtos/colar-sementes-verdes.jpeg',  # Usar imagem similar
        'Anel Patauá Dourado': '/static/images/produtos/colares-pendentes-naturais.jpeg',  # Usar imagem similar
        'Tornozeleira Tucumã': '/static/images/produtos/colar-folha-pendente.jpeg'  # Usar imagem similar
    }
    
    for product_name, image_path in product_images.items():
        cursor.execute("""
            UPDATE products 
            SET image_url = ? 
            WHERE name = ?
        """, (image_path, product_name))
        
        # Verificar se foi atualizado
        cursor.execute("SELECT changes()")
        changes = cursor.fetchone()[0]
        if changes > 0:
            print(f"  ✓ {product_name} → {image_path}")
    
    # 3. VERIFICAR RESULTADOS
    print("\n📊 Verificando resultados...")
    
    # Verificar banner
    cursor.execute("SELECT value FROM site_config WHERE key = 'banner_image'")
    banner = cursor.fetchone()
    print(f"  Banner atual: {banner[0] if banner else 'NÃO ENCONTRADO'}")
    
    # Verificar produtos
    cursor.execute("SELECT name, image_url FROM products")
    products = cursor.fetchall()
    print(f"\n  Produtos no banco ({len(products)}):")
    for name, image in products:
        status = "✅" if not "placeholder" in image else "⚠️"
        print(f"    {status} {name}")
        print(f"       → {image}")
    
    # Salvar mudanças
    conn.commit()
    conn.close()
    
    print("\n✅ Banco de dados corrigido com sucesso!")
    print("\n📝 PRÓXIMOS PASSOS:")
    print("   1. Reinicie o servidor Flask (Ctrl+C e depois 'python app.py')")
    print("   2. Limpe o cache do navegador (Ctrl+Shift+R ou Cmd+Shift+R)")
    print("   3. Acesse o site e verifique se as imagens aparecem corretamente")
    print("\n💡 MOTIVO DOS PROBLEMAS:")
    print("   • Banner: JavaScript estava sobrescrevendo o CSS com valor antigo do banco")
    print("   • Produtos: Banco tinha URLs de placeholder em vez das imagens reais")
    print("   • Solução: Atualizamos o banco E removemos a sobrescrita do JavaScript")

if __name__ == '__main__':
    fix_database()
