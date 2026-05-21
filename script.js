// Конфигурация API
const API_BASE_URL = 'http://localhost:5000/api';

// DOM элементы
let currentServices = [];

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    // Загружаем услуги
    loadServices();
    
    // Настраиваем форму
    setupForm();
    
    // Настраиваем навигацию
    setupNavigation();
    
    // Проверяем URL на наличие хэша
    scrollToSection();
});

// Загрузка услуг с сервера
async function loadServices() {
    try {
        const response = await fetch(`${API_BASE_URL}/services`);
        
        if (!response.ok) {
            throw new Error('Ошибка загрузки услуг');
        }
        
        currentServices = await response.json();
        displayServices(currentServices);
        populateServiceSelect(currentServices);
        
    } catch (error) {
        console.error('Ошибка:', error);
        document.getElementById('services-container').innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-triangle"></i>
                Не удалось загрузить услуги. Проверьте подключение к серверу.
            </div>
        `;
    }
}

// Отображение услуг на странице
function displayServices(services) {
    const container = document.getElementById('services-container');
    
    if (!services || services.length === 0) {
        container.innerHTML = '<div class="loading">Услуги не найдены</div>';
        return;
    }
    
    const servicesHTML = services.map(service => `
        <div class="service-card fade-in">
            <div class="service-header">
                <h3>${service.name}</h3>
                <div class="service-price">${formatPrice(service.price)} ₽</div>
            </div>
            <div class="service-body">
                <p>${service.description || 'Описание услуги'}</p>
                <ul class="service-features">
                    <li><i class="fas fa-check"></i> Увеличение мощности</li>
                    <li><i class="fas fa-check"></i> Гарантия 1 год</li>
                    <li><i class="fas fa-check"></i> Бесплатная диагностика</li>
                </ul>
                <button onclick="selectService(${service.id})" class="btn btn-primary" style="width: 100%;">
                    <i class="fas fa-calendar-check"></i> Выбрать эту услугу
                </button>
            </div>
        </div>
    `).join('');
    
    container.innerHTML = servicesHTML;
}

// Заполнение select в форме
function populateServiceSelect(services) {
    const select = document.getElementById('service');
    
    // Очищаем существующие опции (кроме первой)
    while (select.options.length > 1) {
        select.remove(1);
    }
    
    // Добавляем опции услуг
    services.forEach(service => {
        const option = document.createElement('option');
        option.value = service.id;
        option.textContent = `${service.name} - ${formatPrice(service.price)} ₽`;
        select.appendChild(option);
    });
}

// Выбор услуги (прокрутка к форме и выбор в select)
function selectService(serviceId) {
    document.getElementById('service').value = serviceId;
    
    // Прокручиваем к форме
    document.querySelector('#order').scrollIntoView({
        behavior: 'smooth'
    });
    
    // Выделяем выбранный select
    const select = document.getElementById('service');
    select.focus();
    select.style.borderColor = '#00a8ff';
    select.style.boxShadow = '0 0 0 3px rgba(0, 168, 255, 0.2)';
    
    // Убираем выделение через 2 секунды
    setTimeout(() => {
        select.style.borderColor = '';
        select.style.boxShadow = '';
    }, 2000);
}

// Настройка формы
function setupForm() {
    const form = document.getElementById('order-form');
    
    form.addEventListener('submit', async function(event) {
        event.preventDefault();
        
        // Валидация телефона
        const phoneInput = document.getElementById('phone');
        const phone = phoneInput.value.replace(/\D/g, '');
        
        if (phone.length < 10) {
            showError('Введите корректный номер телефона');
            phoneInput.focus();
            return;
        }
        
        // Сбор данных формы
        const formData = {
            full_name: document.getElementById('full-name').value,
            phone: phone,
            brand: document.getElementById('brand').value,
            model: document.getElementById('model').value,
            year: document.getElementById('year').value || null,
            service_id: parseInt(document.getElementById('service').value),
            notes: document.getElementById('notes').value
        };
        
        // Отправка данных
        await submitOrder(formData);
    });
}

// Отправка заказа на сервер
async function submitOrder(orderData) {
    const submitBtn = document.querySelector('#order-form button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    
    try {
        // Показываем индикатор загрузки
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> ОТПРАВКА...';
        submitBtn.disabled = true;
        
        const response = await fetch(`${API_BASE_URL}/order`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(orderData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Ошибка отправки');
        }
        
        const result = await response.json();
        
        // Показываем успешное сообщение
        showSuccessMessage(result);
        
        // Скрываем форму
        document.getElementById('order-form').style.display = 'none';
        
    } catch (error) {
        console.error('Ошибка:', error);
        showError(error.message || 'Произошла ошибка при отправке заявки');
        
        // Восстанавливаем кнопку
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
    }
}

// Показать сообщение об успехе
function showSuccessMessage(result) {
    const successDiv = document.getElementById('success-message');
    const orderDetails = document.getElementById('order-details');
    
    orderDetails.innerHTML = `
        <div style="text-align: left; max-width: 500px; margin: 0 auto;">
            <p><strong>Номер заявки:</strong> #${result.order_id}</p>
            <p><strong>Клиент:</strong> ${result.client}</p>
            <p><strong>Услуга:</strong> ${result.service}</p>
            <p><strong>Стоимость:</strong> ${formatPrice(result.price)} ₽</p>
            <p><strong>Статус:</strong> <span class="status-badge status-new">Новая</span></p>
            <hr style="margin: 20px 0; border-color: rgba(255,255,255,0.2);">
            <p style="font-size: 0.9rem; opacity: 0.8;">
                <i class="fas fa-info-circle"></i> Данные сохранены в SQL Server. 
                Заявку можно посмотреть в админ-панели.
            </p>
        </div>
    `;
    
    successDiv.style.display = 'block';
    successDiv.scrollIntoView({ behavior: 'smooth' });
}

// Сброс формы
function resetForm() {
    document.getElementById('order-form').reset();
    document.getElementById('order-form').style.display = 'block';
    document.getElementById('success-message').style.display = 'none';
    
    // Прокручиваем к форме
    document.querySelector('#order').scrollIntoView({
        behavior: 'smooth'
    });
}

// Настройка навигации
function setupNavigation() {
    // Мобильное меню
    const menuToggle = document.querySelector('.menu-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (menuToggle) {
        menuToggle.addEventListener('click', () => {
            navMenu.classList.toggle('active');
        });
    }
    
    // Плавная прокрутка
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            if (href === '#' || href === '#home') {
                e.preventDefault();
                window.scrollTo({
                    top: 0,
                    behavior: 'smooth'
                });
                
                // Закрываем мобильное меню
                if (navMenu) navMenu.classList.remove('active');
                return;
            }
            
            if (href.startsWith('#')) {
                e.preventDefault();
                const targetId = href.substring(1);
                const targetElement = document.getElementById(targetId);
                
                if (targetElement) {
                    // Закрываем мобильное меню
                    if (navMenu) navMenu.classList.remove('active');
                    
                    targetElement.scrollIntoView({
                        behavior: 'smooth'
                    });
                    
                    // Обновляем активную ссылку
                    updateActiveNavLink(targetId);
                }
            }
        });
    });
    
    // Обновление активной ссылки при скролле
    window.addEventListener('scroll', updateActiveNavLinkOnScroll);
}

// Обновление активной ссылки в навигации
function updateActiveNavLink(sectionId = 'home') {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
        
        const href = link.getAttribute('href');
        if (href === `#${sectionId}`) {
            link.classList.add('active');
        }
    });
}

function updateActiveNavLinkOnScroll() {
    const sections = document.querySelectorAll('section[id]');
    const scrollPosition = window.scrollY + 100;
    
    sections.forEach(section => {
        const sectionTop = section.offsetTop;
        const sectionHeight = section.clientHeight;
        const sectionId = section.getAttribute('id');
        
        if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
            updateActiveNavLink(sectionId);
        }
    });
}

// Прокрутка к секции при загрузке с хэшем
function scrollToSection() {
    const hash = window.location.hash;
    
    if (hash && hash !== '#') {
        const targetId = hash.substring(1);
        const targetElement = document.getElementById(targetId);
        
        if (targetElement) {
            setTimeout(() => {
                targetElement.scrollIntoView({ behavior: 'smooth' });
                updateActiveNavLink(targetId);
            }, 100);
        }
    }
}

// Вспомогательные функции
function formatPrice(price) {
    return new Intl.NumberFormat('ru-RU').format(price);
}

function showError(message) {
    // Удаляем старые ошибки
    const oldError = document.querySelector('.error-message');
    if (oldError) oldError.remove();
    
    // Создаем новое сообщение об ошибке
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message fade-in';
    errorDiv.innerHTML = `<i class="fas fa-exclamation-circle"></i> ${message}`;
    
    // Вставляем перед формой
    const form = document.getElementById('order-form');
    form.parentNode.insertBefore(errorDiv, form);
    
    // Автоматически скрываем через 5 секунд
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.style.opacity = '0';
            errorDiv.style.transition = 'opacity 0.5s';
            setTimeout(() => {
                if (errorDiv.parentNode) errorDiv.remove();
            }, 500);
        }
    }, 5000);
}

function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type} fade-in`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
        ${message}
    `;
    
    // Стили для уведомления
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        background: ${type === 'success' ? '#10b981' : '#ef4444'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        z-index: 9999;
        max-width: 400px;
    `;
    
    document.body.appendChild(notification);
    
    // Автоматически скрываем
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.5s';
        setTimeout(() => notification.remove(), 500);
    }, 3000);
}



// Экспортируем функции для использования в консоли
window.selectService = selectService;
window.resetForm = resetForm;