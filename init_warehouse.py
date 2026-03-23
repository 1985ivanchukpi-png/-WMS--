import psycopg2
import random
import time

# Данные для подключения
db_config = {
    "dbname": "wms_warehouse",
    "user": "pavel_admin",
    "password": "wms_password_2026",
    "host": "localhost",
    "port": "5432"
}

def create_tables(cur):
    print("Создание таблиц...")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL
        );
        
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            category_id INTEGER REFERENCES categories(id),
            name VARCHAR(255) NOT NULL,
            sku VARCHAR(50) UNIQUE NOT NULL,
            barcode VARCHAR(13) UNIQUE NOT NULL,
            stock_quantity INTEGER DEFAULT 0,
            min_limit INTEGER DEFAULT 5
        );
    """)

def seed_data(cur):
    print("Генерация данных IT-склада...")
    categories = ['Серверы', 'Сетевое оборудование', 'Хранение данных', 'Периферия']
    for cat in categories:
        cur.execute("INSERT INTO categories (name) VALUES (%s) ON CONFLICT DO NOTHING", (cat,))
    
    cur.execute("SELECT id, name FROM categories")
    cat_map = {name: id for id, name in cur.fetchall()}

    items = [
        ('Серверы', ['Dell PowerEdge R740', 'HP ProLiant DL380', 'Lenovo ThinkSystem SR650']),
        ('Сетевое оборудование', ['Cisco Catalyst 9200', 'MikroTik Cloud Core Router', 'Ubiquiti Dream Machine']),
        ('Хранение данных', ['SSD Samsung 980 Pro 1TB', 'HDD Seagate Exos 16TB', 'NetApp FAS2720']),
        ('Периферия', ['Logitech MX Master 3', 'Monitor Dell UltraSharp 27', 'UPS APC Smart-UPS 1500'])
    ]

    for cat_name, product_list in items:
        cat_id = cat_map[cat_name]
        for p_name in product_list:
            sku = f"IT-{random.randint(1000, 9999)}"
            # Генерация EAN-13 (упрощенно 13 цифр)
            barcode = "".join([str(random.randint(0, 9)) for _ in range(13)])
            try:
                cur.execute(
                    "INSERT INTO products (category_id, name, sku, barcode, stock_quantity) VALUES (%s, %s, %s, %s, %s)",
                    (cat_id, p_name, sku, barcode, random.randint(10, 50))
                )
            except:
                continue # Пропускаем если дубль SKU/Barcode

def main():
    print("Ожидание запуска базы данных...")
    time.sleep(5) # Ждем пока контейнер поднимется
    conn = psycopg2.connect(**db_config)
    cur = conn.cursor()
    create_tables(cur)
    seed_data(cur)
    conn.commit()
    cur.close()
    conn.close()
    print("База данных успешно инициализирована и наполнена!")

if __name__ == "__main__":
    main()
