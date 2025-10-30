from flask import Flask, request, jsonify, send_from_directory, redirect, url_for, session
import sqlite3
import hashlib
import os
import uuid
from werkzeug.utils import secure_filename
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = 'ybyra_secret_key_2024'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Criar pastas necessárias
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

def init_db():
    conn = sqlite3.connect('ybyra.db')
    cursor = conn.cursor()
    
    # Tabela de usuários admin
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    
    # Tabela de produtos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image_url TEXT,
            whatsapp_link TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de configurações do site
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS site_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT UNIQUE NOT NULL,
            value TEXT
        )
    ''')
    
    # Inserir usuário admin padrão
    password_hash = hashlib.sha256('ybyra123'.encode()).hexdigest()
    cursor.execute('INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)', 
                   ('ybyra', password_hash))
    
    default_configs = [
        ('banner_image', '/static/images/banner-folhas.jpeg'),
        ('whatsapp_number', '5591985880260'),
        ('instagram_link', 'https://instagram.com/ybyrabiojoias'),
        ('logo_url', '/static/images/logo-ybyra.png'),
        ('about_text', 'Prazer, sou a Maria Dias, artesã e criadora da Ybyrá - joias que nascem da terra. Minha missão é transformar sementes em peças que carregam beleza, propósito e conexão com a terra. Cada biojoia é feita à mão, com amor e respeito pelos ciclos da natureza. Meu trabalho é semear consciência, valorizar o feito à mão e convidar você a usar não apenas um acessório, mas uma história viva da nossa biodiversidade.'),
        ('about_image', '/static/images/mulher-biojoias.jpeg'),
        ('sementes_text', 'Nossas peças nascem do encontro entre a natureza e o fazer artesanal. As sementes são tratadas e transformadas em biojoias. Não existem sementes iguais, porque a natureza não se repete. Utilizamos açaí (força e prosperidade), jarina (o marfim vegetal), buriti (árvore da vida, renovação e abundância) e outras sementes amazônicas como jupati, patauá, tucumã, inajá, coco e paxiúba.'),
        ('sementes_image', '/static/images/maos-sementes.jpeg'),
        ('impacto_text', 'Nossa produção é artesanal, de baixo impacto ambiental e enraizada na valorização da biodiversidade. Utilizamos sacolas de papel ecológico, saquinhos feitos com reaproveitamento de jeans e algodão cru, caixas feitas com miriti. Incentivamos o consumo consciente e durável, valorizando a cultura local e a produção feita à mão. Biojoias feitas à mão. Beleza que nasce da natureza e floresce em você.'),
        ('impacto_image', '/static/images/oficina-biojoias.jpeg')
    ]
    
    for key, value in default_configs:
        cursor.execute('INSERT OR IGNORE INTO site_config (key, value) VALUES (?, ?)', (key, value))
    
    cursor.execute('SELECT COUNT(*) FROM products')
    product_count = cursor.fetchone()[0]

    if product_count == 0:
        # Using the actual product images that were uploaded
        sample_products = [
            ('Colar Açaí Elegante', 'Colar artesanal multi-fios feito com sementes de açaí vermelhas selecionadas, design sofisticado com pendente natural e acabamento premium', 89.90, '/static/images/produtos/colar-acai-elegante.jpeg', 'https://wa.me/5591985880260?text=Olá! Tenho interesse no Colar Açaí Elegante'),
            ('Conjunto Jupati', 'Conjunto completo com pulseira e brincos de sementes jupati em tons vibrantes de vermelho e azul, perfeito para ocasiões especiais', 120.00, '/static/images/produtos/conjunto-jupati.jpeg', 'https://wa.me/5591985880260?text=Olá! Tenho interesse no Conjunto Jupati'),
            ('Colar Sementes Verdes', 'Elegante colar multi-fios com sementes naturais em tons de verde e oliva, design único e sofisticado', 95.00, '/static/images/produtos/colar-sementes-verdes.jpeg', 'https://wa.me/5591985880260?text=Olá! Tenho interesse no Colar Sementes Verdes'),
            ('Colar Folha Pendente', 'Colar artesanal com pendente de folha natural e semente vermelha, cordão ajustável em tons terrosos', 75.00, '/static/images/produtos/colar-folha-pendente.jpeg', 'https://wa.me/5591985880260?text=Olá! Tenho interesse no Colar Folha Pendente'),
            ('Colares Pendentes Naturais', 'Par de colares com pendentes de sementes naturais gravadas, cordões em tons neutros, design minimalista', 85.00, '/static/images/produtos/colares-pendentes-naturais.jpeg', 'https://wa.me/5591985880260?text=Olá! Tenho interesse nos Colares Pendentes Naturais')
        ]
    
        for name, desc, price, img, link in sample_products:
            cursor.execute('INSERT INTO products (name, description, price, image_url, whatsapp_link) VALUES (?, ?, ?, ?, ?)', 
                           (name, desc, price, img, link))
    
        print("✅ Produtos com imagens reais inseridos no banco de dados")
    else:
        print(f"ℹ️  Banco já possui {product_count} produtos")
        cursor.execute("SELECT id, name, image_url FROM products WHERE image_url LIKE '%placeholder%'")
        products_to_update = cursor.fetchall()
        
        if products_to_update:
            print(f"🔄 Atualizando {len(products_to_update)} produtos com imagens reais...")
            
            # Map product names to real images
            image_mapping = {
                'Colar Açaí Elegante': '/static/images/produtos/colar-acai-elegante.jpeg',
                'Conjunto Jupati': '/static/images/produtos/conjunto-jupati.jpeg',
                'Colar Sementes Verdes': '/static/images/produtos/colar-sementes-verdes.jpeg',
                'Colar Folha Pendente': '/static/images/produtos/colar-folha-pendente.jpeg',
                'Colares Pendentes Naturais': '/static/images/produtos/colares-pendentes-naturais.jpeg'
            }
            
            for product_id, product_name, old_image in products_to_update:
                new_image = image_mapping.get(product_name)
                if new_image:
                    cursor.execute('UPDATE products SET image_url = ? WHERE id = ?', (new_image, product_id))
                    print(f"  ✓ {product_name} → {new_image}")
            
            print("✅ Produtos atualizados com sucesso!")
    
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('ybyra.db')
    conn.row_factory = sqlite3.Row
    return conn

# Rotas para servir arquivos estáticos (HTML)
@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/sobre')
def sobre():
    return send_from_directory('static', 'sobre.html')

@app.route('/proposito')
def proposito():
    return send_from_directory('static', 'proposito.html')

@app.route('/produtos')
def produtos():
    return send_from_directory('static', 'produtos.html')

@app.route('/sustentabilidade')
def sustentabilidade():
    return send_from_directory('static', 'sustentabilidade.html')

@app.route('/produto/<int:id>')
def produto_detalhe(id):
    return send_from_directory('static', 'produto-detalhe.html')

@app.route('/admin')
def admin():
    if 'user_id' not in session:
        return send_from_directory('static', 'login.html')
    return send_from_directory('static', 'admin.html')

@app.route('/login')
def login_page():
    return send_from_directory('static', 'login.html')

# ROTA CRÍTICA: Servir arquivos de upload permanentemente
@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    """Serve arquivos de upload de forma permanente"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# APIs
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ? AND password_hash = ?', 
                       (username, password_hash)).fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user['id']
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Credenciais inválidas'})

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.pop('user_id', None)
    return jsonify({'success': True})

@app.route('/api/products')
def api_products():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM products ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return jsonify([dict(product) for product in products])

@app.route('/api/products/<int:id>')
def api_product_detail(id):
    conn = get_db_connection()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if product:
        return jsonify(dict(product))
    else:
        return jsonify({'error': 'Produto não encontrado'}), 404

@app.route('/api/products', methods=['POST'])
def api_create_product():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO products (name, description, price, image_url, whatsapp_link)
        VALUES (?, ?, ?, ?, ?)
    ''', (data['name'], data['description'], data['price'], data['image_url'], data['whatsapp_link']))
    
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'id': product_id})

@app.route('/api/products/<int:id>', methods=['PUT'])
def api_update_product(id):
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    data = request.json
    conn = get_db_connection()
    
    conn.execute('''
        UPDATE products 
        SET name = ?, description = ?, price = ?, image_url = ?, whatsapp_link = ?
        WHERE id = ?
    ''', (data['name'], data['description'], data['price'], data['image_url'], data['whatsapp_link'], id))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/products/<int:id>', methods=['DELETE'])
def api_delete_product(id):
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    conn = get_db_connection()
    conn.execute('DELETE FROM products WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/config')
def api_config():
    conn = get_db_connection()
    configs = conn.execute('SELECT * FROM site_config').fetchall()
    conn.close()
    
    config_dict = {config['key']: config['value'] for config in configs}
    return jsonify(config_dict)

@app.route('/api/config', methods=['POST'])
def api_update_config():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    data = request.json
    conn = get_db_connection()
    
    for key, value in data.items():
        conn.execute('''
            INSERT OR REPLACE INTO site_config (key, value)
            VALUES (?, ?)
        ''', (key, value))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/upload', methods=['POST'])
def api_upload():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
    
    if file:
        # Gerar nome único para evitar conflitos
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{secure_filename(file.filename)}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Salvar arquivo
        file.save(file_path)
        
        # Verificar se o arquivo foi salvo corretamente
        if os.path.exists(file_path):
            print(f"✅ Arquivo salvo com sucesso: {file_path}")
            return jsonify({'success': True, 'url': f'/static/uploads/{filename}'})
        else:
            print(f"❌ Erro ao salvar arquivo: {file_path}")
            return jsonify({'error': 'Erro ao salvar arquivo'}), 500

@app.route('/api/change-password', methods=['POST'])
def api_change_password():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    data = request.json
    new_password = data.get('new_password')
    
    if not new_password:
        return jsonify({'error': 'Nova senha é obrigatória'}), 400
    
    password_hash = hashlib.sha256(new_password.encode()).hexdigest()
    
    conn = get_db_connection()
    conn.execute('UPDATE users SET password_hash = ? WHERE id = ?', 
                (password_hash, session['user_id']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    print("🌱 YBYRÁ Biojoias - Servidor iniciado!")
    print("📱 Acesse: http://localhost:5000")
    print("🔧 Admin: http://localhost:5000/admin")
    print("👤 Login: ybyra / ybyra123")
    print(f"📁 Pasta de uploads: {os.path.abspath(app.config['UPLOAD_FOLDER'])}")
    
    # Verificar se a pasta de uploads existe
    if os.path.exists(app.config['UPLOAD_FOLDER']):
        print(f"✅ Pasta de uploads configurada corretamente")
        files = os.listdir(app.config['UPLOAD_FOLDER'])
        print(f"📄 Arquivos na pasta: {len(files)} arquivo(s)")
    else:
        print(f"❌ Pasta de uploads não encontrada")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
