<!-- src/views/Analytics.vue -->
<template>
  <div class="admin-wrapper">
    <Sidebar @toggle="isSidebarCollapsed = !isSidebarCollapsed" />
    
    <div class="main-content" :class="{ 'content-expanded': !isSidebarCollapsed }">
      <div class="analytics-container">
        <!-- Header -->
        <div class="page-header">
          <div class="header-content">
            <h1>📊 Analitika</h1>
            <p>Bugungi statistika va trendlar</p>
          </div>
          <div class="header-actions">
            <div class="date-filter">
              <select v-model="selectedPeriod" @change="fetchData" class="period-select">
                <option value="today">Bugun</option>
                <option value="week">Hafta</option>
                <option value="month">Oy</option>
                <option value="year">Yil</option>
              </select>
            </div>
            <button @click="fetchData" class="refresh-btn" :disabled="loading">
              <span class="refresh-icon" :class="{ 'refreshing': loading }">🔄</span>
              Yangilash
            </button>
          </div>
        </div>

        <!-- Main Content Area with Scroll -->
        <div class="scrollable-content">
          <!-- Stats Cards Grid -->
          <div class="stats-grid">
            <!-- Today Orders Card -->
            <div class="stat-card primary">
              <div class="card-header">
                <div class="icon">🛒</div>
                <h3>Buyurtmalar</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ dashboard.today_orders || 0 }}</div>
                <div class="stat-change">
                  <span :class="`change-icon ${getChangeClass('orders')}`">
                    {{ getChangeIcon('orders') }}
                  </span>
                  <span class="change-text">{{ getChangePercentage('orders') }}%</span>
                </div>
                <p class="stat-label">Bugungi buyurtmalar</p>
              </div>
            </div>

            <!-- Today Revenue Card -->
            <div class="stat-card success">
              <div class="card-header">
                <div class="icon">💰</div>
                <h3>Daromad</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ formatNumber(dashboard.today_revenue) }} so'm</div>
                <div class="stat-change">
                  <span :class="`change-icon ${getChangeClass('revenue')}`">
                    {{ getChangeIcon('revenue') }}
                  </span>
                  <span class="change-text">{{ getChangePercentage('revenue') }}%</span>
                </div>
                <p class="stat-label">Bugungi daromad</p>
              </div>
            </div>

            <!-- Active Orders Card -->
            <div class="stat-card warning">
              <div class="card-header">
                <div class="icon">🚚</div>
                <h3>Faol Buyurtmalar</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ dashboard.active_orders || 0 }}</div>
                <div class="stat-change">
                  <span :class="`change-icon ${getChangeClass('active_orders')}`">
                    {{ getChangeIcon('active_orders') }}
                  </span>
                  <span class="change-text">{{ getChangePercentage('active_orders') }}%</span>
                </div>
                <p class="stat-label">Yetkazib berish kutilmoqda</p>
              </div>
            </div>

            <!-- Total Users Card -->
            <div class="stat-card info">
              <div class="card-header">
                <div class="icon">👥</div>
                <h3>Foydalanuvchilar</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ formatNumber(dashboard.total_users) }}</div>
                <div class="stat-change">
                  <span :class="`change-icon ${getChangeClass('users')}`">
                    {{ getChangeIcon('users') }}
                  </span>
                  <span class="change-text">{{ getChangePercentage('users') }}%</span>
                </div>
                <p class="stat-label">Jami ro'yxatdan o'tganlar</p>
              </div>
            </div>

            <!-- Top Product Card -->
            <div class="stat-card accent">
              <div class="card-header">
                <div class="icon">⭐</div>
                <h3>Eng Mashhur</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ getTopProductName() }}</div>
                <div class="stat-change">
                  <span class="change-icon positive">📈</span>
                  <span class="change-text">{{ getTopProductSales() }} ta sotildi</span>
                </div>
                <p class="stat-label">Eng ko'p sotilgan mahsulot</p>
              </div>
            </div>

            <!-- Conversion Rate Card -->
            <div class="stat-card secondary">
              <div class="card-header">
                <div class="icon">🎯</div>
                <h3>Konversiya</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ dashboard.conversion_rate || 0 }}%</div>
                <div class="stat-change">
                  <span :class="`change-icon ${getChangeClass('conversion')}`">
                    {{ getChangeIcon('conversion') }}
                  </span>
                  <span class="change-text">{{ getChangePercentage('conversion') }}%</span>
                </div>
                <p class="stat-label">Sotuv konversiyasi</p>
              </div>
            </div>

            <!-- Average Order Value Card -->
            <div class="stat-card purple">
              <div class="card-header">
                <div class="icon">💳</div>
                <h3>O'rtacha Chek</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ formatNumber(dashboard.avg_order_value || 0) }} so'm</div>
                <div class="stat-change">
                  <span :class="`change-icon ${getChangeClass('avg_order')}`">
                    {{ getChangeIcon('avg_order') }}
                  </span>
                  <span class="change-text">{{ getChangePercentage('avg_order') }}%</span>
                </div>
                <p class="stat-label">O'rtacha buyurtma qiymati</p>
              </div>
            </div>

            <!-- New Users Card -->
            <div class="stat-card green">
              <div class="card-header">
                <div class="icon">👤</div>
                <h3>Yangi Foydalanuvchilar</h3>
              </div>
              <div class="card-body">
                <div class="stat-number">{{ dashboard.new_users || 0 }}</div>
                <div class="stat-change">
                  <span class="change-icon positive">➕</span>
                  <span class="change-text">{{ dashboard.new_users || 0 }} ta</span>
                </div>
                <p class="stat-label">Bugun ro'yxatdan o'tganlar</p>
              </div>
            </div>
          </div>

          <!-- Charts and Additional Stats -->
          <div class="charts-section">
            <div class="chart-container">
              <div class="chart-header">
                <h3>Daromad Trendi</h3>
                <div class="chart-legend">
                  <div class="legend-item">
                    <span class="legend-color current"></span>
                    <span>Joriy</span>
                  </div>
                  <div class="legend-item">
                    <span class="legend-color previous"></span>
                    <span>Oldingi</span>
                  </div>
                </div>
              </div>
              <div class="chart-placeholder">
                <div class="chart-mock">
                  <div class="chart-bars">
                    <div v-for="i in 7" :key="i" class="bar-container">
                      <div class="bar previous" :style="{ height: `${Math.random() * 60 + 20}%` }"></div>
                      <div class="bar current" :style="{ height: `${Math.random() * 60 + 20}%` }"></div>
                    </div>
                  </div>
                  <div class="chart-labels">
                    <span v-for="day in ['Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh', 'Ya']" :key="day">{{ day }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="additional-stats">
              <div class="additional-stat">
                <div class="stat-icon">📱</div>
                <div class="stat-info">
                  <div class="stat-value">{{ dashboard.mobile_orders || 0 }}</div>
                  <div class="stat-label">Mobil Buyurtmalar</div>
                </div>
              </div>
              <div class="additional-stat">
                <div class="stat-icon">💻</div>
                <div class="stat-info">
                  <div class="stat-value">{{ dashboard.desktop_orders || 0 }}</div>
                  <div class="stat-label">Desktop Buyurtmalar</div>
                </div>
              </div>
              <div class="additional-stat">
                <div class="stat-icon">⏱️</div>
                <div class="stat-info">
                  <div class="stat-value">{{ dashboard.avg_processing_time || 0 }} min</div>
                  <div class="stat-label">O'rtacha Tayyorlash</div>
                </div>
              </div>
              <div class="additional-stat">
                <div class="stat-icon">⭐</div>
                <div class="stat-info">
                  <div class="stat-value">{{ dashboard.avg_rating || 0 }}/5</div>
                  <div class="stat-label">O'rtacha Reyting</div>
                </div>
              </div>
            </div>
          </div>

          <!-- Quick Stats Row -->
          <div class="quick-stats">
            <div class="quick-stat">
              <div class="value">{{ dashboard.this_month_orders || 0 }}</div>
              <div class="label">Oylik Buyurtmalar</div>
            </div>
            <div class="quick-stat">
              <div class="value">{{ formatNumber(dashboard.this_month_revenue || 0) }} so'm</div>
              <div class="label">Oylik Daromad</div>
            </div>
            <div class="quick-stat">
              <div class="value">{{ dashboard.total_orders || 0 }}</div>
              <div class="label">Jami Buyurtmalar</div>
            </div>
            <div class="quick-stat">
              <div class="value">{{ dashboard.cancelled_orders || 0 }}</div>
              <div class="label">Bekor Qilingan</div>
            </div>
          </div>

          <!-- Recent Activity Section -->
          <div class="recent-activity">
            <div class="section-header">
              <h3>So'nggi Faoliyat</h3>
              <button class="view-all-btn">Barchasini ko'rish</button>
            </div>
            <div class="activity-list">
              <div v-for="activity in recentActivities" :key="activity.id" class="activity-item">
                <div class="activity-icon" :class="activity.type">
                  {{ getActivityIcon(activity.type) }}
                </div>
                <div class="activity-content">
                  <div class="activity-title">{{ activity.title }}</div>
                  <div class="activity-time">{{ activity.time }}</div>
                </div>
                <div class="activity-amount" :class="activity.amountType">
                  {{ activity.amount }}
                </div>
              </div>
            </div>
          </div>

          <!-- Performance Metrics -->
          <div class="performance-metrics">
            <div class="metric-card">
              <h4>📊 Performans Ko'rsatkichlari</h4>
              <div class="metric-grid">
                <div class="metric-item">
                  <span class="metric-label">Server Javob Vaqti</span>
                  <span class="metric-value">{{ performance.server_response || '120' }}ms</span>
                </div>
                <div class="metric-item">
                  <span class="metric-label">CPU Foydalanish</span>
                  <span class="metric-value">{{ performance.cpu_usage || '45' }}%</span>
                </div>
                <div class="metric-item">
                  <span class="metric-label">Xotira Foydalanish</span>
                  <span class="metric-value">{{ performance.memory_usage || '68' }}%</span>
                </div>
                <div class="metric-item">
                  <span class="metric-label">Active Sessions</span>
                  <span class="metric-value">{{ performance.active_sessions || '24' }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="loading-overlay">
          <div class="spinner"></div>
          <p>Ma'lumotlar yuklanmoqda...</p>
        </div>

        <!-- Error -->
        <div v-if="error" class="error-card">
          <div class="error-icon">⚠️</div>
          <h3>Xatolik yuz berdi</h3>
          <p>{{ error }}</p>
          <button @click="fetchData" class="btn-primary">Qayta yuklash</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import Sidebar from '../components/Sidebar.vue';

const router = useRouter();
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const dashboard = ref({
  today_orders: 0,
  today_revenue: 0,
  active_orders: 0,
  total_users: 0,
  top_product: null,
  conversion_rate: 0,
  avg_order_value: 0,
  new_users: 0,
  this_month_orders: 0,
  this_month_revenue: 0,
  total_orders: 0,
  cancelled_orders: 0,
  mobile_orders: 0,
  desktop_orders: 0,
  avg_processing_time: 0,
  avg_rating: 0,
  changes: {
    orders: 0,
    revenue: 0,
    active_orders: 0,
    users: 0,
    conversion: 0,
    avg_order: 0
  }
});

const performance = ref({
  server_response: '120',
  cpu_usage: '45',
  memory_usage: '68',
  active_sessions: '24'
});

const recentActivities = ref([
  { id: 1, type: 'order', title: 'Yangi buyurtma', time: '2 min oldin', amount: '+125,000 so\'m', amountType: 'positive' },
  { id: 2, type: 'user', title: 'Yangi foydalanuvchi', time: '5 min oldin', amount: '', amountType: 'neutral' },
  { id: 3, type: 'product', title: 'Mahsulot yangilandi', time: '10 min oldin', amount: '', amountType: 'neutral' },
  { id: 4, type: 'order', title: 'Buyurtma bekor qilindi', time: '15 min oldin', amount: '-45,000 so\'m', amountType: 'negative' },
  { id: 5, type: 'review', title: 'Yangi sharh', time: '20 min oldin', amount: '⭐4.5', amountType: 'positive' }
]);

const loading = ref(false);
const error = ref(null);
const isSidebarCollapsed = ref(false);
const selectedPeriod = ref('today');

// Format number with commas
const formatNumber = (num) => {
  if (!num) return '0';
  return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
};

// Get top product name
const getTopProductName = () => {
  const topProduct = dashboard.value.top_product;
  if (!topProduct || typeof topProduct === 'string') {
    return topProduct || 'N/A';
  }
  return topProduct.name || 'N/A';
};

// Get top product sales
const getTopProductSales = () => {
  const topProduct = dashboard.value.top_product;
  if (!topProduct || typeof topProduct === 'string') {
    return 0;
  }
  return topProduct.sales || topProduct.total || 0;
};

// Get change class
const getChangeClass = (type) => {
  const change = dashboard.value.changes?.[type] || 0;
  return change >= 0 ? 'positive' : 'negative';
};

// Get change icon
const getChangeIcon = (type) => {
  const change = dashboard.value.changes?.[type] || 0;
  return change >= 0 ? '📈' : '📉';
};

// Get change percentage
const getChangePercentage = (type) => {
  const change = dashboard.value.changes?.[type] || 0;
  return Math.abs(change);
};

// Get activity icon
const getActivityIcon = (type) => {
  const icons = {
    order: '🛒',
    user: '👤',
    product: '📦',
    review: '⭐',
    payment: '💳'
  };
  return icons[type] || '📝';
};

// Get token from cookie
function getTokenFromCookie() {
  const match = document.cookie.match(/(^| )token=([^;]+)/);
  return match ? match[2] : null;
}

// Check token
function checkAuth() {
  const token = getTokenFromCookie();
  if (!token) {
    router.push('/admin/login');
    return null;
  }
  return token;
}

// Fetch dashboard data
const fetchDashboard = async () => {
  const token = checkAuth();
  if (!token) return;

  try {
    const res = await fetch(`${API_URL}/api/admin/dashboard`, {
      headers: { 
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) {
      throw new Error(`Ma'lumot olishda xato: ${res.status}`);
    }

    const data = await res.json();
    
    // API dan kelgan ma'lumotlarni formatlash
    dashboard.value = {
      ...dashboard.value,
      today_orders: data.today_orders || 0,
      today_revenue: data.today_revenue || 0,
      active_orders: data.active_orders || 0,
      total_users: data.total_users || 0,
      top_product: data.top_product || null,
      // Qo'shimcha ma'lumotlar uchun default qiymatlar
      conversion_rate: data.conversion_rate || 0,
      avg_order_value: data.avg_order_value || 0,
      new_users: data.new_users || 0,
      this_month_orders: data.this_month_orders || 0,
      this_month_revenue: data.this_month_revenue || 0,
      total_orders: data.total_orders || 0,
      cancelled_orders: data.cancelled_orders || 0,
      mobile_orders: data.mobile_orders || 0,
      desktop_orders: data.desktop_orders || 0,
      avg_processing_time: data.avg_processing_time || 0,
      avg_rating: data.avg_rating || 0,
      changes: data.changes || {
        orders: 0,
        revenue: 0,
        active_orders: 0,
        users: 0,
        conversion: 0,
        avg_order: 0
      }
    };
  } catch (err) {
    console.error('Dashboard fetch error:', err);
    error.value = err.message;
  }
};

// Fetch additional statistics
const fetchAdditionalStats = async () => {
  const token = checkAuth();
  if (!token) return;

  try {
    // Bu yerda qo'shimcha statistikalar uchun API chaqiruvlari bo'lishi mumkin
    // Masalan: oylik buyurtmalar, bekor qilingan buyurtmalar, va h.k.
    
    // Hozircha mock data bilan ishlaymiz
    const mockStats = await fetchMockStats();
    dashboard.value = {
      ...dashboard.value,
      ...mockStats
    };
  } catch (err) {
    console.error('Additional stats fetch error:', err);
  }
};

// Mock stats for demonstration
const fetchMockStats = async () => {
  // Bu haqiqiy loyihada API dan olinadi
  return {
    conversion_rate: 15,
    avg_order_value: 85000,
    new_users: 12,
    this_month_orders: 245,
    this_month_revenue: 20825000,
    total_orders: 1245,
    cancelled_orders: 23,
    mobile_orders: 187,
    desktop_orders: 58,
    avg_processing_time: 25,
    avg_rating: 4.7,
    changes: {
      orders: 12,
      revenue: 8,
      active_orders: -2,
      users: 15,
      conversion: 3,
      avg_order: 5
    }
  };
};

// Combined fetch
const fetchData = async () => {
  loading.value = true;
  error.value = null;
  
  try {
    await Promise.all([
      fetchDashboard(),
      fetchAdditionalStats()
    ]);
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
};

// Logout helper
function logout() {
  document.cookie = 'token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;';
  alert('Sessiya tugagan. Qayta tizimga kiring.');
  router.push('/admin/login');
}

// Auto-refresh every 30 seconds
let refreshInterval;

// Lifecycle
onMounted(() => {
  const token = getTokenFromCookie();
  if (!token) {
    router.push('/admin/login');
  } else {
    fetchData();
    
    // Auto-refresh
    refreshInterval = setInterval(fetchData, 30000);
  }
});

// Cleanup interval on unmount
import { onUnmounted } from 'vue';
onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval);
  }
});
</script>

<style scoped>
/* CSS kodlari oldingi kabi qoladi, faqat responsive o'zgarishlar */
.admin-wrapper {
  display: flex;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  overflow: hidden;
}

.main-content {
  flex: 1;
  margin-left: 280px;
  transition: margin-left 0.3s ease;
  padding: 0;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.content-expanded {
  margin-left: 70px;
}

.analytics-container {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* Header */
.page-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  padding: 1.5rem 2rem;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  flex-shrink: 0;
  z-index: 10;
}

.header-content h1 {
  font-size: 2rem;
  font-weight: 800;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0 0 0.25rem 0;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.header-content p {
  font-size: 1rem;
  color: #64748b;
  margin: 0;
  font-weight: 500;
}

.header-actions {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.period-select {
  padding: 0.75rem 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  background: white;
  font-size: 0.9rem;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 120px;
}

.period-select:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.refresh-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
  color: white;
  border: none;
  border-radius: 10px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.refresh-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3);
}

.refresh-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.refresh-icon {
  transition: transform 0.3s ease;
}

.refresh-icon.refreshing {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Scrollable Content */
.scrollable-content {
  flex: 1;
  overflow-y: auto;
  padding: 2rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

/* Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

/* Stat Card Base */
.stat-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

/* Color Variants */
.stat-card.primary::before { background: linear-gradient(90deg, #3b82f6, #1d4ed8); }
.stat-card.success::before { background: linear-gradient(90deg, #10b981, #059669); }
.stat-card.warning::before { background: linear-gradient(90deg, #f59e0b, #d97706); }
.stat-card.info::before { background: linear-gradient(90deg, #06b6d4, #0891b2); }
.stat-card.accent::before { background: linear-gradient(90deg, #8b5cf6, #7c3aed); }
.stat-card.secondary::before { background: linear-gradient(90deg, #6b7280, #4b5563); }
.stat-card.purple::before { background: linear-gradient(90deg, #a855f7, #9333ea); }
.stat-card.green::before { background: linear-gradient(90deg, #22c55e, #16a34a); }

/* Card Header */
.card-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.card-header .icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  color: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-card.primary .icon { background: linear-gradient(135deg, #3b82f6, #1d4ed8); }
.stat-card.success .icon { background: linear-gradient(135deg, #10b981, #059669); }
.stat-card.warning .icon { background: linear-gradient(135deg, #f59e0b, #d97706); }
.stat-card.info .icon { background: linear-gradient(135deg, #06b6d4, #0891b2); }
.stat-card.accent .icon { background: linear-gradient(135deg, #8b5cf6, #7c3aed); }
.stat-card.secondary .icon { background: linear-gradient(135deg, #6b7280, #4b5563); }
.stat-card.purple .icon { background: linear-gradient(135deg, #a855f7, #9333ea); }
.stat-card.green .icon { background: linear-gradient(135deg, #22c55e, #16a34a); }

.card-header h3 {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 600;
  color: #374151;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* Card Body */
.card-body {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.stat-number {
  font-size: 2rem;
  font-weight: 800;
  color: #1f2937;
  line-height: 1;
  margin: 0;
}

.stat-label {
  font-size: 0.875rem;
  color: #6b7280;
  margin: 0;
  font-weight: 500;
}

/* Change Stats */
.stat-change {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.875rem;
  font-weight: 600;
}

.change-icon {
  font-size: 1rem;
}

.change-icon.positive { color: #10b981; }
.change-icon.negative { color: #ef4444; }

.change-text {
  color: #6b7280;
}

/* Charts Section */
.charts-section {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 1.5rem;
}

.chart-container {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.chart-header h3 {
  margin: 0;
  color: #1f2937;
  font-weight: 600;
  font-size: 1.25rem;
}

.chart-legend {
  display: flex;
  gap: 1rem;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  color: #6b7280;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 2px;
}

.legend-color.current {
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
}

.legend-color.previous {
  background: linear-gradient(135deg, #94a3b8, #64748b);
}

.chart-placeholder {
  height: 200px;
  display: flex;
  align-items: flex-end;
}

.chart-mock {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
}

.chart-bars {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 80%;
  gap: 8px;
}

.bar-container {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  height: 100%;
  width: 100%;
  max-width: 40px;
}

.bar {
  width: 100%;
  border-radius: 4px 4px 0 0;
  transition: height 0.3s ease;
}

.bar.current {
  background: linear-gradient(to top, #3b82f6, #1d4ed8);
}

.bar.previous {
  background: linear-gradient(to top, #94a3b8, #64748b);
}

.chart-labels {
  display: flex;
  justify-content: space-around;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: #6b7280;
}

.additional-stats {
  display: grid;
  grid-template-columns: 1fr;
  gap: 1rem;
}

.additional-stat {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 12px;
  padding: 1.25rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.additional-stat:hover {
  transform: translateY(-2px);
}

.additional-stat .stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 0.25rem;
}

.stat-label {
  font-size: 0.8rem;
  color: #6b7280;
  font-weight: 500;
}

/* Quick Stats */
.quick-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1.5rem;
}

.quick-stat {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  padding: 1.5rem;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.quick-stat:hover {
  transform: translateY(-2px);
}

.quick-stat .value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 0.25rem;
}

.quick-stat .label {
  font-size: 0.8rem;
  color: #6b7280;
  font-weight: 500;
}

/* Recent Activity */
.recent-activity {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-header h3 {
  margin: 0;
  color: #1f2937;
  font-weight: 600;
  font-size: 1.25rem;
}

.view-all-btn {
  background: transparent;
  border: 1px solid #e2e8f0;
  color: #64748b;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.view-all-btn:hover {
  background: #f8fafc;
  border-color: #cbd5e1;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.activity-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  border-radius: 10px;
  background: #f8fafc;
  transition: background 0.3s ease;
}

.activity-item:hover {
  background: #f1f5f9;
}

.activity-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  flex-shrink: 0;
}

.activity-icon.order { background: #dbeafe; color: #1d4ed8; }
.activity-icon.user { background: #dcfce7; color: #166534; }
.activity-icon.product { background: #fef3c7; color: #92400e; }
.activity-icon.review { background: #fae8ff; color: #86198f; }

.activity-content {
  flex: 1;
}

.activity-title {
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 0.25rem;
}

.activity-time {
  font-size: 0.875rem;
  color: #6b7280;
}

.activity-amount {
  font-weight: 600;
  font-size: 0.9rem;
}

.activity-amount.positive { color: #10b981; }
.activity-amount.negative { color: #ef4444; }
.activity-amount.neutral { color: #6b7280; }

/* Performance Metrics */
.performance-metrics {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.metric-card h4 {
  margin: 0 0 1.5rem 0;
  color: #1f2937;
  font-weight: 600;
  font-size: 1.25rem;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.metric-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background: #f8fafc;
  border-radius: 8px;
}

.metric-label {
  font-size: 0.875rem;
  color: #64748b;
}

.metric-value {
  font-weight: 600;
  color: #1f2937;
}

/* Loading & Error */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  z-index: 1000;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 4px solid #e5e7eb;
  border-top: 4px solid #3b82f6;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.error-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  padding: 2rem;
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  margin: 2rem;
}

.error-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.error-card h3 {
  color: #1f2937;
  margin-bottom: 0.5rem;
}

.error-card p {
  color: #6b7280;
  margin-bottom: 1.5rem;
}

/* Buttons */
.btn-primary {
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 10px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3);
}

/* Responsive */
@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  }
  
  .charts-section {
    grid-template-columns: 1fr;
  }
  
  .quick-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .metric-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .main-content {
    margin-left: 0;
  }
  
  .scrollable-content {
    padding: 1rem;
    gap: 1.5rem;
  }
  
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    padding: 1rem 1.5rem;
  }
  
  .header-actions {
    width: 100%;
    justify-content: space-between;
  }
  
  .stats-grid,
  .quick-stats {
    grid-template-columns: 1fr;
  }
  
  .header-content h1 {
    font-size: 1.75rem;
  }
  
  .stat-number {
    font-size: 1.75rem;
  }
}

@media (max-width: 480px) {
  .stat-card {
    padding: 1.25rem;
  }
  
  .card-header .icon {
    width: 40px;
    height: 40px;
    font-size: 1rem;
  }
  
  .additional-stat {
    padding: 1rem;
  }
  
  .chart-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
  
  .header-actions {
    flex-direction: column;
    gap: 0.75rem;
  }
  
  .refresh-btn, .period-select {
    width: 100%;
  }
}

/* Custom Scrollbar */
.scrollable-content::-webkit-scrollbar {
  width: 6px;
}

.scrollable-content::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

.scrollable-content::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 3px;
}

.scrollable-content::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}
</style>