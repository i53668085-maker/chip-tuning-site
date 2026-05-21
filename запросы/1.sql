CREATE TABLE services (
    id INT PRIMARY KEY IDENTITY(1,1),
    name NVARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    description NVARCHAR(MAX)
);
GO

-- Таблица пользователей
CREATE TABLE users (
    id INT PRIMARY KEY IDENTITY(1,1),
    name NVARCHAR(100) NOT NULL,
    phone NVARCHAR(20) NOT NULL,
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Таблица автомобилей
CREATE TABLE cars (
    id INT PRIMARY KEY IDENTITY(1,1),
    brand NVARCHAR(50) NOT NULL,
    model NVARCHAR(50) NOT NULL,
    year INT NULL,
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Таблица заказов
CREATE TABLE orders (
    id INT PRIMARY KEY IDENTITY(1,1),
    user_id INT NOT NULL,
    car_id INT NOT NULL,
    service_id INT NOT NULL,
    message NVARCHAR(MAX),
    status NVARCHAR(20) DEFAULT 'new',
    created_at DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (car_id) REFERENCES cars(id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE CASCADE
);
GO