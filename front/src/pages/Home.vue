<template>
  <div class="home-page">
    <!-- Profile Completion Alert -->
    <ProfileAlert 
      :show="showProfileAlert" 
      :is-complete="isProfileComplete"
      @dismiss="dismissAlert"
    />

    <!-- Header -->
    <header class="header">
      <h1 class="logo">EVOS</h1>
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Menyudan qidirish"
        class="search-input"
      />
    </header>

    <!-- Category Scroll -->
    <div class="category-section">
      <div class="category-scroll">
        <div class="category-list">
          <!-- All Categories Button -->
          <button
            @click="selectCategory('all')"
            class="category-item"
            :class="{ 'category-item--active': selectedCategoryId === 'all' }"
          >
            <div class="category-icon">
              <div class="category-image category-image--all">📦</div>
            </div>
            <span class="category-name">Hammasi</span>
          </button>

          <!-- Real Categories -->
          <button
            v-for="category in categories"
            :key="category.id"
            @click="selectCategory(category.id)"
            class="category-item"
            :class="{ 'category-item--active': selectedCategoryId === category.id }"
          >
            <div class="category-icon">
              <img
                :src="sanitizeUrl(category.image_url) || '/placeholder-image.jpg'"
                :alt="category.name_uz"
                class="category-image"
              />
            </div>
            <span class="category-name">
              {{ currentLang === 'ru' ? category.name_ru : category.name_uz }}
            </span>
          </button>
        </div>
      </div>
    </div>

    <!-- Products Section -->
    <main class="products-section">
      <div v-if="loading" class="loading-container">
        <div class="spinner"></div>
      </div>

      <div v-else class="products-content">
        <div class="product-grid">
          <div
            v-for="product in filteredProducts"
            :key="product.id"
            class="product-card"
          >
            <div class="product-image-container">
              <img
                :src="sanitizeUrl(product.image_url) || '/placeholder-image.jpg'"
                :alt="product.name_uz"
                class="product-image"
              />
            </div>
            <div class="product-info">
              <h3 class="product-title">
                {{ currentLang === 'ru' ? product.name_ru : product.name_uz }}
              </h3>
              <p class="product-description">
                {{ currentLang === 'ru' ? product.description_ru : product.description_uz }}
              </p>
              <div class="price-container">
                <span v-if="product.sale_price" class="price-sale">
                  {{ formatPrice(product.sale_price) }}
                </span>
                <span
                  v-if="product.sale_price"
                  class="price-original"
                >
                  {{ formatPrice(product.price) }}
                </span>
                <span v-else class="price-regular">
                  {{ formatPrice(product.price) }}
                </span>
              </div>

              <!-- Cart Counter -->
              <div class="cart-controls">
                <button
                  v-if="cart[product.id] && cart[product.id] > 0"
                  @click="decreaseQuantity(product.id)"
                  class="cart-button cart-button--counter"
                >
                  -
                </button>
                <span v-if="cart[product.id] && cart[product.id] > 0" class="cart-quantity">
                  {{ cart[product.id] }}
                </span>
                <button
                  @click="increaseQuantity(product.id)"
                  class="cart-button cart-button--add"
                >
                  {{ cart[product.id] && cart[product.id] > 0 ? '+' : 'Savatga qo‘shish' }}
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Empty state -->
        <div v-if="filteredProducts.length === 0" class="empty-state">
          Mahsulotlar topilmadi
        </div>
      </div>
    </main>

    <!-- Bottom Navbar -->
    <BottomNav :product-item-count="productItemCount" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import ProfileAlert from '../components/ProfileAlert.vue'
import BottomNav from '../components/BottomNav.vue'
import './css/home.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Reactive state
const categories = ref([])
const products = ref([])
const selectedCategoryId = ref('all')
const loading = ref(true)
const currentLang = ref('uz')
const searchQuery = ref('')
const cart = ref({})
const route = useRoute()

// User data state
const userData = ref(null)
const showProfileAlert = ref(false)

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

// Check if user profile is complete
const isProfileComplete = computed(() => {
  if (!userData.value) return false
  
  return userData.value.name && 
         userData.value.phone && 
         userData.value.addresses && 
         userData.value.addresses.length > 0
})

// Save chat_id from URL parameters and fetch user data
const saveChatIdAndFetchUser = async () => {
  const urlParams = new URLSearchParams(window.location.search)
  const chatId = urlParams.get('chat_id')
  
  if (chatId) {
    setCookie('chat_id', chatId, 30) // Save for 30 days
    
    try {
      // Fetch user data from API
      const response = await fetch(`${API_URL}/api/users/${chatId}`)
      
      if (response.ok) {
        userData.value = await response.json()
        setCookie('user_data', JSON.stringify(userData.value), 30)
        
        // Set language based on user preference
        if (userData.value.lang) {
          currentLang.value = userData.value.lang
        }
        
        // Show profile alert if profile is incomplete
        if (!isProfileComplete.value) {
          showProfileAlert.value = true
          // Auto hide after 10 seconds
          setTimeout(() => {
            showProfileAlert.value = false
          }, 10000)
        }
      } else {
        console.error('Failed to fetch user data')
      }
    } catch (error) {
      console.error('Error fetching user data:', error)
    }
  } else {
    // Try to load user data from cookie if no chat_id in URL
    const userDataCookie = getCookie('user_data')
    if (userDataCookie) {
      try {
        userData.value = JSON.parse(userDataCookie)
        if (userData.value.lang) {
          currentLang.value = userData.value.lang
        }
      } catch (e) {
        console.error('Error parsing user data cookie:', e)
      }
    }
  }
}

// Dismiss profile alert
const dismissAlert = () => {
  showProfileAlert.value = false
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

// Save cart to cookie
const saveCart = () => {
  setCookie('cart', JSON.stringify(cart.value), 1) // Save for 1 day
}

// Computed: Filter by category + search
const filteredProducts = computed(() => {
  let list = products.value

  // Filter by category
  if (selectedCategoryId.value !== 'all') {
    list = list.filter(p => p.category_id === selectedCategoryId.value)
  }

  // Filter by search
  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase()
    list = list.filter(p =>
      p.name_uz.toLowerCase().includes(q) ||
      p.name_ru.toLowerCase().includes(q) ||
      p.description_uz.toLowerCase().includes(q) ||
      p.description_ru.toLowerCase().includes(q)
    )
  }

  return list
})

// Total items in cart
const productItemCount = computed(() => {
  return Object.values(cart.value).reduce((sum, qty) => sum + qty, 0)
})

// Watch cart changes and save to cookie
watch(cart, () => {
  saveCart()
}, { deep: true })

// Helpers
function sanitizeUrl(url) {
  return url ? url.trim().replace(/\s+$/, '') : null
}

function formatPrice(price) {
  return new Intl.NumberFormat('uz-UZ').format(price) + ' so‘m'
}

function selectCategory(id) {
  selectedCategoryId.value = id
}

function increaseQuantity(productId) {
  if (!cart.value[productId]) {
    cart.value[productId] = 0
  }
  cart.value[productId] += 1
}

function decreaseQuantity(productId) {
  if (cart.value[productId] > 1) {
    cart.value[productId] -= 1
  } else {
    delete cart.value[productId]
  }
}

// Fetch data
onMounted(async () => {
  try {
    loading.value = true
    
    // Save chat_id and fetch user data
    await saveChatIdAndFetchUser()
    
    // Load cart
    loadCart()

    const [catRes, prodRes] = await Promise.all([
      fetch(`${API_URL}/api/categories`),
      fetch(`${API_URL}/api/products`)
    ])

    if (!catRes.ok || !prodRes.ok) throw new Error('API failed')

    categories.value = await catRes.json()
    products.value = await prodRes.json()

  } catch (error) {
    console.error('Error:', error)
    alert('Ma\'lumot yuklanmadi. Internetni tekshiring.')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.home-page {
  height: 100vh;
  width: 100vw;
  display: flex;
  flex-direction: column;
  background: #fff;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  margin: 0;
  padding: 0;
  overflow: hidden;
}

/* Header */
.header {
  background: #28a745;
  color: white;
  padding: 12px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  position: relative;
  z-index: 1000;
  flex-shrink: 0;
  height: 60px;
  box-sizing: border-box;
}

.logo {
  font-size: 20px;
  font-weight: 700;
  margin: 0;
  color: white;
  white-space: nowrap;
}

.search-input {
  flex: 1;
  max-width: 400px;
  padding: 8px 12px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  background: rgba(255, 255, 255, 0.9);
  color: #333;
}

.search-input::placeholder {
  color: #666;
}

.search-input:focus {
  outline: none;
  background: white;
  box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.3);
}

/* Category Section */
.category-section {
  flex-shrink: 0;
  background: white;
  border-bottom: 1px solid #e9ecef;
  height: 100px;
}

.category-scroll {
  width: 100%;
  height: 100%;
  overflow-x: auto;
  overflow-y: hidden;
}

.category-list {
  display: flex;
  gap: 12px;
  padding: 12px 16px;
  height: 100%;
  align-items: center;
  min-width: max-content;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 8px;
  border-radius: 12px;
  transition: all 0.2s;
  min-width: 70px;
}

.category-item:hover {
  background: #f8f9fa;
}

.category-item--active {
  background: #28a745;
  color: white;
}

.category-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
  overflow: hidden;
}

.category-item--active .category-icon {
  background: rgba(255, 255, 255, 0.2);
}

.category-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 12px;
}

.category-image--all {
  font-size: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.category-name {
  font-size: 11px;
  font-weight: 500;
  text-align: center;
  line-height: 1.2;
  max-width: 70px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.category-item--active .category-name {
  color: white;
  font-weight: 600;
}

/* Products Section */
.products-section {
  flex: 1;
  position: relative;
  overflow: hidden;
}

.products-content {
  height: 100%;
  overflow-y: auto;
  padding: 0;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  padding: 16px;
  align-content: start;
}

.product-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.product-image-container {
  width: 100%;
  height: 160px;
  overflow: hidden;
}

.product-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.product-card:hover .product-image {
  transform: scale(1.05);
}

.product-info {
  padding: 12px;
}

.product-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 6px 0;
  color: #333;
  line-height: 1.3;
}

.product-description {
  font-size: 13px;
  color: #666;
  margin: 0 0 10px 0;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.price-container {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.price-regular {
  font-size: 16px;
  font-weight: 700;
  color: #28a745;
}

.price-sale {
  font-size: 16px;
  font-weight: 700;
  color: #dc3545;
}

.price-original {
  font-size: 13px;
  color: #999;
  text-decoration: line-through;
}

.cart-controls {
  display: flex;
  align-items: center;
  gap: 8px;
}

.cart-button {
  border: none;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  flex: 1;
}

.cart-button--counter {
  background: #f8f9fa;
  color: #333;
  min-width: 32px;
  flex: none;
}

.cart-button--counter:hover {
  background: #e9ecef;
}

.cart-button--add {
  background: #28a745;
  color: white;
}

.cart-button--add:hover {
  background: #218838;
}

.cart-quantity {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  min-width: 20px;
  text-align: center;
}

/* Loading */
.loading-container {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  width: 100%;
}

.spinner {
  width: 32px;
  height: 32px;
  border: 4px solid rgba(40, 167, 69, 0.3);
  border-top: 4px solid #28a745;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #666;
  font-size: 16px;
}

/* Responsive Design */
@media (max-width: 768px) {
  .home-page {
    height: 100vh;
  }

  .header {
    height: 56px;
    padding: 10px 12px;
  }

  .logo {
    font-size: 18px;
  }

  .search-input {
    font-size: 13px;
    padding: 6px 10px;
  }

  .category-section {
    height: 90px;
  }

  .category-list {
    padding: 10px 12px;
    gap: 10px;
  }

  .category-item {
    min-width: 60px;
    padding: 6px;
  }

  .category-icon {
    width: 45px;
    height: 45px;
  }

  .category-name {
    font-size: 10px;
    max-width: 60px;
  }

  .product-grid {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 12px;
    padding: 12px;
  }

  .product-image-container {
    height: 140px;
  }

  .product-info {
    padding: 10px;
  }

  .product-title {
    font-size: 15px;
  }

  .product-description {
    font-size: 12px;
  }

  .price-regular,
  .price-sale {
    font-size: 15px;
  }
}

@media (max-width: 480px) {
  .header {
    height: 52px;
    padding: 8px 12px;
  }

  .logo {
    font-size: 16px;
  }

  .category-section {
    height: 85px;
  }

  .category-list {
    padding: 8px 12px;
  }

  .category-icon {
    width: 40px;
    height: 40px;
  }

  .product-grid {
    grid-template-columns: 1fr;
    gap: 10px;
    padding: 10px;
  }

  .product-image-container {
    height: 160px;
  }
}

/* Scrollbar Styling */
.products-content::-webkit-scrollbar {
  width: 6px;
}

.products-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.products-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.products-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.category-scroll::-webkit-scrollbar {
  height: 4px;
}

.category-scroll::-webkit-scrollbar-track {
  background: #f1f1f1;
}

.category-scroll::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 2px;
}

.category-scroll::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>

<style>
/* Global styles for full screen */
body, html {
  margin: 0;
  padding: 0;
  overflow: hidden;
  height: 100%;
  width: 100%;
}

#app {
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}
</style>