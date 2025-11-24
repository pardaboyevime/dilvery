<template>
  <!-- Template remains unchanged -->
  <div class="app-container">
    <!-- Header -->
    <header class="header">
      <button @click="$router.back()" class="back-button">
        <span class="back-icon">←</span>
      </button>
      <h1 class="logo">Profilim</h1>
      <div class="header-placeholder"></div>
    </header>

    <!-- Loading State -->
    <div v-if="loading" class="loading-container">
      <div class="spinner"></div>
    </div>

    <!-- Profile Content -->
    <div v-else class="profile-content">
      <!-- User Info Section -->
      <div class="profile-section">
        <div class="user-card">
          <div class="user-avatar">
            <span class="avatar-text">{{ getInitials(userData?.name) }}</span>
          </div>
          <div class="user-info">
            <h2 class="user-name">{{ userData?.name || 'Ism kiritilmagan' }}</h2>
            <p class="user-detail">
              <span class="detail-icon">📱</span>
              {{ userData?.phone || 'Telefon raqam kiritilmagan' }}
            </p>
            <p class="user-detail">
              <span class="detail-icon">🆔</span>
              Telegram ID: {{ userData?.telegram_id }}
            </p>
          </div>
          <button @click="editProfile" class="edit-profile-button">
            <span class="edit-icon">✏️</span>
          </button>
        </div>
      </div>

      <!-- Quick Actions -->
      <div class="quick-actions">
        <button @click="editProfile" class="action-button">
          <div class="action-icon">
            <span>👤</span>
          </div>
          <span class="action-text">Profilni tahrirlash</span>
        </button>
        
        <button @click="addAddress" class="action-button">
          <div class="action-icon">
            <span>🏠</span>
          </div>
          <span class="action-text">Manzil qo'shish</span>
        </button>
      </div>

      <!-- Addresses Section -->
      <div class="profile-section">
        <div class="section-header">
          <h3 class="section-title">Mening manzillarim</h3>
          <span class="section-count">{{ userData?.addresses?.length || 0 }}</span>
        </div>

        <div v-if="userData?.addresses && userData.addresses.length > 0" class="addresses-list">
          <div
            v-for="address in userData.addresses"
            :key="address.id"
            class="address-card"
            :class="{ 'address-card--default': address.is_default }"
          >
            <div class="address-main">
              <div class="address-header">
                <h4 class="address-name">{{ address.name }}</h4>
                <span v-if="address.is_default" class="default-badge">Asosiy</span>
              </div>
              <div class="address-details">
                <p class="address-text">
                  <span class="detail-icon">📍</span>
                  {{ address.address }}
                </p>
                <p class="address-phone">
                  <span class="detail-icon">📞</span>
                  {{ address.phone }}
                </p>
                <div class="location-info">
                  <span class="location-coordinates">
                    🌐 {{ address.lat?.toFixed(4) }}, {{ address.lon?.toFixed(4) }}
                  </span>
                  <span v-if="address.nearest_branch" class="nearest-branch-info">
                    🏪 {{ address.nearest_branch.distance?.toFixed(1) }} km uzoqlikda
                  </span>
                </div>
              </div>
            </div>
            <div class="address-actions">
              <button 
                v-if="!address.is_default"
                @click="setDefaultAddress(address.id)" 
                class="address-action-btn address-action-btn--primary"
              >
                Asosiy qilish
              </button>
              <button @click="editAddress(address)" class="address-action-btn address-action-btn--primary">
                Tahrirlash
              </button>
              <button @click="deleteAddress(address.id)" class="address-action-btn address-action-btn--delete">
                O'chirish
              </button>
            </div>
          </div>
        </div>

        <div v-else class="empty-state">
          <div class="empty-icon">🏠</div>
          <h4 class="empty-title">Manzillar yo'q</h4>
          <p class="empty-description">Birinchi manzilingizni qo'shing</p>
          <button @click="addAddress" class="empty-action-button">
            Manzil qo'shish
          </button>
        </div>
      </div>

      <!-- Settings Section -->
      <div class="profile-section">
        <div class="section-header">
          <h3 class="section-title">Sozlamalar</h3>
        </div>
        <div class="settings-list">
          <div class="setting-item">
            <div class="setting-label">
              <span class="setting-icon">🌐</span>
              Til
            </div>
            <select v-model="selectedLanguage" @change="updateLanguage" class="language-select">
              <option value="uz">O'zbekcha</option>
              <option value="ru">Русский</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Actions Section -->
      <div class="profile-section">
        <div class="section-header">
          <h3 class="section-title">Boshqa amallar</h3>
        </div>
        <div class="actions-list">
          <button @click="clearCart" class="action-btn action-btn--danger">
            <span class="action-btn-icon">🗑️</span>
            Savatni tozalash
          </button>
          <button @click="logout" class="action-btn action-btn--danger">
            <span class="action-btn-icon">🚪</span>
            Profildan chiqish
          </button>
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
const userData = ref(null)
const selectedLanguage = ref('uz')
const cart = ref({})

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

const deleteCookie = (name) => {
  document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/`
}

// Helper function to get initials
const getInitials = (name) => {
  if (!name) return 'U'
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
}

// Load user data
const loadUserData = () => {
  const userDataCookie = getCookie('user_data')
  if (userDataCookie) {
    try {
      userData.value = JSON.parse(userDataCookie)
      selectedLanguage.value = userData.value.lang || 'uz'
    } catch (e) {
      console.error('Error parsing user data cookie:', e)
    }
  }
  loading.value = false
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

// Computed properties
const productItemCount = computed(() => {
  return Object.values(cart.value).reduce((sum, qty) => sum + qty, 0)
})

// Methods
const editProfile = () => {
  router.push('/profile/edit')
}

const addAddress = () => {
  router.push('/profile/address/new')
}

const editAddress = (address) => {
  router.push(`/profile/address/edit/${address.id}`)
}

const setDefaultAddress = async (addressId) => {
  if (!userData.value?.addresses) return

  const updatedAddresses = userData.value.addresses.map(addr => ({
    ...addr,
    is_default: addr.id === addressId
  }))

  try {
    const telegram_id = parseInt(userData.value.telegram_id)
    const requestData = {
      name: userData.value.name || null,
      phone: userData.value.phone || null,
      lang: userData.value.lang || 'uz',
      addresses: updatedAddresses,
      default_address_index: updatedAddresses.findIndex(addr => addr.id === addressId) + 1
    }

    const response = await fetch(`${API_URL}/api/users/update/${telegram_id}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestData)
    })

    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Manzilni asosiy qilishda xatolik yuz berdi')
    }

    const updatedUser = await response.json()
    console.log('Set default address response:', updatedUser) // Debugging
    userData.value = updatedUser
    setCookie('user_data', JSON.stringify(updatedUser), 30)
    alert('Manzil asosiy qilib belgilandi!')
  } catch (error) {
    console.error('Error setting default address:', error)
    alert(`Xatolik: ${error.message}`)
  }
}

const deleteAddress = async (addressId) => {
  if (!confirm("Bu manzilni o'chirishni istaysizmi?")) return

  try {
    const updatedAddresses = userData.value.addresses.filter(
      addr => parseInt(addr.id) !== parseInt(addressId)
    )

    const telegram_id = parseInt(userData.value.telegram_id)
    const requestData = {
      name: userData.value.name || null,
      phone: userData.value.phone || null,
      lang: userData.value.lang || 'uz',
      addresses: updatedAddresses,
      default_address_index: updatedAddresses.findIndex(addr => addr.is_default) + 1 || 1
    }

    console.log('Deleting address with ID:', addressId) // Debugging
    console.log('Request data:', requestData) // Debugging

    const response = await fetch(`${API_URL}/api/users/update/${telegram_id}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestData)
    })

    if (!response.ok) {
      const errorData = await response.json()
      console.error('API error response:', errorData) // Debugging
      throw new Error(errorData.detail || 'Manzilni o\'chirishda xatolik yuz berdi')
    }

    const updatedUser = await response.json()
    console.log('Delete address response:', updatedUser) // Debugging

    // Verify the address was removed
    if (updatedUser.addresses.some(addr => parseInt(addr.id) === parseInt(addressId))) {
      throw new Error('Manzil serverdan o\'chirilmadi')
    }

    userData.value = updatedUser
    setCookie('user_data', JSON.stringify(updatedUser), 30)
    alert('Manzil muvaffaqiyatli o\'chirildi!')
  } catch (error) {
    console.error('Error deleting address:', error)
    alert(`Xatolik: ${error.message}`)
    return // Prevent further execution
  }
}

const updateLanguage = async () => {
  if (!userData.value) return

  try {
    const telegram_id = parseInt(userData.value.telegram_id)
    const requestData = {
      name: userData.value.name || null,
      phone: userData.value.phone || null,
      lang: selectedLanguage.value,
      addresses: userData.value.addresses || [],
      default_address_index: userData.value.addresses?.findIndex(addr => addr.is_default) + 1 || 1
    }

    const response = await fetch(`${API_URL}/api/users/update/${telegram_id}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestData)
    })

    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || 'Tilni o\'zgartirishda xatolik yuz berdi')
    }

    const updatedUser = await response.json()
    userData.value = updatedUser
    setCookie('user_data', JSON.stringify(updatedUser), 30)
  } catch (error) {
    console.error('Error updating language:', error)
    alert(`Xatolik: ${error.message}`)
  }
}

const clearCart = () => {
  if (confirm('Savatni tozalashni istaysizmi?')) {
    cart.value = {}
    deleteCookie('cart')
    alert('Savat tozalandi!')
  }
}

const logout = () => {
  if (confirm('Profildan chiqishni istaysizmi?')) {
    deleteCookie('user_data')
    deleteCookie('chat_id')
    deleteCookie('cart')
    router.push('/')
  }
}

// Lifecycle
onMounted(() => {
  loadUserData()
  loadCart()
})
</script>

<style scoped>
/* Styles remain unchanged as the issue is in the JavaScript logic */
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

/* Profile Content */
.profile-content {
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

/* Profile Section */
.profile-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.1);
  transition: box-shadow 0.2s ease;
}

.profile-section:hover {
  box-shadow: 0 5px 16px rgba(0, 0, 0, 0.15);
}

/* User Card */
.user-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-avatar {
  width: 80px;
  height: 80px;
  border-radius: 16px;
  background: linear-gradient(135deg, #28a745, #20c997);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.8rem;
  font-weight: 700;
  color: white;
  flex-shrink: 0;
}

.user-info {
  flex: 1;
}

.user-name {
  font-size: 1.4rem;
  font-weight: 700;
  margin: 0 0 8px 0;
  color: #222;
}

.user-detail {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.95rem;
  color: #555;
  margin: 6px 0;
}

.detail-icon {
  font-size: 1.1rem;
  opacity: 0.7;
}

.edit-profile-button {
  background: #f8f9fa;
  border: none;
  width: 44px;
  height: 44px;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.edit-profile-button:hover {
  background: #e9ecef;
  transform: scale(1.05);
}

/* Quick Actions */
.quick-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}

.action-button {
  background: white;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.action-button:hover {
  border-color: #28a745;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.action-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  background: #f8fff9;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.6rem;
}

.action-text {
  font-weight: 600;
  color: #222;
  font-size: 0.95rem;
  text-align: center;
}

/* Section Header */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-title {
  font-size: 1.2rem;
  font-weight: 700;
  margin: 0;
  color: #222;
  letter-spacing: 0.3px;
}

.section-count {
  background: #28a745;
  color: white;
  padding: 6px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
}

/* Addresses List */
.addresses-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.address-card {
  border: 1px solid #e9ecef;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.2s ease;
  background: white;
}

.address-card--default {
  border-color: #28a745;
  background: #f8fff9;
}

.address-card:hover {
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
}

.address-main {
  margin-bottom: 16px;
}

.address-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.address-name {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0;
  color: #222;
}

.default-badge {
  background: #28a745;
  color: white;
  padding: 4px 10px;
  border-radius: 10px;
  font-size: 0.8rem;
  font-weight: 600;
}

.address-details {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.address-text,
.address-phone {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin: 0;
  color: #555;
  font-size: 0.95rem;
  line-height: 1.5;
}

.location-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid #f0f0f0;
}

.location-coordinates,
.nearest-branch-info {
  font-size: 0.85rem;
  color: #777;
  display: flex;
  align-items: center;
  gap: 6px;
}

.nearest-branch-info {
  color: #28a745;
  font-weight: 500;
}

.address-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.address-action-btn {
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 600;
  transition: all 0.2s ease;
  flex: 1;
  min-width: 100px;
}

.address-action-btn--primary {
  background: #28a745;
  color: white;
}

.address-action-btn--primary:hover {
  background: #218838;
  transform: translateY(-1px);
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}

.address-action-btn--delete {
  background: #dc3545;
  color: white;
}

.address-action-btn--delete:hover {
  background: #c82333;
  transform: translateY(-1px);
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}

/* Empty State */
.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  text-align: center;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  min-height: calc(100vh - 120px); /* Header + BottomNav */
}

.empty-icon {
  font-size: 5rem;
  margin-bottom: 20px;
  opacity: 0.6;
  color: #666;
}

.empty-title {
  font-size: 1.4rem;
  font-weight: 700;
  color: #222;
  margin: 0 0 12px 0;
}

.empty-description {
  color: #666;
  margin: 0 0 20px 0;
  font-size: 0.95rem;
  line-height: 1.5;
}

.empty-action-button {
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

.empty-action-button:hover {
  background: #218838;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* Settings */
.settings-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 0;
}

.setting-item:not(:last-child) {
  border-bottom: 1px solid #f0f0f0;
}

.setting-label {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 500;
  color: #222;
  font-size: 0.95rem;
}

.setting-icon {
  font-size: 1.2rem;
}

.language-select {
  padding: 10px 14px;
  border: 1px solid #ddd;
  border-radius: 10px;
  background: white;
  cursor: pointer;
  font-size: 0.95rem;
  color: #222;
  transition: all 0.2s ease;
}

.language-select:focus {
  outline: none;
  border-color: #28a745;
  box-shadow: 0 0 0 3px rgba(40, 167, 69, 0.15);
}

/* Actions List */
.actions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.action-btn {
  padding: 14px 20px;
  border: none;
  background: white;
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 600;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.action-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.action-btn--danger {
  background: #dc3545;
  color: white;
}

.action-btn--danger:hover {
  background: #c82333;
}

.action-btn-icon {
  font-size: 1.2rem;
}

/* Bottom Navbar */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  background: white;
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

  .profile-content {
    margin-top: 56px;
    padding: 16px;
    max-width: 100%;
  }

  .profile-section {
    padding: 20px;
    margin-bottom: 16px;
  }

  .user-avatar {
    width: 70px;
    height: 70px;
    font-size: 1.6rem;
  }

  .quick-actions {
    grid-template-columns: 1fr;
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

  .profile-content {
    margin-top: 52px;
    padding: 12px;
  }

  .profile-section {
    padding: 16px;
    margin-bottom: 12px;
  }

  .user-avatar {
    width: 60px;
    height: 60px;
    font-size: 1.4rem;
  }

  .user-name {
    font-size: 1.2rem;
  }

  .user-detail {
    font-size: 0.9rem;
  }

  .quick-actions {
    gap: 12px;
  }

  .action-button {
    padding: 16px;
  }

  .action-icon {
    width: 44px;
    height: 44px;
    font-size: 1.4rem;
  }

  .action-text {
    font-size: 0.9rem;
  }

  .address-actions {
    flex-direction: column;
    gap: 8px;
  }

  .address-action-btn {
    min-width: auto;
    padding: 8px 12px;
    font-size: 0.85rem;
  }

  .section-title {
    font-size: 1.1rem;
  }

  .empty-state {
    padding: 30px 15px;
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

  .empty-action-button {
    padding: 12px 24px;
    font-size: 0.9rem;
  }

  .language-select {
    padding: 8px 12px;
    font-size: 0.9rem;
  }

  .action-btn {
    padding: 12px 16px;
    font-size: 0.9rem;
  }
}
</style>