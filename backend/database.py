import pyodbc
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Database:
    def __init__(self):
        self.server = os.getenv('SQL_SERVER', 'localhost\\SQLEXPRESS')
        self.database = os.getenv('SQL_DATABASE', 'ChipTuningDB')
        self.username = os.getenv('SQL_USERNAME', 'sa')
        self.password = os.getenv('SQL_PASSWORD', '')
        
        self.connection_string = f"""
            DRIVER={{ODBC Driver 17 for SQL Server}};
            SERVER={self.server};
            DATABASE={self.database};
            UID={self.username};
            PWD={self.password};
            Trusted_Connection=no;
            Encrypt=no
        """
    
    def get_connection(self):
        """Создает и возвращает подключение к БД"""
        try:
            conn = pyodbc.connect(self.connection_string)
            return conn
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            return None
    
    def execute_query(self, query, params=None):
        """Выполняет SQL запрос и возвращает результат"""
        conn = self.get_connection()
        if not conn:
            return None
        
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Если это SELECT запрос
            if query.strip().upper().startswith('SELECT'):
                columns = [column[0] for column in cursor.description]
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                return results
            else:
                # Для INSERT, UPDATE, DELETE
                conn.commit()
                if query.strip().upper().startswith('INSERT'):
                    # Возвращаем ID новой записи
                    cursor.execute("SELECT @@IDENTITY AS id")
                    return cursor.fetchone()[0]
                return cursor.rowcount
                
        except Exception as e:
            print(f"Ошибка выполнения запроса: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
    
    # Специфичные методы для нашего проекта
    
    def get_services(self):
        """Получить все услуги"""
        query = "SELECT id, name, price, description FROM Services ORDER BY price"
        return self.execute_query(query)
    
    def create_order(self, order_data):
        """Создать новый заказ (транзакция)"""
        conn = self.get_connection()
        if not conn:
            return None
        
        try:
            cursor = conn.cursor()
            
            # Начинаем транзакцию
            cursor.execute("BEGIN TRANSACTION")
            
            # 1. Добавляем клиента
            cursor.execute("""
                INSERT INTO Clients (full_name, phone) 
                VALUES (?, ?)
            """, order_data['full_name'], order_data['phone'])
            
            cursor.execute("SELECT @@IDENTITY")
            client_id = cursor.fetchone()[0]
            
            # 2. Добавляем автомобиль
            cursor.execute("""
                INSERT INTO Cars (brand, model, year, client_id) 
                VALUES (?, ?, ?, ?)
            """, order_data['brand'], order_data['model'], 
                 order_data.get('year'), client_id)
            
            cursor.execute("SELECT @@IDENTITY")
            car_id = cursor.fetchone()[0]
            
            # 3. Получаем цену услуги
            cursor.execute("SELECT price FROM Services WHERE id = ?", 
                          order_data['service_id'])
            price_row = cursor.fetchone()
            if not price_row:
                raise Exception("Услуга не найдена")
            price = price_row[0]
            
            # 4. Создаем заказ
            cursor.execute("""
                INSERT INTO Orders (client_id, car_id, service_id, total_price, notes) 
                VALUES (?, ?, ?, ?, ?)
            """, client_id, car_id, order_data['service_id'], 
                 price, order_data.get('notes', ''))
            
            cursor.execute("SELECT @@IDENTITY")
            order_id = cursor.fetchone()[0]
            
            # 5. Получаем имя услуги
            cursor.execute("SELECT name FROM Services WHERE id = ?", 
                          order_data['service_id'])
            service_name = cursor.fetchone()[0]
            
            # Коммитим транзакцию
            cursor.execute("COMMIT TRANSACTION")
            
            return {
                'order_id': order_id,
                'client_name': order_data['full_name'],
                'service_name': service_name,
                'price': float(price)
            }
            
        except Exception as e:
            cursor.execute("ROLLBACK TRANSACTION")
            print(f"Ошибка создания заказа: {e}")
            return None
        finally:
            conn.close()
    
    def get_orders(self):
        """Получить все заказы с деталями"""
        query = """
            SELECT 
                o.id, o.order_date, o.status, o.total_price, o.notes,
                c.full_name, c.phone, c.email,
                car.brand, car.model, car.year,
                s.name as service_name
            FROM Orders o
            JOIN Clients c ON o.client_id = c.id
            JOIN Cars car ON o.car_id = car.id
            JOIN Services s ON o.service_id = s.id
            ORDER BY o.order_date DESC
        """
        return self.execute_query(query)
    
    def get_statistics(self):
        """Получить статистику"""
        stats = {}
        
        # Общая статистика
        stats['total_orders'] = self.execute_query("SELECT COUNT(*) FROM Orders")[0]['']
        stats['new_orders'] = self.execute_query("SELECT COUNT(*) FROM Orders WHERE status = 'new'")[0]['']
        stats['total_clients'] = self.execute_query("SELECT COUNT(*) FROM Clients")[0]['']
        stats['total_cars'] = self.execute_query("SELECT COUNT(*) FROM Cars")[0]['']
        
        # Общий доход
        revenue_result = self.execute_query("SELECT SUM(total_price) FROM Orders")
        stats['total_revenue'] = float(revenue_result[0]['']) if revenue_result[0][''] else 0
        
        # Популярные услуги
        stats['popular_services'] = self.execute_query("""
            SELECT TOP 3 s.name, COUNT(*) as count
            FROM Orders o
            JOIN Services s ON o.service_id = s.id
            GROUP BY s.name
            ORDER BY count DESC
        """)
        
        return stats
    
    def update_order_status(self, order_id, status):
        """Обновить статус заказа"""
        query = "UPDATE Orders SET status = ? WHERE id = ?"
        return self.execute_query(query, (status, order_id))

# Создаем глобальный экземпляр БД
db = Database()