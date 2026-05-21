from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import pyodbc

app = Flask(__name__)
CORS(app)

# ==================== ПОДКЛЮЧЕНИЕ К БАЗЕ ====================
def get_db_connection():
    """Создать новое подключение к SQL Server"""
    try:
        conn_str = (
            'DRIVER={SQL Server};'
            'SERVER=DESKTOP-O13O05G\\SQLEXPRESS;'
            'DATABASE=ChipTuningDB;'
            'Trusted_Connection=yes;'
        )
        conn = pyodbc.connect(conn_str)
        return conn
    except Exception as e:
        print(f"⚠️ Ошибка подключения к SQL Server: {e}")
        return None

# ==================== СОХРАНЕНИЕ ЗАКАЗА В БАЗУ ====================
def save_order_to_db(order_data):
    """Сохранить заказ в базу данных"""
    conn = get_db_connection()
    if not conn:
        print("❌ Нет подключения к БД")
        return None
    
    try:
        cursor = conn.cursor()
        
        # 1. Создаем или находим клиента
        client_name = order_data.get('full_name', 'Неизвестный клиент')
        phone = order_data.get('phone', '')
        email = order_data.get('email', '')
        
        # Проверяем, есть ли такой клиент
        cursor.execute("SELECT id FROM Clients WHERE phone = ?", phone)
        existing_client = cursor.fetchone()
        
        if existing_client:
            client_id = existing_client[0]
            print(f"✅ Найден клиент ID: {client_id}")
        else:
            # Создаем нового клиента
            cursor.execute("""
                INSERT INTO Clients (full_name, phone, email, created_at) 
                VALUES (?, ?, ?, GETDATE())
            """, client_name, phone, email)
            conn.commit()
            
            cursor.execute("SELECT SCOPE_IDENTITY()")
            client_id = cursor.fetchone()[0]
            print(f"✅ Создан новый клиент ID: {client_id}")
        
        # 2. Создаем или находим автомобиль
        brand = order_data.get('brand', '')
        model = order_data.get('model', '')
        year = order_data.get('year', 0)
        engine_volume = order_data.get('engine_volume', '')
        vin = order_data.get('vin', '')
        
        # Проверяем, есть ли такой автомобиль у клиента
        cursor.execute("""
            SELECT id FROM Cars 
            WHERE client_id = ? AND brand = ? AND model = ? AND year = ?
        """, client_id, brand, model, year)
        
        existing_car = cursor.fetchone()
        
        if existing_car:
            car_id = existing_car[0]
            print(f"✅ Найден автомобиль ID: {car_id}")
        else:
            # Создаем новый автомобиль
            cursor.execute("""
                INSERT INTO Cars (brand, model, year, engine_volume, vin, client_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, brand, model, year, engine_volume, vin, client_id)
            conn.commit()
            
            cursor.execute("SELECT SCOPE_IDENTITY()")
            car_id = cursor.fetchone()[0]
            print(f"✅ Создан новый автомобиль ID: {car_id}")
        
        # 3. Создаем заказ
        service_id = order_data.get('service_id', 1)
        notes = order_data.get('notes', '')
        status = 'new'  # или 'pending', 'in_progress', 'completed'
        
        # Получаем цену услуги для расчета total_price
        cursor.execute("SELECT price FROM Services WHERE id = ?", service_id)
        service_price_result = cursor.fetchone()
        service_price = service_price_result[0] if service_price_result else 0
        
        # Вставляем заказ
        cursor.execute("""
            INSERT INTO Orders (client_id, car_id, service_id, order_date, status, notes, total_price)
            VALUES (?, ?, ?, GETDATE(), ?, ?, ?)
        """, client_id, car_id, service_id, status, notes, service_price)
        
        conn.commit()
        
        # Получаем ID созданного заказа
        cursor.execute("SELECT SCOPE_IDENTITY()")
        order_id = cursor.fetchone()[0]
        
        print(f"✅ Заказ #{order_id} успешно сохранен в БД!")
        
        return {
            "order_id": order_id,
            "client_id": client_id,
            "car_id": car_id,
            "status": status
        }
        
    except Exception as e:
        print(f"❌ Ошибка при сохранении заказа: {e}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        if conn:
            conn.close()

# ==================== API ЭНДПОИНТЫ ====================

# 1. СОЗДАНИЕ ЗАКАЗА
@app.route('/api/order', methods=['POST'])
def create_order():
    """Создать новый заказ"""
    try:
        data = request.get_json()
        print(f"📥 Получены данные заказа: {data}")
        
        # Проверяем обязательные поля
        required_fields = ['full_name', 'phone', 'brand', 'model', 'service_id']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    "success": False,
                    "error": f"Поле '{field}' обязательно для заполнения"
                }), 400
        
        # Сохраняем в базу данных
        db_result = save_order_to_db(data)
        
        if db_result:
            return jsonify({
                "success": True,
                "message": f"Заявка #{db_result['order_id']} успешно создана!",
                "order_id": db_result['order_id'],
                "client_id": db_result['client_id'],
                "car_id": db_result['car_id'],
                "status": db_result['status']
            })
        else:
            return jsonify({
                "success": False,
                "error": "Не удалось сохранить заказ в базу данных"
            }), 500
            
    except Exception as e:
        print(f"❌ Ошибка создания заказа: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# 2. ПОЛУЧЕНИЕ ВСЕХ УСЛУГ
@app.route('/api/services', methods=['GET'])
def get_services():
    """Получить список всех услуг"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Нет подключения к БД"}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, price, description, duration_hours 
            FROM Services 
            ORDER BY id
        """)
        
        services = []
        for row in cursor.fetchall():
            services.append({
                "id": row[0],
                "name": row[1],
                "price": float(row[2]) if row[2] else 0,
                "description": row[3] or "",
                "duration_hours": row[4] or 0
            })
        
        return jsonify(services)
        
    except Exception as e:
        print(f"❌ Ошибка получения услуг: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

# 3. ПОЛУЧЕНИЕ ВСЕХ ЗАКАЗОВ
@app.route('/api/orders', methods=['GET'])
def get_orders():
    """Получить список всех заказов"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Нет подключения к БД"}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                o.id as order_id,
                o.order_date,
                c.full_name as client_name,
                c.phone,
                c.email,
                car.brand,
                car.model,
                car.year,
                s.name as service_name,
                o.status,
                o.total_price,
                o.notes
            FROM Orders o
            JOIN Clients c ON o.client_id = c.id
            JOIN Cars car ON o.car_id = car.id
            JOIN Services s ON o.service_id = s.id
            ORDER BY o.order_date DESC
        """)
        
        orders = []
        for row in cursor.fetchall():
            orders.append({
                "id": row[0],
                "order_date": row[1].isoformat() if row[1] else None,
                "client_name": row[2],
                "phone": row[3],
                "email": row[4],
                "brand": row[5],
                "model": row[6],
                "year": row[7],
                "service_name": row[8],
                "status": row[9],
                "total_price": float(row[10]) if row[10] else 0,
                "notes": row[11] or ""
            })
        
        return jsonify(orders)
        
    except Exception as e:
        print(f"❌ Ошибка получения заказов: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

# 4. ПОЛУЧЕНИЕ ОДНОГО ЗАКАЗА ПО ID
@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order_by_id(order_id):
    """Получить заказ по ID"""
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Нет подключения к БД"}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                o.id as order_id,
                o.order_date,
                c.full_name as client_name,
                c.phone,
                c.email,
                car.brand,
                car.model,
                car.year,
                car.engine_volume,
                car.vin,
                s.id as service_id,
                s.name as service_name,
                s.price as service_price,
                o.status,
                o.total_price,
                o.notes
            FROM Orders o
            JOIN Clients c ON o.client_id = c.id
            JOIN Cars car ON o.car_id = car.id
            JOIN Services s ON o.service_id = s.id
            WHERE o.id = ?
        """, order_id)
        
        row = cursor.fetchone()
        if not row:
            return jsonify({"error": "Заказ не найден"}), 404
        
        order = {
            "id": row[0],
            "order_date": row[1].isoformat() if row[1] else None,
            "client_name": row[2],
            "phone": row[3],
            "email": row[4],
            "brand": row[5],
            "model": row[6],
            "year": row[7],
            "engine_volume": row[8],
            "vin": row[9],
            "service_id": row[10],
            "service_name": row[11],
            "service_price": float(row[12]) if row[12] else 0,
            "status": row[13],
            "total_price": float(row[14]) if row[14] else 0,
            "notes": row[15] or ""
        }
        
        return jsonify(order)
        
    except Exception as e:
        print(f"❌ Ошибка получения заказа: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

# 5. ИЗМЕНЕНИЕ СТАТУСА ЗАКАЗА
@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    """Обновить статус заказа"""
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        if not new_status:
            return jsonify({"error": "Статус не указан"}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Нет подключения к БД"}), 500
        
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Orders 
            SET status = ? 
            WHERE id = ?
        """, new_status, order_id)
        
        if cursor.rowcount == 0:
            conn.close()
            return jsonify({"error": "Заказ не найден"}), 404
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": f"Статус заказа #{order_id} изменен на '{new_status}'"
        })
        
    except Exception as e:
        print(f"❌ Ошибка обновления статуса: {e}")
        return jsonify({"error": str(e)}), 500

# 6. ПРОВЕРКА ПОДКЛЮЧЕНИЯ К БАЗЕ
@app.route('/api/health', methods=['GET'])
def health_check():
    """Проверка состояния сервера и БД"""
    conn = get_db_connection()
    
    if conn:
        try:
            cursor = conn.cursor()
            
            # Проверяем количество записей в таблицах
            cursor.execute("SELECT COUNT(*) FROM Services")
            services_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM Orders")
            orders_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM Clients")
            clients_count = cursor.fetchone()[0]
            
            conn.close()
            
            return jsonify({
                "status": "healthy",
                "database": "connected",
                "statistics": {
                    "services": services_count,
                    "orders": orders_count,
                    "clients": clients_count
                },
                "timestamp": datetime.now().isoformat()
            })
        except Exception as e:
            return jsonify({
                "status": "database_error",
                "error": str(e)
            }), 500
    else:
        return jsonify({
            "status": "no_database",
            "message": "База данных недоступна"
        })

# 7. АВТОРИЗАЦИЯ АДМИНИСТРАТОРА
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Авторизация администратора"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({"success": False, "error": "Не указаны учетные данные"}), 400
        
        conn = get_db_connection()
        if not conn:
            return jsonify({"success": False, "error": "Нет подключения к БД"}), 500
        
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, username, full_name 
            FROM Admins 
            WHERE username = ? AND password = ?
        """, username, password)
        
        admin = cursor.fetchone()
        conn.close()
        
        if admin:
            return jsonify({
                "success": True,
                "admin": {
                    "id": admin[0],
                    "username": admin[1],
                    "full_name": admin[2]
                }
            })
        else:
            return jsonify({
                "success": False,
                "error": "Неверное имя пользователя или пароль"
            }), 401
            
    except Exception as e:
        print(f"❌ Ошибка авторизации: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

# 8. ТЕСТОВЫЙ ЭНДПОИНТ ДЛЯ ПРОВЕРКИ
@app.route('/api/test-order', methods=['POST'])
def test_order():
    """Тестовый эндпоинт для проверки создания заказа"""
    test_data = {
        "full_name": "Тестовый Клиент",
        "phone": "+79991112233",
        "email": "test@example.com",
        "brand": "Toyota",
        "model": "Camry",
        "year": 2020,
        "engine_volume": "2.5L",
        "vin": "TESTVIN123456789",
        "service_id": 1,
        "notes": "Тестовый заказ из API"
    }
    
    # Имитируем запрос
    from flask import request as req
    req.json = test_data
    
    return create_order()

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 СЕРВЕР ЧИП-ТЮНИНГА ЗАПУЩЕН")
    print("=" * 60)
    print("📡 API эндпоинты:")
    print("   POST   /api/order            - Создать заказ")
    print("   GET    /api/services         - Получить все услуги")
    print("   GET    /api/orders           - Получить все заказы")
    print("   GET    /api/orders/<id>      - Получить заказ по ID")
    print("   PUT    /api/orders/<id>/status - Изменить статус")
    print("   GET    /api/health           - Проверка состояния")
    print("   POST   /api/admin/login      - Вход администратора")
    print("   POST   /api/test-order       - Тестовый заказ")
    print("=" * 60)
    print("📊 Данные сохраняются в SQL Server:")
    print("   • Создается/находится клиент (Clients)")
    print("   • Создается/находится автомобиль (Cars)")
    print("   • Создается заказ с связями (Orders)")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)