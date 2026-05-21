USE ChipTuningDB;
GO

-- Таблица услуг
CREATE TABLE Services (
    id INT PRIMARY KEY IDENTITY(1,1),
    name NVARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    description NVARCHAR(500),
    duration_hours INT DEFAULT 2
);
GO

-- Таблица клиентов
CREATE TABLE Clients (
    id INT PRIMARY KEY IDENTITY(1,1),
    full_name NVARCHAR(100) NOT NULL,
    phone NVARCHAR(20) NOT NULL,
    email NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE()
);
GO

-- Таблица автомобилей
CREATE TABLE Cars (
    id INT PRIMARY KEY IDENTITY(1,1),
    brand NVARCHAR(50) NOT NULL,
    model NVARCHAR(50) NOT NULL,
    year INT NULL,
    engine_volume FLOAT NULL,
    vin NVARCHAR(50) NULL,
    client_id INT FOREIGN KEY REFERENCES Clients(id) ON DELETE CASCADE
);
GO

-- Таблица заказов
CREATE TABLE Orders (
    id INT PRIMARY KEY IDENTITY(1,1),
    client_id INT NOT NULL FOREIGN KEY REFERENCES Clients(id) ON DELETE CASCADE,
    car_id INT NOT NULL FOREIGN KEY REFERENCES Cars(id) ON DELETE CASCADE,
    service_id INT NOT NULL FOREIGN KEY REFERENCES Services(id),
    order_date DATETIME DEFAULT GETDATE(),
    appointment_date DATETIME NULL,
    status NVARCHAR(20) DEFAULT 'new',
    notes NVARCHAR(1000),
    total_price DECIMAL(10,2) NOT NULL
);
GO

-- Таблица администраторов
CREATE TABLE Admins (
    id INT PRIMARY KEY IDENTITY(1,1),
    username NVARCHAR(50) UNIQUE NOT NULL,
    password_hash NVARCHAR(255) NOT NULL,
    full_name NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE(),
    last_login DATETIME NULL
);
GO


