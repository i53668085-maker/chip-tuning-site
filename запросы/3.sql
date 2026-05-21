CREATE TABLE Admins (
    id INT PRIMARY KEY IDENTITY(1,1),
    username NVARCHAR(50) UNIQUE NOT NULL,
    password_hash NVARCHAR(255) NOT NULL, -- Хеш пароля
    full_name NVARCHAR(100),
    email NVARCHAR(100),
    created_at DATETIME DEFAULT GETDATE(),
    last_login DATETIME NULL
);
GO

-- Создаем триггер для хеширования пароля
CREATE TRIGGER trg_HashPassword
ON Admins
INSTEAD OF INSERT
AS
BEGIN
    INSERT INTO Admins (username, password_hash, full_name, email, created_at)
    SELECT 
        username,
        -- В реальном проекте используй более сложное хеширование!
        CONVERT(NVARCHAR(255), HASHBYTES('SHA2_256', password + 's3cr3t_s4lt'), 2) as password_hash,
        full_name,
        email,
        GETDATE()
    FROM inserted;
END;
GO

-- Добавляем администратора по умолчанию
INSERT INTO Admins (username, password, full_name, email)
VALUES ('admin', 'admin123', 'Администратор', 'admin@chiptuning.ru');
GO

-- Создаем представление для логов входа
CREATE VIEW vw_LoginLogs AS
SELECT 
    id,
    username,
    last_login,
    CASE 
        WHEN DATEDIFF(HOUR, last_login, GETDATE()) < 24 THEN 'Сегодня'
        ELSE CONVERT(NVARCHAR, DATEDIFF(DAY, last_login, GETDATE())) + ' дней назад'
    END as last_login_text
FROM Admins;