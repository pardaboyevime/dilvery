<template>
  <div class="address-edit-page">
    <!-- Header -->
    <header class="header">
      <button @click="$router.back()" class="back-button">
        <span class="back-icon">←</span>
      </button>
      <h1 class="logo">{{ isEdit ? 'Manzilni tahrirlash' : 'Yangi manzil' }}</h1>
      <button @click="saveAddress" class="save-button" :disabled="saving">
        {{ saving ? 'Saqlanmoqda...' : 'Saqlash' }}
      </button>
    </header>

    <!-- Address Form -->
    <div class="address-edit-content">
      <form @submit.prevent="saveAddress" class="address-form">
        <!-- Address Name -->
        <div class="form-section">
          <div class="form-group">
            <label for="addressName" class="form-label">Manzil nomi *</label>
            <input
              id="addressName"
              v-model="form.name"
              type="text"
              class="form-input"
              :class="{ 'form-input--error': errors.name }"
              placeholder="Masalan: Uy, Ofis, Do'kon"
              required
            />
            <div v-if="errors.name" class="error-message">{{ errors.name }}</div>
          </div>
        </div>

        <!-- Map Section -->
        <div class="form-section map-section">
          <h3 class="section-title">Lokatsiyani tanlang</h3>
          <p class="section-description">
            Xaritadan manzilingizni tanlang yoki joriy joylashuvdan foydalaning
          </p>
          <div class="map-container">
            <AddressMap 
              :current-lang="currentLang"
              @address-selected="onAddressSelected"
            />
          </div>
        </div>

        <!-- Selected Address Details -->
        <div v-if="selectedLocation" class="form-section">
          <h3 class="section-title">Tanlangan manzil</h3>
          <div class="selected-location-info">
            <div class="location-details">
              <p class="location-address">
                <strong>Manzil:</strong> {{ selectedLocation.address }}
              </p>
              <p class="location-coordinates">
                <strong>Koordinatalar:</strong> 
                {{ selectedLocation.lat.toFixed(6) }}, {{ selectedLocation.lon.toFixed(6) }}
              </p>
              <p v-if="selectedLocation.nearestBranch" class="nearest-branch">
                <strong>Eng yaqin filial:</strong> 
                {{ currentLang === 'ru' ? selectedLocation.nearestBranch.name_ru : selectedLocation.nearestBranch.name_uz }}
                ({{ selectedLocation.nearestBranch.distance.toFixed(1) }} km)
              </p>
            </div>
          </div>
        </div>

        <!-- Phone Number -->
        <div class="form-section">
          <div class="form-group">
            <label for="phone" class="form-label">Telefon raqam *</label>
            <input
              id="phone"
              v-model="form.phone"
              type="tel"
              class="form-input"
              :class="{ 'form-input--error': errors.phone }"
              placeholder="+998 XX XXX XX XX"
              @input="formatPhoneInput"
              required
            />
            <div v-if="errors.phone" class="error-message">{{ errors.phone }}</div>
          </div>
        </div>

        <!-- Set as Default -->
        <div class="form-section">
          <div class="checkbox-group">
            <label class="checkbox-label">
              <input
                v-model="form.is_default"
                type="checkbox"
                class="checkbox-input"
              />
              <span class="checkbox-custom"></span>
              Asosiy manzil sifatida belgilash
            </label>
            <p class="checkbox-hint">
              Asosiy manzil sifatida belgilansa, har buyurtmada avtomatik tanlanadi
            </p>
          </div>
        </div>

        <!-- Action Buttons -->
        <div class="form-actions">
          <button
            type="submit"
            class="submit-button"
            :disabled="saving || !isFormValid"
          >
            <span v-if="saving" class="button-spinner"></span>
            {{ saving ? 'Saqlanmoqda...' : (isEdit ? 'Manzilni yangilash' : 'Manzilni saqlash') }}
          </button>
          
          <button
            type="button"
            @click="$router.back()"
            class="cancel-button"
            :disabled="saving"
          >
            Bekor qilish
          </button>

          <button
            v-if="isEdit"
            type="button"
            @click="deleteAddress"
            class="delete-button"
            :disabled="saving"
          >
            Manzilni o'chirish
          </button>
        </div>
      </form>
    </div>

    <!-- Success Message -->
    <div v-if="showSuccess" class="success-message">
      <div class="success-content">
        <span class="success-icon">✅</span>
        <span class="success-text">
          {{ isEdit ? 'Manzil muvaffaqiyatli yangilandi!' : 'Manzil muvaffaqiyatli saqlandi!' }}
        </span>
      </div>
    </div>

    <!-- Bottom Navbar -->
    <BottomNav :product-item-count="productItemCount" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import AddressMap from '../components/AddressMap.vue'
import BottomNav from '../components/BottomNav.vue'

const router = useRouter()
const route = useRoute()
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Route parameters
const isEdit = computed(() => route.params.id !== 'new')
const addressId = computed(() => route.params.id)

// Reactive state
const loading = ref(false)
const saving = ref(false)
const showSuccess = ref(false)
const selectedLocation = ref(null)
const currentLang = ref('uz')
const userData = ref(null)

// Form data
const form = reactive({
  name: '',
  phone: '',
  lat: null,
  lon: null,
  address: '',
  is_default: false
})

// Form errors
const errors = reactive({
  name: '',
  phone: '',
  location: ''
})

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

// Form validation
const isFormValid = computed(() => {
  return form.name.trim() && form.phone.trim() && form.lat && form.lon
})

// Validate phone number
const validatePhone = (phone) => {
  const phoneRegex = /^\+998\d{9}$/
  return phoneRegex.test(phone.replace(/\s/g, ''))
}

// Validate form
const validateForm = () => {
  let isValid = true
  
  // Clear previous errors
  errors.name = ''
  errors.phone = ''
  errors.location = ''

  // Validate name
  if (!form.name.trim()) {
    errors.name = 'Manzil nomi maydoni to\'ldirilishi shart'
    isValid = false
  }

  // Validate phone
  if (!form.phone.trim()) {
    errors.phone = 'Telefon raqami maydoni to\'ldirilishi shart'
    isValid = false
  } else if (!validatePhone(form.phone)) {
    errors.phone = 'Iltimos, to\'g\'ri telefon raqamini kiriting (+998 XX XXX XX XX)'
    isValid = false
  }

  // Validate location
  if (!form.lat || !form.lon) {
    errors.location = 'Iltimos, xaritadan manzilingizni tanlang'
    isValid = false
  }

  return isValid
}

// Format phone number
const formatPhone = (phone) => {
  let cleaned = phone.replace(/[^\d+]/g, '')
  
  if (!cleaned.startsWith('+998')) {
    if (cleaned.startsWith('998')) {
      cleaned = '+' + cleaned
    } else if (cleaned.startsWith('8') || cleaned.startsWith('9')) {
      cleaned = '+998' + cleaned.slice(1)
    } else {
      cleaned = '+998' + cleaned
    }
  }
  
  if (cleaned.length === 13) {
    return cleaned
  }
  
  return cleaned
}

// Load user data
const loadUserData = () => {
  const userDataCookie = getCookie('user_data')
  if (userDataCookie) {
    try {
      userData.value = JSON.parse(userDataCookie)
      currentLang.value = userData.value.lang || 'uz'
      
      // If editing, load address data
      if (isEdit.value && userData.value.addresses) {
        const address = userData.value.addresses.find(addr => addr.id === parseInt(addressId.value))
        if (address) {
          form.name = address.name
          form.phone = address.phone
          form.lat = address.lat
          form.lon = address.lon
          form.address = address.address
          form.is_default = address.is_default
          
          selectedLocation.value = {
            lat: address.lat,
            lon: address.lon,
            address: address.address
          }
        }
      }
      
    } catch (e) {
      console.error('Error parsing user data cookie:', e)
    }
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

// Handle address selection from map
const onAddressSelected = (addressData) => {
  selectedLocation.value = addressData
  form.lat = addressData.lat
  form.lon = addressData.lon
  form.address = addressData.address
  
  // Clear location error
  errors.location = ''
}

// Phone input formatting
const formatPhoneInput = (event) => {
  let value = event.target.value.replace(/\D/g, '')
  
  if (value.startsWith('998')) {
    value = '+' + value
  } else if (value.startsWith('8') || value.startsWith('9')) {
    value = '+998' + value.slice(1)
  } else if (!value.startsWith('+')) {
    value = '+998' + value
  }
  
  // Format with spaces
  if (value.length > 4) {
    value = value.replace(/(\+\d{3})(\d{2})(\d{3})(\d{2})(\d{2})/, '$1 $2 $3 $4 $5')
  }
  
  form.phone = value
}

// Save address
const saveAddress = async () => {
  if (!validateForm()) {
    return
  }

  saving.value = true

  try {
    // Format phone number
    const formattedPhone = formatPhone(form.phone)

    // Prepare address data
    const addressData = {
      name: form.name.trim(),
      phone: formattedPhone,
      lat: form.lat,
      lon: form.lon,
      address: form.address,
      is_default: form.is_default
    }

    // Prepare user data for API
    const userAddresses = userData.value.addresses || []
    let updatedAddresses = []

    if (isEdit.value) {
      // Update existing address
      updatedAddresses = userAddresses.map(addr => 
        addr.id === parseInt(addressId.value) 
          ? { ...addr, ...addressData }
          : isEdit.value && form.is_default ? { ...addr, is_default: false } : addr
      )
    } else {
      // Add new address
      const newAddress = {
        id: Date.now(), // Temporary ID
        ...addressData
      }
      
      // If setting as default, remove default from others
      if (form.is_default) {
        updatedAddresses = userAddresses.map(addr => ({ ...addr, is_default: false }))
      } else {
        updatedAddresses = [...userAddresses]
      }
      
      updatedAddresses.push(newAddress)
    }
    const telegram_id = parseInt(userData.value.telegram_id)
    // Prepare request data for user update
    const requestData = {
      name: userData.value.name,
      phone: userData.value.phone,
      lang: userData.value.lang,
      addresses: updatedAddresses,
      default_address_index: form.is_default ? updatedAddresses.length : (userAddresses.findIndex(addr => addr.is_default) + 1 || 1)
    }

    console.log('Saving address with request data:', requestData) // Debugging

    // Call API to update user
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
      throw new Error(errorData.detail || 'Serverda xatolik yuz berdi')
    }

    const updatedUser = await response.json()
    console.log('Save address response:', updatedUser) // Debugging

    // Update cookies
    setCookie('user_data', JSON.stringify(updatedUser), 30)

    // Show success message
    showSuccess.value = true
    setTimeout(() => {
      showSuccess.value = false
      router.push('/profile')
    }, 2000)

  } catch (error) {
    console.error('Error saving address:', error)
    alert('Manzilni saqlashda xatolik yuz berdi: ' + error.message)
  } finally {
    saving.value = false
  }
}

// Delete address
const deleteAddress = async () => {
  if (!confirm('Bu manzilni o\'chirishni istaysizmi?')) {
    return
  }

  saving.value = true

  try {
    const userAddresses = userData.value.addresses || []
    const updatedAddresses = userAddresses.filter(addr => addr.id !== parseInt(addressId.value))

    const telegram_id = parseInt(userData.value.telegram_id)
    // Prepare request data for user update
    const requestData = {
      name: userData.value.name,
      phone: userData.value.phone,
      lang: userData.value.lang,
      addresses: updatedAddresses,
      default_address_index: updatedAddresses.findIndex(addr => addr.is_default) + 1 || 1
    }

    console.log('Deleting address with ID:', addressId.value) // Debugging
    console.log('Request data:', requestData) // Debugging

    // Call API to update user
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
      throw new Error(errorData.detail || 'Serverda xatolik yuz berdi')
    }

    const updatedUser = await response.json()
    console.log('Delete address response:', updatedUser) // Debugging

    // Verify the address was removed
    if (updatedUser.addresses.some(addr => parseInt(addr.id) === parseInt(addressId.value))) {
      throw new Error('Manzil serverdan o\'chirilmadi')
    }

    // Update cookies
    setCookie('user_data', JSON.stringify(updatedUser), 30)

    // Redirect to profile
    router.push('/profile')

  } catch (error) {
    console.error('Error deleting address:', error)
    alert('Manzilni o\'chirishda xatolik yuz berdi: ' + error.message)
  } finally {
    saving.value = false
  }
}

// Lifecycle
onMounted(() => {
  loadUserData()
  loadCart()
})
</script>

<style scoped>
/* === Global Reset === */
html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* === Global Layout === */
.address-edit-page {
  height: 100vh; /* Full viewport height */
  width: 100vw; /* Full viewport width */
  margin-left: -10%;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
  overflow: hidden;
  box-sizing: border-box;
}

/* === Header === */
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: linear-gradient(135deg, #28a745 0%, #218838 100%);
  color: #fff;
  padding: 1rem 1.5rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
}

.back-button {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 12px;
  color: white;
  font-size: 1.4rem;
  padding: 8px 12px;
  cursor: pointer;
  transition: background 0.3s, transform 0.2s;
}
.back-button:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.05);
}

.logo {
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: 0.5px;
  color: #fff;
  margin: 0;
  text-align: center;
  flex: 1;
}

.save-button {
  background: #fff;
  color: #28a745;
  border: none;
  border-radius: 12px;
  padding: 10px 16px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}
.save-button:hover:not(:disabled) {
  background: #f1f5ff;
  transform: scale(1.05);
}
.save-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* === Content === */
.address-edit-content {
  flex: 1;
  padding: 5rem 1rem 6rem; /* Adjusted for header and bottom nav */
  overflow-y: auto;
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  background: #f5f7fa;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  margin: 0;
}

/* === Form === */
.address-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  max-width: 700px;
  width: 100%;
  margin: 0 auto;
}

/* === Form Section === */
.form-section {
  background: #fff;
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  transition: transform 0.2s;
}
.form-section:hover {
  transform: translateY(-2px);
}

/* === Map Section === */
.map-section {
  flex-grow: 1; /* Allow map section to expand */
}

/* === Form Elements === */
.form-label {
  display: block;
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 10px;
  color: #2c3e50;
}

.form-input {
  width: 100%;
  padding: 14px 16px;
  border: 2px solid #e9ecef;
  border-radius: 12px;
  font-size: 1rem;
  outline: none;
  background: #fff;
  color: #2c3e50;
  transition: all 0.3s;
  box-sizing: border-box;
}
.form-input::placeholder {
  color: #a0a4a8;
}
.form-input:focus {
  border-color: #28a745;
  box-shadow: 0 0 0 4px rgba(40, 167, 69, 0.2);
}
.form-input--error {
  border-color: #dc3545;
  background: #fff5f5;
}
.error-message {
  color: #dc3545;
  font-size: 0.9rem;
  margin-top: 8px;
}

/* === Section Titles === */
.section-title {
  font-weight: 700;
  margin-bottom: 10px;
  color: #2c3e50;
  font-size: 1.1rem;
}
.section-description {
  font-size: 0.9rem;
  color: #6c757d;
  margin-bottom: 1rem;
  line-height: 1.5;
}

/* === Map Container === */
.map-container {
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  height: 40vh; /* Relative to viewport height */
  min-height: 300px;
  background: #e9ecef;
  width: 100%;
}

/* === Selected Location === */
.selected-location-info {
  background: #f8fff9;
  border: 2px solid #28a745;
  border-radius: 12px;
  padding: 1.25rem;
}
.location-details p {
  margin: 10px 0;
  font-size: 0.95rem;
  color: #2c3e50;
  line-height: 1.5;
}
.location-details strong {
  color: #2c3e50;
}
.nearest-branch {
  color: #28a745;
  font-weight: 600;
}

/* === Checkbox === */
.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  gap: 14px;
  font-weight: 500;
  color: #2c3e50;
  padding: 5px 0;
}
.checkbox-input {
  display: none;
}
.checkbox-custom {
  width: 24px;
  height: 24px;
  border: 2px solid #ced4da;
  border-radius: 6px;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
}
.checkbox-input:checked + .checkbox-custom {
  background: #28a745;
  border-color: #28a745;
}
.checkbox-input:checked + .checkbox-custom::after {
  content: '✓';
  color: white;
  font-weight: bold;
  font-size: 14px;
}
.checkbox-hint {
  font-size: 0.85rem;
  color: #6c757d;
  margin: 6px 0 0 38px;
  line-height: 1.5;
}

/* === Buttons === */
.form-actions {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-top: 1.5rem;
}

.submit-button,
.cancel-button,
.delete-button {
  width: 100%;
  border: none;
  border-radius: 12px;
  padding: 16px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.submit-button {
  background: #28a745;
  color: white;
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
}
.submit-button:hover:not(:disabled) {
  background: #218838;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(40, 167, 69, 0.4);
}
.submit-button:disabled {
  background: #6c757d;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.cancel-button {
  background: white;
  color: #2c3e50;
  border: 2px solid #ced4da;
}
.cancel-button:hover:not(:disabled) {
  background: #f8f9fa;
  border-color: #28a745;
  transform: translateY(-2px);
}

.delete-button {
  background: #dc3545;
  color: white;
  box-shadow: 0 4px 12px rgba(220, 53, 69, 0.3);
}
.delete-button:hover:not(:disabled) {
  background: #c82333;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(220, 53, 69, 0.4);
}

.button-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid transparent;
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* === Success Message === */
.success-message {
  position: fixed;
  bottom: 100px; /* Adjusted for bottom nav */
  left: 50%;
  transform: translateX(-50%);
  background: white;
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
  padding: 14px 24px;
  animation: fadeIn 0.4s ease;
  z-index: 1000;
  border: 2px solid #28a745;
}
.success-content {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #28a745;
  font-weight: 600;
  font-size: 1rem;
}
.success-icon {
  font-size: 1.4rem;
}

/* === Animations === */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translate(-50%, 20px);
  }
  to {
    opacity: 1;
    transform: translate(-50%, 0);
  }
}

/* === Responsive Design === */
@media (max-width: 768px) {
  .address-edit-content {
    padding: 4.5rem 1rem 6rem;
  }
  
  .form-section {
    padding: 1.25rem;
    border-radius: 12px;
  }
  
  .map-container {
    height: 35vh;
    min-height: 250px;
  }
  
  .logo {
    font-size: 1.1rem;
  }
  
  .save-button {
    padding: 8px 14px;
    font-size: 0.95rem;
  }
}

@media (max-width: 480px) {
  .header {
    padding: 0.8rem 1rem;
  }
  
  .address-edit-content {
    padding: 4rem 0.8rem 5rem;
  }
  
  .form-section {
    padding: 1rem;
    border-radius: 10px;
  }
  
  .form-input {
    padding: 12px 14px;
    font-size: 0.95rem;
  }
  
  .submit-button,
  .cancel-button,
  .delete-button {
    padding: 14px;
    font-size: 0.95rem;
  }
  
  .map-container {
    height: 30vh;
    min-height: 200px;
  }
  
  .section-title {
    font-size: 1rem;
  }
  
  .section-description {
    font-size: 0.85rem;
  }
}
</style>