<template>
  <div class="app-container">
    <!-- Header -->
    <header class="header">
      <button @click="$router.back()" class="back-button">
        <span class="back-icon">←</span>
      </button>
      <h1 class="logo">Savat</h1>
      <div class="header-placeholder"></div>
    </header>

    <!-- Loading State -->
    <div v-if="loading" class="loading-container">
      <div class="spinner"></div>
    </div>

    <!-- Empty Cart -->
    <div v-else-if="cartItems.length === 0" class="empty-cart">
      <div class="empty-icon">🛒</div>
      <h2 class="empty-title">Savat bo'sh</h2>
      <p class="empty-description">Siz hali mahsulot qo'shmagansiz</p>
      <button @click="$router.push('/')" class="continue-shopping-btn">
        Xarid qilishni davom etish
      </button>
    </div>

    <!-- Cart Content -->
    <div v-else class="cart-content">
      <!-- Cart Items -->
      <div class="cart-section">
        <h3 class="section-title">Mahsulotlar ({{ cartItems.length }})</h3>
        <div class="cart-items">
          <div
            v-for="item in cartItems"
            :key="item.id"
            class="cart-item"
          >
            <div class="item-image">
              <img
                :src="sanitizeUrl(item.image_url) || '/placeholder-image.jpg'"
                :alt="item.name_uz"
                class="product-img"
              />
            </div>
            <div class="item-details">
              <h4 class="item-name">
                {{ currentLang === 'ru' ? item.name_ru : item.name_uz }}
              </h4>
              <p class="item-desc">
                {{ currentLang === 'ru' ? item.description_ru : item.description_uz }}
              </p>
              <div class="item-price">
                <span v-if="item.sale_price" class="sale-price">
                  {{ formatPrice(item.sale_price * item.quantity) }}
                </span>
                <span v-else class="regular-price">
                  {{ formatPrice(item.price * item.quantity) }}
                </span>
                <span v-if="item.sale_price" class="original-price">
                  {{ formatPrice(item.price * item.quantity) }}
                </span>
              </div>
            </div>
            <div class="item-controls">
              <div class="quantity-controls">
                <button
                  @click="decreaseQuantity(item.id)"
                  class="quantity-btn quantity-btn--decrease"
                  :disabled="item.quantity <= 1"
                >
                  -
                </button>
                <span class="quantity">{{ item.quantity }}</span>
                <button
                  @click="increaseQuantity(item.id)"
                  class="quantity-btn quantity-btn--increase"
                >
                  +
                </button>
              </div>
              <button
                @click="removeFromCart(item.id)"
                class="remove-btn"
              >
                🗑️
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Delivery Address -->
      <div class="cart-section">
        <div class="section-header">
          <h3 class="section-title">Yetkazib berish manzili</h3>
          <button @click="selectAddress" class="change-address-btn">
            {{ selectedAddress ? "O'zgartirish" : "Tanlash" }}
          </button>
        </div>
        
        <div v-if="selectedAddress" class="selected-address">
          <div class="address-info">
            <h4 class="address-name">{{ selectedAddress.name }}</h4>
            <p class="address-text">{{ selectedAddress.address }}</p>
            <p class="address-phone">{{ selectedAddress.phone }}</p>
          </div>
        </div>
        <div v-else class="no-address">
          <p class="no-address-text">Manzil tanlanmagan</p>
        </div>
      </div>

      <!-- Order Summary -->
      <div class="cart-section">
        <h3 class="section-title">Buyurtma hisobi</h3>
        <div class="order-summary">
          <div class="summary-row">
            <span>Mahsulotlar:</span>
            <span>{{ formatPrice(subtotal) }}</span>
          </div>
          <div class="summary-row">
            <span>Yetkazib berish:</span>
            <span>{{ formatPrice(deliveryFee) }}</span>
          </div>
          <div v-if="totalDiscount > 0" class="summary-row discount">
            <span>Chegirma:</span>
            <span>-{{ formatPrice(totalDiscount) }}</span>
          </div>
          <div class="summary-row total">
            <span>Jami:</span>
            <span>{{ formatPrice(totalAmount) }}</span>
          </div>
        </div>
      </div>

      <!-- Payment Method -->
      <div class="cart-section">
        <h3 class="section-title">To'lov usuli</h3>
        <div class="payment-methods">
          <label class="payment-method">
            <input
              v-model="paymentMethod"
              type="radio"
              value="cash"
              class="payment-radio"
            />
            <span class="payment-label">
              <span class="payment-icon">💵</span>
              Naqd pul
            </span>
          </label>
          <label class="payment-method">
            <input
              v-model="paymentMethod"
              type="radio"
              value="card"
              class="payment-radio"
            />
            <span class="payment-label">
              <span class="payment-icon">💳</span>
              Karta orqali
            </span>
          </label>
        </div>
      </div>

      <!-- Order Notes -->
      <div class="cart-section">
        <h3 class="section-title">Qo'shimcha eslatma</h3>
        <textarea
          v-model="orderNotes"
          class="notes-textarea"
          placeholder="Buyurtmangiz uchun qo'shimcha eslatmalar..."
          rows="3"
        ></textarea>
      </div>

      <!-- Action Buttons -->
      <div class="action-buttons">
        <button
          @click="createOrder"
          class="order-button"
          :disabled="!canPlaceOrder"
        >
          <span v-if="creatingOrder" class="button-spinner"></span>
          {{ creatingOrder ? 'Buyurtma berilmoqda...' : `Buyurtma berish - ${formatPrice(totalAmount)}` }}
        </button>
      </div>
    </div>

    <!-- Address Selection Modal -->
    <div v-if="showAddressModal" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3 class="modal-title">Manzilni tanlang</h3>
          <button @click="showAddressModal = false" class="modal-close">×</button>
        </div>
        <div class="modal-body">
          <div v-if="userAddresses.length > 0" class="addresses-list">
            <div
              v-for="address in userAddresses"
              :key="address.id"
              class="address-option"
              :class="{ 'address-option--selected': selectedAddress?.id === address.id }"
              @click="selectAddressOption(address)"
            >
              <div class="address-option-content">
                <h4 class="address-option-name">{{ address.name }}</h4>
                <p class="address-option-text">{{ address.address }}</p>
                <p class="address-option-phone">{{ address.phone }}</p>
                <span v-if="address.is_default" class="default-badge">Asosiy</span>
              </div>
            </div>
          </div>
          <div v-else class="no-addresses">
            <p>Hech qanday manzil topilmadi</p>
            <button @click="addNewAddress" class="add-address-btn">
              Yangi manzil qo'shish
            </button>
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
const loading = ref(false)
const creatingOrder = ref(false)
const showAddressModal = ref(false)
const cart = ref({})
const products = ref([])
const userData = ref(null)
const currentLang = ref('uz')

// Order data
const selectedAddress = ref(null)
const paymentMethod = ref('cash')
const orderNotes = ref('')

// Cookie management
const getCookie = (name) => {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(';').shift()
  return null
}

const setCookie = (name, value, days = 7) => {
  const date = new Date()
  date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000))
  document.cookie = `${name}=${value}; expires=${date.toUTCString()}; path=/`
}

// Helper functions
function sanitizeUrl(url) {
  return url ? url.trim().replace(/\s+$/, '') : null
}

function formatPrice(price) {
  return new Intl.NumberFormat('uz-UZ').format(price) + ' soʻm'
}

// Load user data
const loadUserData = () => {
  const userDataCookie = getCookie('user_data')
  if (userDataCookie) {
    try {
      userData.value = JSON.parse(userDataCookie)
      currentLang.value = userData.value.lang || 'uz'
      if (userData.value.addresses && userData.value.addresses.length > 0) {
        const defaultAddress = userData.value.addresses.find(addr => addr.is_default)
        selectedAddress.value = defaultAddress || userData.value.addresses[0]
      }
    } catch (e) {
      console.error('Error parsing user data cookie:', e)
    }
  }
}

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

// Load products
const loadProducts = async () => {
  try {
    const response = await fetch(`${API_URL}/api/products`)
    if (response.ok) {
      products.value = await response.json()
    } else {
      throw new Error('Failed to load products')
    }
  } catch (error) {
    console.error('Error loading products:', error)
    alert('Mahsulotlarni yuklashda xatolik yuz berdi')
  }
}

// Computed properties
const cartItems = computed(() => {
  return Object.keys(cart.value)
    .map(productId => {
      const product = products.value.find(p => p.id === parseInt(productId))
      if (product) {
        return {
          ...product,
          quantity: cart.value[productId]
        }
      }
      return null
    })
    .filter(item => item !== null)
})

const productItemCount = computed(() => {
  return Object.values(cart.value).reduce((sum, qty) => sum + qty, 0)
})

const subtotal = computed(() => {
  return cartItems.value.reduce((total, item) => {
    const price = item.sale_price || item.price
    return total + (price * item.quantity)
  }, 0)
})

const totalDiscount = computed(() => {
  return cartItems.value.reduce((total, item) => {
    if (item.sale_price) {
      return total + ((item.price - item.sale_price) * item.quantity)
    }
    return total
  }, 0)
})

const deliveryFee = computed(() => {
  return subtotal.value >= 100000 ? 0 : 15000
})

const totalAmount = computed(() => {
  return subtotal.value + deliveryFee.value
})

const userAddresses = computed(() => {
  return userData.value?.addresses || []
})

const canPlaceOrder = computed(() => {
  return cartItems.value.length > 0 && selectedAddress.value !== null
})

// Cart actions
const increaseQuantity = (productId) => {
  if (!cart.value[productId]) {
    cart.value[productId] = 0
  }
  cart.value[productId] += 1
  saveCart()
}

const decreaseQuantity = (productId) => {
  if (cart.value[productId] > 1) {
    cart.value[productId] -= 1
    saveCart()
  }
}

const removeFromCart = (productId) => {
  delete cart.value[productId]
  saveCart()
}

const saveCart = () => {
  setCookie('cart', JSON.stringify(cart.value), 1)
}

// Address selection
const selectAddress = () => {
  showAddressModal.value = true
}

const selectAddressOption = (address) => {
  selectedAddress.value = address
  showAddressModal.value = false
}

const addNewAddress = () => {
  showAddressModal.value = false
  router.push('/profile/address/new')
}

// Create order
const createOrder = async () => {
  if (!canPlaceOrder.value) return

  creatingOrder.value = true

  try {
    const orderData = {
      telegram_id: userData.value.telegram_id,
      items: cartItems.value.map(item => ({
        product_id: item.id,
        quantity: item.quantity,
        options: {} // Assuming no options are used in the frontend
      })),
      delivery_type: 'delivery', // Default as per OrderCreate model
      address: selectedAddress.value.address,
      phone: selectedAddress.value.phone,
      payment_type: paymentMethod.value,
      comment: orderNotes.value || null,
      delivery_fee: deliveryFee.value,
      discount: totalDiscount.value,
      branch_id: null // Set to null as it's optional and not provided in the frontend
    }

    const response = await fetch(`${API_URL}/api/orders`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(orderData)
    })

    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Buyurtma yaratishda xatolik yuz berdi')
    }

    const order = await response.json()

    // Clear cart after successful order
    cart.value = {}
    saveCart()

    // Show success message and redirect
    alert(`Buyurtmangiz qabul qilindi! Buyurtma raqami: #${order.id}`)
    router.push('/orders')

  } catch (error) {
    console.error('Error creating order:', error)
    alert(`Buyurtma berishda xatolik yuz berdi: ${error.message}`)
  } finally {
    creatingOrder.value = false
  }
}

// Lifecycle
onMounted(async () => {
  loading.value = true
  await loadProducts()
  loadUserData()
  loadCart()
  loading.value = false
})
</script>

<style scoped>
/* Reset default margins for body to ensure fullscreen */
body {
  margin: 0;
  padding: 0;
}

.app-container {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #f5f5f5;
  box-sizing: border-box;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* Header */
.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background-color: #28a745;
  color: white;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  z-index: 1000;
}

.back-button {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  width: 44px;
  height: 44px;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.4rem;
  transition: background-color 0.2s ease, transform 0.2s ease;
}

.back-button:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.05);
}

.logo {
  font-weight: 700;
  font-size: 1.3rem;
  margin: 0;
  flex: 1;
  text-align: center;
  letter-spacing: 0.5px;
}

.header-placeholder {
  width: 44px;
}

/* Loading Container */
.loading-container {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.95);
  z-index: 1100;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #28a745;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Empty Cart */
.empty-cart {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  text-align: center;
  background: #fff;
  margin: 60px 0;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.empty-icon {
  font-size: 5rem;
  margin-bottom: 20px;
  opacity: 0.6;
  color: #666;
}

.empty-title {
  font-size: 1.6rem;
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

.continue-shopping-btn {
  background: #28a745;
  color: white;
  border: none;
  padding: 14px 32px;
  border-radius: 10px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.2s ease;
}

.continue-shopping-btn:hover {
  background: #218838;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* Cart Content */
.cart-content {
  margin-top: 60px;
  margin-bottom: 60px;
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  width: 100%;
  max-width: 600px;
  margin-left: auto;
  margin-right: auto;
  -webkit-overflow-scrolling: touch;
  background: #f5f5f5;
}

.cart-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.1);
  transition: box-shadow 0.2s ease;
}

.cart-section:hover {
  box-shadow: 0 5px 16px rgba(0, 0, 0, 0.15);
}

.section-title {
  font-size: 1.2rem;
  font-weight: 700;
  margin: 0 0 20px 0;
  color: #222;
  letter-spacing: 0.3px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.change-address-btn {
  background: #28a745;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.change-address-btn:hover {
  background: #218838;
  transform: translateY(-1px);
}

/* Cart Items */
.cart-items {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.cart-item {
  display: flex;
  gap: 16px;
  padding: 20px;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  background: #fff;
  transition: all 0.2s ease;
}

.cart-item:hover {
  border-color: #28a745;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
}

.item-image {
  flex-shrink: 0;
}

.product-img {
  width: 90px;
  height: 90px;
  border-radius: 10px;
  object-fit: cover;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

.item-details {
  flex: 1;
  min-width: 0;
}

.item-name {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0 0 6px 0;
  color: #222;
}

.item-desc {
  font-size: 0.85rem;
  color: #555;
  margin: 0 0 10px 0;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-price {
  display: flex;
  align-items: center;
  gap: 10px;
}

.sale-price {
  font-weight: 700;
  color: #dc3545;
  font-size: 1rem;
}

.regular-price {
  font-weight: 700;
  color: #222;
  font-size: 1rem;
}

.original-price {
  text-decoration: line-through;
  color: #777;
  font-size: 0.85rem;
}

.item-controls {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 10px;
}

.quantity-controls {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 6px;
}

.quantity-btn {
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  font-weight: 700;
  transition: all 0.2s ease;
}

.quantity-btn--increase {
  background: #28a745;
  color: white;
}

.quantity-btn--increase:hover {
  background: #218838;
  transform: scale(1.05);
}

.quantity-btn--decrease {
  background: #dc3545;
  color: white;
}

.quantity-btn--decrease:hover:not(:disabled) {
  background: #c82333;
  transform: scale(1.05);
}

.quantity-btn:disabled {
  background: #e4606d;
  cursor: not-allowed;
  opacity: 0.7;
}

.quantity {
  font-weight: 600;
  min-width: 24px;
  text-align: center;
  font-size: 1rem;
  color: #222;
}

.remove-btn {
  background: #dc3545;
  color: white;
  border: none;
  width: 36px;
  height: 36px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  transition: all 0.2s ease;
}

.remove-btn:hover {
  background: #c82333;
  transform: scale(1.05);
}

/* Address Section */
.selected-address {
  background: #f8fff9;
  border: 1px solid #28a745;
  border-radius: 10px;
  padding: 20px;
}

.address-info h4 {
  margin: 0 0 10px 0;
  color: #222;
  font-size: 1.1rem;
}

.address-text {
  margin: 0 0 6px 0;
  color: #555;
  font-size: 0.95rem;
}

.address-phone {
  margin: 0;
  color: #777;
  font-size: 0.9rem;
}

.no-address {
  background: #f8f9fa;
  border: 1px dashed #ddd;
  border-radius: 10px;
  padding: 20px;
  text-align: center;
}

.no-address-text {
  margin: 0;
  color: #666;
  font-size: 0.95rem;
}

/* Order Summary */
.order-summary {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  font-size: 0.95rem;
  color: #333;
}

.summary-row:not(:last-child) {
  border-bottom: 1px solid #f0f0f0;
}

.summary-row.discount {
  color: #dc3545;
}

.summary-row.total {
  font-weight: 700;
  font-size: 1.2rem;
  color: #222;
  border-top: 2px solid #28a745;
  padding-top: 12px;
  margin-top: 8px;
}

/* Payment Methods */
.payment-methods {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.payment-method {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  padding: 14px;
  border: 2px solid #e9ecef;
  border-radius: 10px;
  transition: all 0.2s ease;
}

.payment-method:hover {
  border-color: #28a745;
  background: #f8fff9;
}

.payment-radio {
  margin: 0;
  accent-color: #28a745;
}

.payment-label {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 500;
  font-size: 0.95rem;
  color: #222;
}

.payment-icon {
  font-size: 1.3rem;
}

.payment-radio:checked + .payment-label {
  color: #28a745;
}

/* Notes Textarea */
.notes-textarea {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #ddd;
  border-radius: 10px;
  font-family: inherit;
  font-size: 0.95rem;
  color: #222;
  background: #fff;
  resize: vertical;
  transition: all 0.2s ease;
  line-height: 1.5;
}

.notes-textarea:focus {
  outline: none;
  border-color: #28a745;
  box-shadow: 0 0 0 3px rgba(40, 167, 69, 0.15);
}

.notes-textarea::placeholder {
  color: #888;
}

/* Action Buttons */
.action-buttons {
  padding: 20px;
  max-width: 600px;
  margin: 0 auto;
}

.order-button {
  width: 100%;
  background: #28a745;
  color: white;
  border: none;
  padding: 16px;
  border-radius: 10px;
  font-weight: 700;
  font-size: 1.1rem;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
}

.order-button:hover:not(:disabled) {
  background: #218838;
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.15);
}

.order-button:disabled {
  background: #6c757d;
  cursor: not-allowed;
  box-shadow: none;
}

.button-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid transparent;
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1200;
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 100%;
  max-width: 400px;
  max-height: 85vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.2);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e9ecef;
  background: #f8f9fa;
}

.modal-title {
  margin: 0;
  font-size: 1.2rem;
  font-weight: 700;
  color: #222;
}

.modal-close {
  background: none;
  border: none;
  font-size: 1.6rem;
  cursor: pointer;
  color: #666;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.modal-close:hover {
  background: #e9ecef;
  color: #222;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  -webkit-overflow-scrolling: touch;
}

.addresses-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.address-option {
  border: 2px solid #e9ecef;
  border-radius: 10px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.address-option:hover {
  border-color: #28a745;
  background: #f8fff9;
}

.address-option--selected {
  border-color: #28a745;
  background: #f8fff9;
}

.address-option-content h4 {
  margin: 0 0 10px 0;
  color: #222;
  font-size: 1.1rem;
}

.address-option-text {
  margin: 0 0 6px 0;
  color: #555;
  font-size: 0.95rem;
}

.address-option-phone {
  margin: 0 0 8px 0;
  color: #777;
  font-size: 0.9rem;
}

.default-badge {
  background: #28a745;
  color: white;
  padding: 4px 10px;
  border-radius: 10px;
  font-size: 0.8rem;
  font-weight: 600;
}

.no-addresses {
  text-align: center;
  padding: 40px 20px;
}

.add-address-btn {
  background: #28a745;
  color: white;
  border: none;
  padding: 14px 28px;
  border-radius: 10px;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  margin-top: 20px;
  transition: all 0.2s ease;
}

.add-address-btn:hover {
  background: #218838;
  transform: translateY(-2px);
}

/* Bottom Navbar */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: #fff;
  box-shadow: 0 -3px 10px rgba(0, 0, 0, 0.1);
  height: 60px;
}

/* Responsive Design */
@media (max-width: 768px) {
  .header {
    padding: 10px 12px;
  }

  .logo {
    font-size: 1.2rem;
  }

  .back-button,
  .header-placeholder {
    width: 40px;
    height: 40px;
  }

  .cart-content {
    margin-top: 56px;
    padding: 16px;
    max-width: 100%;
  }

  .cart-section {
    padding: 20px;
    margin-bottom: 16px;
  }

  .action-buttons {
    padding: 16px;
  }

  .modal-content {
    max-width: 90%;
  }
}

@media (max-width: 480px) {
  .header {
    padding: 8px 10px;
  }

  .logo {
    font-size: 1.1rem;
  }

  .back-button,
  .header-placeholder {
    width: 36px;
    height: 36px;
    font-size: 1.2rem;
  }

  .cart-content {
    margin-top: 52px;
    padding: 12px;
  }

  .cart-item {
    flex-direction: column;
    text-align: center;
    padding: 16px;
  }

  .item-image {
    margin: 0 auto;
  }

  .product-img {
    width: 70px;
    height: 70px;
    border-radius: 8px;
  }

  .item-controls {
    flex-direction: row;
    justify-content: center;
    align-items: center;
    gap: 12px;
  }

  .quantity-btn {
    width: 32px;
    height: 32px;
    font-size: 1.1rem;
  }

  .quantity {
    min-width: 20px;
    font-size: 0.9rem;
  }

  .remove-btn {
    width: 32px;
    height: 32px;
    font-size: 1.1rem;
  }

  .cart-section {
    padding: 16px;
    margin-bottom: 12px;
  }

  .section-title {
    font-size: 1.1rem;
  }

  .action-buttons {
    padding: 12px;
  }

  .order-button {
    padding: 14px;
    font-size: 1rem;
  }

  .notes-textarea {
    padding: 12px 14px;
    font-size: 0.9rem;
  }

  .modal-content {
    margin: 10px;
    max-height: 85vh;
  }

  .modal-header {
    padding: 16px;
  }

  .modal-body {
    padding: 16px;
  }

  .address-option {
    padding: 16px;
  }

  .empty-cart {
    margin: 52px 0;
    padding: 30px 15px;
  }

  .empty-icon {
    font-size: 4rem;
  }

  .empty-title {
    font-size: 1.4rem;
  }

  .empty-description {
    font-size: 0.9rem;
  }

  .continue-shopping-btn {
    padding: 12px 24px;
    font-size: 0.9rem;
  }
}
</style>