// admin.js - упрощенная версия
const API_BASE_URL = 'http://localhost:5000/api';

// УПРОЩЕННАЯ ПРОВЕРКА - сразу загружаем данные
document.addEventListener('DOMContentLoaded', async function() {
    console.log('Админ-панель загружена');
    
    // Сразу загружаем данные без проверки авторизации
    await loadStatistics();
    await loadOrders();
    updateCurrentTime();
    
    // Автообновление каждые 30 секунд
    setInterval(refreshData, 30000);
    
    // Добавим кнопку для тестовых данных
    addTestDataButton();
});

// Добавляем кнопку для тестовых данных
function addTestDataButton() {
    const header = document.querySelector('.admin-header .container');
    if (header) {
        const testBtn = document.createElement('button');
        testBtn.className = 'btn btn-primary';
        testBtn.style.marginLeft = '10px';
        testBtn.innerHTML = '<i class="fas fa-database"></i> Тестовые данные';
        testBtn.onclick = addTestData;
        header.appendChild(testBtn);
    }
}

// Функция для добавления тестовых данных
async function addTestData() {
    try {
        const response = await fetch(`${API_BASE_URL}/test-data`);
        if (response.ok) {
            alert('Тестовые данные добавлены!');
            await refreshData();
        }
    } catch (error) {
        console.error('Ошибка:', error);
    }
}

// Загрузка статистики
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/statistics`);
        const stats = await response.json();
        
        document.getElementById('total-orders').textContent = stats.total_orders || 0;
        document.getElementById('new-orders').textContent = stats.new_orders || 0;
        document.getElementById('total-clients').textContent = stats.total_clients || 0;
        document.getElementById('total-revenue').textContent = formatPrice(stats.total_revenue || 0);
        
    } catch (error) {
        console.error('Ошибка статистики:', error);
    }
}

// Загрузка заказов
async function loadOrders() {
    try {
        const response = await fetch(`${API_BASE_URL}/orders`);
        const orders = await response.json();
        
        displayOrders(orders);
        document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
        
    } catch (error) {
        console.error('Ошибка загрузки заказов:', error);
        document.getElementById('orders-body').innerHTML = `
            <tr>
                <td colspan="9" style="text-align: center; padding: 40px; color: #ef4444;">
                    <i class="fas fa-exclamation-triangle"></i>
                    Сервер не отвечает. Запустите Flask сервер.
                </td>
            </tr>
        `;
    }
}

// Отображение заказов
function displayOrders(orders) {
    const tbody = document.getElementById('orders-body');
    
    if (!orders || orders.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="9" style="text-align: center; padding: 40px; color: #64748b;">
                    <i class="fas fa-inbox"></i>
                    Заявок пока нет. 
                    <button onclick="addTestData()" style="background: #00a8ff; color: white; border: none; padding: 5px 10px; border-radius: 4px; margin-left: 10px;">
                        Добавить тестовые
                    </button>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = orders.map(order => {
        const date = order.order_date ? new Date(order.order_date).toLocaleString('ru-RU') : '—';
        const status = order.status || 'new';
        
        let statusClass = 'status-new';
        let statusText = 'Новая';
        
        if (status.includes('progress') || status.includes('работе')) {
            statusClass = 'status-in-progress';
            statusText = 'В работе';
        } else if (status.includes('complete') || status.includes('выполнена')) {
            statusClass = 'status-completed';
            statusText = 'Выполнена';
        }
        
        return `
        <tr>
            <td><strong>#${order.id}</strong></td>
            <td>${date}</td>
            <td>${order.full_name || '—'}</td>
            <td>${order.phone || '—'}</td>
            <td>${order.brand || ''} ${order.model || ''}</td>
            <td>Услуга #${order.service_id || 1}</td>
            <td>${formatPrice(15000)} ₽</td>
            <td><span class="status-badge ${statusClass}">${statusText}</span></td>
            <td>
                <button onclick="showOrderDetails(${order.id})" style="background: #3b82f6; color: white; border: none; padding: 5px 10px; border-radius: 4px; cursor: pointer;">
                    <i class="fas fa-eye"></i>
                </button>
            </td>
        </tr>
        `;
    }).join('');
}

// Показать детали заказа
function showOrderDetails(orderId) {
    alert(`Детали заказа #${orderId}\n\nФункция просмотра деталей\n(для демонстрации в курсовой)`);
}

// Обновление данных
async function refreshData() {
    await loadStatistics();
    await loadOrders();
    updateCurrentTime();
}

// Вспомогательные функции
function updateCurrentTime() {
    const now = new Date().toLocaleString('ru-RU');
    document.getElementById('current-time').textContent = `Текущее время: ${now}`;
}

function formatPrice(price) {
    return new Intl.NumberFormat('ru-RU').format(price);
}

// Экспорт функций
window.refreshData = refreshData;
window.addTestData = addTestData;
window.showOrderDetails = showOrderDetails;