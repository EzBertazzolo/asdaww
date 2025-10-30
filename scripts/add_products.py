import sqlite3
import os

def add_products():
    """Script para adicionar os produtos solicitados ao banco de dados"""
    
    # Conectar ao banco de dados
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ybyra.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Verificar se os produtos já existem
    cursor.execute("SELECT name FROM products WHERE name IN (?, ?)", 
                   ('Colar Açaí Elegante', 'Conjunto Jupati'))
    existing = cursor.fetchall()
    
    if existing:
        print(f"Produtos já existem no banco: {[p[0] for p in existing]}")
        print("Atualizando imagens dos produtos existentes...")
        
        # Atualizar imagem do Colar Açaí Elegante
        cursor.execute("""
            UPDATE products 
            SET image_url = '/static/images/produtos/colar-acai-elegante.jpeg',
                description = 'Colar artesanal feito com sementes de açaí selecionadas, design sofisticado e acabamento premium'
            WHERE name = 'Colar Açaí Elegante'
        """)
        
        # Atualizar imagem do Conjunto Jupati
        cursor.execute("""
            UPDATE products 
            SET image_url = '/static/images/produtos/conjunto-jupati.jpeg',
                description = 'Conjunto completo com colar e brincos de sementes jupati'
            WHERE name = 'Conjunto Jupati'
        """)
        
        print("✅ Imagens dos produtos atualizadas com sucesso!")
    else:
        print("Produtos não encontrados. Criando novos produtos...")
        
        # Produtos a serem adicionados
        products = [
            {
                'name': 'Colar Açaí Elegante',
                'description': 'Colar artesanal feito com sementes de açaí selecionadas, design sofisticado e acabamento premium',
                'price': 89.90,
                'image_url': '/static/images/produtos/colar-acai-elegante.jpeg',
                'whatsapp_link': 'https://wa.me/5591985880260?text=Olá! Tenho interesse no Colar Açaí Elegante'
            },
            {
                'name': 'Conjunto Jupati',
                'description': 'Conjunto completo com colar e brincos de sementes jupati',
                'price': 120.00,
                'image_url': '/static/images/produtos/conjunto-jupati.jpeg',
                'whatsapp_link': 'https://wa.me/5591985880260?text=Olá! Tenho interesse no Conjunto Jupati'
            }
        ]
        
        for product in products:
            cursor.execute("""
                INSERT INTO products (name, description, price, image_url, whatsapp_link)
                VALUES (?, ?, ?, ?, ?)
            """, (product['name'], product['description'], product['price'], 
                  product['image_url'], product['whatsapp_link']))
        
        print(f"✅ {len(products)} produtos adicionados com sucesso!")
    
    # Commit e fechar conexão
    conn.commit()
    
    # Mostrar todos os produtos
    cursor.execute("SELECT id, name, price, image_url FROM products")
    all_products = cursor.fetchall()
    
    print("\n📦 Produtos no banco de dados:")
    for prod in all_products:
        print(f"  ID: {prod[0]} | {prod[1]} | R$ {prod[2]:.2f} | {prod[3]}")
    
    conn.close()
    print("\n✅ Script executado com sucesso!")

if __name__ == '__main__':
    add_products()
