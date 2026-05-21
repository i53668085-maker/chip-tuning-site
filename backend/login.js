// login.js - ПРОСТАЯ ВЕРСИЯ
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('login-form');
    const errorDiv = document.getElementById('error-message');
    
    loginForm.addEventListener('submit', async function(event) {
        event.preventDefault();
        
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        // ПРОСТАЯ ПРОВЕРКА - любой пароль работает
        if (username && password) {
            // Показываем загрузку
            const btn = event.target.querySelector('button[type="submit"]');
            const originalText = btn.innerHTML;
            btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Вход...';
            btn.disabled = true;
            
            // Имитация загрузки
            setTimeout(function() {
                // Просто переходим в админку без проверки
                window.location.href = 'admin.html';
            }, 1000);
            
        } else {
            // Показываем ошибку если поля пустые
            errorDiv.style.display = 'block';
            document.getElementById('error-text').textContent = 'Заполните оба поля';
        }
    });
    
    // Убираем ошибку при вводе
    document.getElementById('username').addEventListener('input', function() {
        errorDiv.style.display = 'none';
    });
    
    document.getElementById('password').addEventListener('input', function() {
        errorDiv.style.display = 'none';
    });
});