-- УДАЛЯЕМ СУЩЕСТВУЮЩИЕ ОБЪЕКТЫ В ПРАВИЛЬНОМ ПОРЯДКЕ
IF EXISTS (SELECT * FROM sys.views WHERE name = 'vw_OrderDetails')
    DROP VIEW vw_OrderDetails;
GO

IF EXISTS (SELECT * FROM sys.procedures WHERE name = 'sp_AddOrder')
    DROP PROCEDURE sp_AddOrder;
GO

-- УДАЛЯЕМ ТАБЛИЦЫ В ОБРАТНОМ ПОРЯДКЕ
IF EXISTS (SELECT * FROM sys.tables WHERE name = 'Orders')
    DROP TABLE Orders;
GO

IF EXISTS (SELECT * FROM sys.tables WHERE name = 'Cars')
    DROP TABLE Cars;
GO

IF EXISTS (SELECT * FROM sys.tables WHERE name = 'Clients')
    DROP TABLE Clients;
GO

IF EXISTS (SELECT * FROM sys.tables WHERE name = 'Services')
    DROP TABLE Services;
GO

IF EXISTS (SELECT * FROM sys.tables WHERE name = 'Admins')
    DROP TABLE Admins;
GO

-- СОЗДАЕМ БАЗУ С НУЛЯ (если нет)
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'ChipTuningDB')
BEGIN
    CREATE DATABASE ChipTuningDB;
END
GO

USE ChipTuningDB;
GO

-- 1. Таблица услуг
CREATE TABLE Services (
    id INT PRIMARY KEY IDENTITY(1,1),
    name NVARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    description NVARCHAR(500),
    duration_hours INT DEFAULT 2
);
GO

-- 2. Таблица клиентов
CREATE TABLE Clients (
    id INT PRIMARY KEY IDENTITY(1,1),
    full_name NVARCHAR(100) NOT NULL,
    phone NVARCHAR(20) NOT NULL,
    email NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- 3. Таблица автомобилей
CREATE TABLE Cars (
    id INT PRIMARY KEY IDENTITY(1,1),
    brand NVARCHAR(50) NOT NULL,
    model NVARCHAR(50) NOT NULL,
    year INT NULL,
    engine_volume FLOAT NULL,
    vin NVARCHAR(50) NULL,
    client_id INT
);
GO

-- 4. Таблица заказов
CREATE TABLE Orders (
    id INT PRIMARY KEY IDENTITY(1,1),
    client_id INT NOT NULL,
    car_id INT NOT NULL,
    service_id INT NOT NULL,
    order_date DATETIME DEFAULT GETDATE(),
    status NVARCHAR(20) DEFAULT 'new',
    notes NVARCHAR(1000),
    total_price DECIMAL(10,2) NOT NULL
);
GO

-- 5. Таблица администраторов
CREATE TABLE Admins (
    id INT PRIMARY KEY IDENTITY(1,1),
    username NVARCHAR(50) UNIQUE NOT NULL,
    password NVARCHAR(100) NOT NULL,
    full_name NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- ЗАПОЛНЯЕМ ДАННЫЕ
INSERT INTO Services (name, price, description, duration_hours) VALUES
(N'Stage 1 - Чип-тюнинг', 15000.00, N'Программное увеличение мощности до 20%', 3),
(N'Stage 2 - Аппаратный тюнинг', 35000.00, N'Замена деталей + прошивка', 6),
(N'Stage 3 - Полный тюнинг', 55000.00, N'Комплексная доработка двигателя', 10),
(N'Настройка АКПП', 12000.00, N'Адаптация автоматической коробки передач', 2),
(N'Удаление сажевого фильтра', 8000.00, N'Удаление DPF/FAP с перепрошивкой', 4),
(N'Отключение EGR', 7000.00, N'Отключение системы рециркуляции выхлопных газов', 3),
(N'Диагностика', 3000.00, N'Полная компьютерная диагностика', 1);
GO

-- Добавляем администратора
INSERT INTO Admins (username, password, full_name) 
VALUES ('admin', 'admin123', N'Администратор');
GO

-- СОЗДАЕМ ПРЕДСТАВЛЕНИЕ (БЕЗ PRINT ВНУТРИ!)
CREATE VIEW vw_OrderDetails AS
SELECT 
    o.id as order_id,
    o.order_date,
    o.status,
    o.total_price,
    o.notes,
    c.full_name,
    c.phone,
    c.email,
    car.brand,
    car.model,
    car.year,
    s.name as service_name,
    s.price as service_price
FROM Orders o
JOIN Clients c ON o.client_id = c.id
JOIN Cars car ON o.car_id = car.id
JOIN Services s ON o.service_id = s.id;
GO

PRINT '✅ Представление vw_OrderDetails создано';
GO

-- СОЗДАЕМ ПРОЦЕДУРУ
CREATE PROCEDURE sp_AddOrder
    @full_name NVARCHAR(100),
    @phone NVARCHAR(20),
    @brand NVARCHAR(50),
    @model NVARCHAR(50),
    @year INT = NULL,
    @service_id INT,
    @notes NVARCHAR(1000) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    
    BEGIN TRY
        -- Добавляем клиента
        INSERT INTO Clients (full_name, phone) 
        VALUES (@full_name, @phone);
        
        DECLARE @client_id INT = SCOPE_IDENTITY();
        
        -- Добавляем автомобиль
        INSERT INTO Cars (brand, model, year, client_id)
        VALUES (@brand, @model, @year, @client_id);
        
        DECLARE @car_id INT = SCOPE_IDENTITY();
        
        -- Получаем цену услуги
        DECLARE @price DECIMAL(10,2);
        SELECT @price = price FROM Services WHERE id = @service_id;
        
        -- Создаем заказ
        INSERT INTO Orders (client_id, car_id, service_id, total_price, notes)
        VALUES (@client_id, @car_id, @service_id, @price, @notes);
        
        DECLARE @order_id INT = SCOPE_IDENTITY();
        
        -- Получаем имя услуги
        DECLARE @service_name NVARCHAR(100);
        SELECT @service_name = name FROM Services WHERE id = @service_id;
        
        -- Возвращаем результат
        SELECT 
            @order_id as order_id,
            @full_name as client_name,
            @service_name as service_name,
            @price as price;
            
    END TRY
    BEGIN CATCH
        -- Возвращаем ошибку
        DECLARE @ErrorMessage NVARCHAR(4000) = ERROR_MESSAGE();
        
        SELECT 
            -1 as order_id,
            @ErrorMessage as error_message,
            NULL as service_name,
            NULL as price;
    END CATCH
END
GO

PRINT '✅ Процедура sp_AddOrder создана';
GO

-- ТЕСТИРУЕМ
PRINT '=== Тестируем процедуру sp_AddOrder ===';
EXEC sp_AddOrder 
    @full_name = N'Иванов Иван',
    @phone = N'89161234567',
    @brand = N'Audi',
    @model = N'A4',
    @year = 2020,
    @service_id = 1,
    @notes = N'Тестовый заказ';
GO

-- ПРОВЕРЯЕМ
PRINT '=== Проверяем данные ===';
PRINT 'Список услуг:';
SELECT * FROM Services;
GO

PRINT 'Список клиентов:';
SELECT * FROM Clients;
GO

PRINT 'Список автомобилей:';
SELECT * FROM Cars;
GO

PRINT 'Список заказов:';
SELECT * FROM Orders;
GO

PRINT 'Представление vw_OrderDetails:';
SELECT * FROM vw_OrderDetails;
GO

PRINT '========================================';
PRINT '✅ БАЗА ДАННЫХ ГОТОВА!';
PRINT '========================================';
PRINT 'Для курсовой:';
PRINT '1. База: ChipTuningDB';
PRINT '2. Таблиц: 5 (Services, Clients, Cars, Orders, Admins)';
PRINT '3. Админ: admin / admin123';
PRINT '4. Тестовый заказ создан';
PRINT '========================================';