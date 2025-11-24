<template>
  <div class="app-container">
    <!-- Header -->
    <header class="header">
      <button @click="$router.back()" class="back-button">
        <span class="back-icon">←</span>
      </button>
      <h1 class="logo">Mening buyurtmalarim</h1>
      <div class="header-placeholder"></div>
    </header>

    <!-- Loading State -->
    <div v-if="loading" class="loading-container">
      <div class="spinner"></div>
    </div>

    <!-- Orders Content -->
    <div v-else class="orders-content">
      <!-- Empty State -->
      <div v-if="orders.length === 0" class="empty-orders">
        <div class="empty-icon">📦</div>
        <h2 class="empty-title">Buyurtmalar yo'q</h2>
        <p class="empty-description">Siz hali hech qanday buyurtma bermagansiz</p>
        <button @click="$router.push('/')" class="start-shopping-btn">
          Xarid qilishni boshlash
        </button>
      </div>

      <!-- Orders List -->
      <div v-else class="orders-list">
        <div
          v-for="order in orders"
          :key="order.id"
          class="order-card"
        >
          <div class="order-header">
            <div class="order-info">
              <h3 class="order-number">Buyurtma #{{ order.id }}</h3>
              <span class="order-date">{{ formatDate(order.created_at) }}</span>
            </div>
            <div class="order-status" :class="getStatusClass(order.status)">
              {{ getStatusText(order.status) }}
            </div>
          </div>

          <div class="order-items">
            <div
              v-for="item in order.items"
              :key="item.id"
              class="order-item"
            >
              <span class="item-name">{{ item.name_snapshot }}</span>
              <span class="item-quantity">x{{ item.quantity }}</span>
              <span class="item-price">{{ formatPrice(item.subtotal) }}</span>
            </div>
          </div>

          <div class="order-footer">
            <div class="order-total">
              Jami: {{ formatPrice(order.final_total) }}
            </div>
            <div class="order-actions">
              <button @click="viewOrderDetails(order)" class="view-details-btn">
                Batafsil
              </button>
              <button 
                v-if="order.status === 'pending' || order.status === 'confirmed'"
                @click="cancelOrder(order.id)"
                class="cancel-order-btn"
                :disabled="cancellingOrderId === order.id"
              >
                <span v-if="cancellingOrderId === order.id" class="btn-spinner"></span>
                <span v-else>Bekor qilish</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Bottom Navbar -->
    <BottomNav :product-item-count="productItemCount" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import BottomNav from '../components/BottomNav.vue'

const router = useRouter()
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Reactive state
const loading = ref(true)
const orders = ref([])
const userData = ref(null)
const cancellingOrderId = ref(null)

// Cookie management
const getCookie = (name) => {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(';').shift()
  return null
}

// Helper functions
function formatPrice(price) {
  return new Intl.NumberFormat('uz-UZ').format(price) + ' soʻm'
}

function formatDate(dateString) {
  const date = new Date(dateString)
  return date.toLocaleDateString('uz-UZ', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function getStatusClass(status) {
  const statusClasses = {
    'pending': 'status-pending',
    'confirmed': 'status-confirmed',
    'cooking': 'status-preparing',
    'delivering': 'status-ontheway',
    'done': 'status-delivered',
    'cancelled': 'status-cancelled'
  }
  return statusClasses[status] || 'status-pending'
}

function getStatusText(status) {
  const statusTexts = {
    'pending': 'Kutilmoqda',
    'confirmed': 'Tasdiqlandi',
    'cooking': 'Tayyorlanmoqda',
    'delivering': "Yo'lda",
    'done': 'Yetkazib berildi',
    'cancelled': 'Bekor qilindi'
  }
  return statusTexts[status] || status
}

// Load user data
const loadUserData = () => {
  const userDataCookie = getCookie('user_data')
  if (userDataCookie) {
    try {
      userData.value = JSON.parse(userDataCookie)
    } catch (e) {
      console.error('Error parsing user data cookie:', e)
    }
  }
}

// Load orders
const loadOrders = async () => {
  if (!userData.value) {
    loading.value = false
    return
  }
  
  try {
    const response = await fetch(`${API_URL}/api/orders/my/${userData.value.telegram_id}`)
    if (response.ok) {
      orders.value = await response.json()
    } else {
      console.error('Failed to load orders:', response.status)
    }
  } catch (error) {
    console.error('Error loading orders:', error)
    alert('Buyurtmalarni yuklashda xatolik yuz berdi')
  } finally {
    loading.value = false
  }
}

// Cart data
const cart = ref({})
const productItemCount = computed(() => {
  return Object.values(cart.value).reduce((sum, qty) => sum + qty, 0)
})

// Load cart from cookie
const loadCart = () => {
  const cartData = getCookie('cart')
  if (cartData) {
    try {
      cart.value = JSON.parse(cartData)
    } catch (e) {
      console.error('Error parsing cart cookie:', e)
      cart.value = {}
    }
  }
}

// Methods
const viewOrderDetails = (order) => {
  // Navigate to order details page
  router.push(`/orders/${order.id}`)
}

const cancelOrder = async (orderId) => {
  if (!confirm('Buyurtmani bekor qilishni istaysizmi?')) {
    return
  }

  cancellingOrderId.value = orderId

  try {
    const response = await fetch(`${API_URL}/api/orders/${orderId}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        status: 'cancelled'
      })
    })

    if (response.ok) {
      // Update local orders array
      const orderIndex = orders.value.findIndex(order => order.id === orderId)
      if (orderIndex !== -1) {
        orders.value[orderIndex].status = 'cancelled'
      }
      alert('Buyurtma bekor qilindi')
    } else {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Buyurtmani bekor qilishda xatolik')
    }
  } catch (error) {
    console.error('Error cancelling order:', error)
    alert(error.message || 'Buyurtmani bekor qilishda xatolik yuz berdi')
  } finally {
    cancellingOrderId.value = null
  }
}

// Lifecycle
onMounted(async () => {
  loadUserData()
  loadCart()
  await loadOrders()
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: #f8f9fa;
  display: flex;
  flex-direction: column;
}

.header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: white;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  border-bottom: 1px solid #e9ecef;
}

.back-button {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 8px;
  margin: -8px;
  color: #333;
}

.logo {
  font-size: 1.2rem;
  font-weight: 700;
  color: #333;
  margin: 0;
  text-align: center;
  flex: 1;
}

.header-placeholder {
  width: 40px;
}

.loading-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #28a745;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.orders-content {
  flex: 1;
  padding: 16px;
  max-width: 500px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}

.empty-orders {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  text-align: center;
  min-height: 60vh;
}

.empty-icon {
  font-size: 6rem;
  margin-bottom: 20px;
  opacity: 0.5;
}

.empty-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #333;
  margin: 0 0 12px 0;
}

.empty-description {
  color: #666;
  margin: 0 0 30px 0;
  font-size: 1rem;
  line-height: 1.5;
}

.start-shopping-btn {
  background: #28a745;
  color: white;
  border: none;
  padding: 14px 28px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 1rem;
}

.start-shopping-btn:hover {
  background: #218838;
  transform: translateY(-1px);
}

.orders-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding-bottom: 20px;
}

.order-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  border: 1px solid #e9ecef;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.order-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
  gap: 12px;
}

.order-info {
  flex: 1;
}

.order-number {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0 0 4px 0;
  color: #333;
  line-height: 1.3;
}

.order-date {
  font-size: 0.8rem;
  color: #666;
  display: block;
}

.order-status {
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  white-space: nowrap;
}

.status-pending {
  background: #fff3cd;
  color: #856404;
}

.status-confirmed {
  background: #d1ecf1;
  color: #0c5460;
}

.status-preparing {
  background: #d1ecf1;
  color: #0c5460;
}

.status-ontheway {
  background: #cce7ff;
  color: #004085;
}

.status-delivered {
  background: #d4edda;
  color: #155724;
}

.status-cancelled {
  background: #f8d7da;
  color: #721c24;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.order-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.order-item:last-child {
  border-bottom: none;
}

.item-name {
  flex: 1;
  color: #333;
  font-size: 0.9rem;
  line-height: 1.4;
}

.item-quantity {
  color: #666;
  font-size: 0.8rem;
  margin: 0 12px;
  min-width: 30px;
  text-align: center;
}

.item-price {
  font-weight: 600;
  color: #333;
  font-size: 0.9rem;
  min-width: 80px;
  text-align: right;
}

.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 2px solid #f0f0f0;
  gap: 12px;
}

.order-total {
  font-weight: 700;
  color: #333;
  font-size: 1rem;
  white-space: nowrap;
}

.order-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.view-details-btn {
  background: #28a745;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.view-details-btn:hover {
  background: #218838;
}

.cancel-order-btn {
  background: #dc3545;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
  display: flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
}

.cancel-order-btn:hover:not(:disabled) {
  background: #c82333;
}

.cancel-order-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

/* Responsive Design */
@media (max-width: 480px) {
  .orders-content {
    padding: 12px;
  }
  
  .order-card {
    padding: 16px;
  }
  
  .order-header {
    flex-direction: column;
    gap: 8px;
    align-items: stretch;
  }
  
  .order-status {
    align-self: flex-start;
  }
  
  .order-footer {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .order-actions {
    justify-content: stretch;
  }
  
  .view-details-btn,
  .cancel-order-btn {
    flex: 1;
    justify-content: center;
  }
  
  .empty-icon {
    font-size: 4rem;
  }
  
  .empty-title {
    font-size: 1.3rem;
  }
  
  .empty-description {
    font-size: 0.9rem;
  }
}

@media (max-width: 350px) {
  .order-actions {
    flex-direction: column;
  }
  
  .view-details-btn,
  .cancel-order-btn {
    width: 100%;
  }
}

/* High DPI screens */
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi) {
  .order-card {
    border-radius: 16px;
  }
  
  .view-details-btn,
  .cancel-order-btn {
    border-radius: 8px;
  }
}

/* Dark mode support */
@media (prefers-color-scheme: dark) {
  .app-container {
    background: #121212;
  }
  
  .header {
    background: #1e1e1e;
    border-bottom-color: #333;
  }
  
  .back-button {
    color: #fff;
  }
  
  .logo {
    color: #fff;
  }
  
  .order-card {
    background: #1e1e1e;
    border-color: #333;
  }
  
  .order-number,
  .item-name,
  .item-price,
  .order-total {
    color: #fff;
  }
  
  .order-date,
  .item-quantity,
  .empty-description {
    color: #ccc;
  }
  
  .empty-title {
    color: #fff;
  }
}
</style>