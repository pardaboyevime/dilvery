<template>
  <div class="app-container">
    <!-- Header -->
    <header class="header">
      <button @click="$router.back()" class="back-button">
        <span class="back-icon">←</span>
      </button>
      <h1 class="logo">Profilni tahrirlash</h1>
      <button @click="saveProfile" class="save-button" :disabled="saving">
        <span v-if="saving" class="button-spinner"></span>
        {{ saving ? 'Saqlanmoqda...' : 'Saqlash' }}
      </button>
    </header>

    <!-- Loading State -->
    <div v-if="loading" class="loading-container">
      <div class="spinner"></div>
    </div>

    <!-- Profile Edit Form -->
    <div v-else class="profile-edit-content">
      <form @submit.prevent="saveProfile" class="edit-form">
        <!-- Profile Image Section -->
        <div class="form-section">
          <div class="avatar-section">
            <div class="avatar-upload">
              <div class="user-avatar-large">
                <span class="avatar-text">{{ getInitials(form.name) }}</span>
              </div>
              <button type="button" @click="changeAvatar" class="change-avatar-btn">
                <span class="camera-icon">📷</span>
                Rasmni o'zgartirish
              </button>
            </div>
          </div>
        </div>

        <!-- Personal Information -->
        <div class="form-section">
          <h3 class="section-title">Shaxsiy ma'lumotlar</h3>
          
          <div class="form-group">
            <label for="name" class="form-label">Ism *</label>
            <input
              id="name"
              v-model="form.name"
              type="text"
              class="form-input"
              :class="{ 'form-input--error': errors.name }"
              placeholder="Ismingizni kiriting"
              required
            />
            <div v-if="errors.name" class="error-message">{{ errors.name }}</div>
          </div>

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

          <div class="form-group">
            <label for="language" class="form-label">Til</label>
            <select
              id="language"
              v-model="form.lang"
              class="form-select"
            >
              <option value="uz">O'zbekcha</option>
              <option value="ru">Русский</option>
            </select>
          </div>
        </div>

        <!-- Telegram Info (Readonly) -->
        <div class="form-section">
          <h3 class="section-title">Telegram ma'lumotlari</h3>
          <div class="readonly-field">
            <label class="form-label">Telegram ID</label>
            <div class="readonly-value">{{ userData?.telegram_id }}</div>
            <p class="field-hint">Bu ma'lumot o'zgartirib bo'lmaydi</p>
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
            {{ saving ? 'Saqlanmoqda...' : 'Profilni saqlash' }}
          </button>
          
          <button
            type="button"
            @click="$router.back()"
            class="cancel-button"
            :disabled="saving"
          >
            Bekor qilish
          </button>
        </div>
      </form>
    </div>

    <!-- Success Message -->
    <div v-if="showSuccess" class="success-message">
      <div class="success-content">
        <span class="success-icon">✅</span>
        <span class="success-text">Profil muvaffaqiyatli yangilandi!</span>
      </div>
    </div>

    <!-- Bottom Navbar -->
    <BottomNav :product-item-count="productItemCount" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import BottomNav from '../components/BottomNav.vue'

const router = useRouter()
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Reactive state
const loading = ref(true)
const saving = ref(false)
const showSuccess = ref(false)
const userData = ref(null)

// Form data
const form = reactive({
  name: '',
  phone: '',
  lang: 'uz'
})

// Form errors
const errors = reactive({
  name: '',
  phone: ''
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

// Helper function to get initials
const getInitials = (name) => {
  if (!name) return 'U'
  return name.split(' ').map(n => n[0]).join('').toUpperCase()
}

// Form validation
const isFormValid = computed(() => {
  return form.name.trim() && form.phone.trim()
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

  // Validate name
  if (!form.name.trim()) {
    errors.name = "Ism maydoni to'ldirilishi shart"
    isValid = false
  } else if (form.name.trim().length < 2) {
    errors.name = "Ism kamida 2 belgidan iborat bo'lishi kerak"
    isValid = false
  }

  // Validate phone
  if (!form.phone.trim()) {
    errors.phone = "Telefon raqami maydoni to'ldirilishi shart"
    isValid = false
  } else if (!validatePhone(form.phone)) {
    errors.phone = "Iltimos, to'g'ri telefon raqamini kiriting (+998 XX XXX XX XX)"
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
  
  if (cleaned.length > 13) {
    cleaned = cleaned.slice(0, 13)
  }
  
  return cleaned
}

// Load user data
const loadUserData = () => {
  const userDataCookie = getCookie('user_data')
  if (userDataCookie) {
    try {
      userData.value = JSON.parse(userDataCookie)
      
      // Populate form with existing data
      form.name = userData.value.name || ''
      form.phone = userData.value.phone || ''
      form.lang = userData.value.lang || 'uz'
      
    } catch (e) {
      console.error('Error parsing user data cookie:', e)
    }
  }
  loading.value = false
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

// Change avatar (placeholder function)
const changeAvatar = () => {
  alert("Rasm yuklash funksiyasi tez orada qo'shiladi")
}

// Save profile
const saveProfile = async () => {
  if (!validateForm()) {
    return
  }

  saving.value = true

  try {
    // Format phone number
    const formattedPhone = formatPhone(form.phone)

    // Prepare request data
    const requestData = {
      telegram_id: parseInt(userData.value.telegram_id),
      name: form.name.trim(),
      phone: formattedPhone,
      lang: form.lang,
      addresses: userData.value.addresses || []
    }

    // Call API to update user
    const response = await fetch(`${API_URL}/api/users`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestData)
    })

    if (!response.ok) {
      const errorData = await response.json()
      throw new Error(errorData.detail || "Profilni saqlashda xatolik yuz berdi")
    }

    const updatedUser = await response.json()

    // Update cookies
    setCookie('user_data', JSON.stringify(updatedUser), 30)

    // Show success message
    showSuccess.value = true
    setTimeout(() => {
      showSuccess.value = false
      router.back()
    }, 2000)

  } catch (error) {
    console.error('Error saving profile:', error)
    alert(`Xatolik: ${error.message}`)
  } finally {
    saving.value = false
  }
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
  if (value.length >= 4) {
    value = value.replace(/(\+\d{3})(\d{0,2})(\d{0,3})(\d{0,2})(\d{0,2})/, (match, p1, p2, p3, p4, p5) => {
      return [p1, p2, p3, p4, p5].filter(part => part).join(' ')
    })
  }
  
  form.phone = value
}

// Lifecycle
onMounted(() => {
  loadUserData()
  loadCart()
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
  justify-content: space-between;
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
  letter-spacing: 0.3px;
}

.save-button {
  background: #218838;
  border: none;
  color: white;
  padding: 10px 20px;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.95rem;
  transition: all 0.2s ease;
}

.save-button:hover:not(:disabled) {
  background: #1e7e34;
  transform: scale(1.05);
}

.save-button:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.button-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top: 2px solid white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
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

/* Profile Edit Content */
.profile-edit-content {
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

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 0;
}

/* Form Sections */
.form-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.1);
  transition: box-shadow 0.2s ease;
}

.form-section:hover {
  box-shadow: 0 5px 16px rgba(0, 0, 0, 0.15);
}

.section-title {
  font-size: 1.2rem;
  font-weight: 700;
  margin: 0 0 20px 0;
  color: #222;
  border-bottom: 2px solid #f0f0f0;
  padding-bottom: 12px;
  letter-spacing: 0.3px;
}

/* Avatar Section */
.avatar-section {
  display: flex;
  justify-content: center;
}

.avatar-upload {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.user-avatar-large {
  width: 120px;
  height: 120px;
  border-radius: 24px;
  background: linear-gradient(135deg, #28a745, #20c997);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
  font-weight: 700;
  color: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.change-avatar-btn {
  background: #28a745;
  border: none;
  padding: 10px 20px;
  border-radius: 10px;
  cursor: pointer;
  font-size: 0.95rem;
  font-weight: 600;
  color: white;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 8px;
}

.change-avatar-btn:hover {
  background: #218838;
  transform: translateY(-1px);
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}

.camera-icon {
  font-size: 1.2rem;
}

/* Form Groups */
.form-group {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  font-weight: 600;
  color: #222;
  margin-bottom: 8px;
  font-size: 0.95rem;
}

/* Input and Select Fields */
.form-input,
.form-select {
  width: 100%;
  padding: 14px 16px;
  border: 1px solid #ddd;
  border-radius: 10px;
  font-size: 1rem;
  transition: all 0.2s ease;
  background: white;
  color: #000000; /* Black text */
  caret-color: #28a745;
}

.form-input::placeholder {
  color: #666;
  opacity: 1;
}

.form-input:focus,
.form-select:focus {
  outline: none;
  border-color: #28a745;
  box-shadow: 0 0 0 3px rgba(40, 167, 69, 0.15);
  color: #000000;
}

.form-input--error {
  border-color: #dc3545;
  color: #000000;
}

.form-input--error:focus {
  border-color: #dc3545;
  box-shadow: 0 0 0 3px rgba(220, 53, 69, 0.15);
  color: #000000;
}

.form-select {
  appearance: none;
  background-image: url("data:image/svg+xml;charset=US-ASCII,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 4 5'><path fill='%23222' d='M2 0L0 2h4zm0 5L0 3h4z'/></svg>");
  background-repeat: no-repeat;
  background-position: right 16px center;
  background-size: 14px;
  padding-right: 40px;
  color: #000000;
}

.form-select option {
  color: #000000;
  background: white;
}

.error-message {
  color: #dc3545;
  font-size: 0.85rem;
  margin-top: 6px;
  font-weight: 500;
}

/* Readonly Field */
.readonly-field {
  margin-bottom: 0;
}

.readonly-value {
  padding: 14px 16px;
  background: #f8f9fa;
  border: 1px solid #ddd;
  border-radius: 10px;
  color: #000000;
  font-size: 1rem;
}

.field-hint {
  font-size: 0.85rem;
  color: #777;
  margin-top: 6px;
  font-style: italic;
}

/* Form Actions */
.form-actions {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-top: 8px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.submit-button {
  background: #28a745;
  color: white;
  border: none;
  padding: 16px;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 1.1rem;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}

.submit-button:hover:not(:disabled) {
  background: #218838;
  transform: translateY(-1px);
  box-shadow: 0 5px 12px rgba(0, 0, 0, 0.15);
}

.submit-button:disabled {
  background: #6c757d;
  cursor: not-allowed;
  box-shadow: none;
}

.cancel-button {
  background: #dc3545;
  color: white;
  border: none;
  padding: 14px;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.95rem;
  transition: all 0.2s ease;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1);
}

.cancel-button:hover:not(:disabled) {
  background: #c82333;
  transform: translateY(-1px);
  box-shadow: 0 5px 12px rgba(0, 0, 0, 0.15);
}

.cancel-button:disabled {
  background: #6c757d;
  cursor: not-allowed;
  box-shadow: none;
}

/* Success Message */
.success-message {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(40, 167, 69, 0.95);
  color: white;
  padding: 20px 32px;
  border-radius: 12px;
  z-index: 1200;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.3);
  animation: fadeIn 0.3s ease;
}

.success-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.success-icon {
  font-size: 1.8rem;
}

.success-text {
  font-weight: 600;
  font-size: 1.1rem;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translate(-50%, -40%);
  }
  to {
    opacity: 1;
    transform: translate(-50%, -50%);
  }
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
  .save-button {
    width: 40px;
    height: 40px;
    padding: 0;
  }

  .save-button {
    font-size: 0.9rem;
    padding: 8px 16px;
  }

  .profile-edit-content {
    margin-top: 56px;
    padding: 16px;
    max-width: 100%;
  }

  .form-section {
    padding: 20px;
    margin-bottom: 16px;
  }

  .form-actions {
    padding: 16px;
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
  .save-button {
    width: 36px;
    height: 36px;
    font-size: 1.2rem;
  }

  .save-button {
    padding: 8px 14px;
    font-size: 0.85rem;
  }

  .profile-edit-content {
    margin-top: 52px;
    padding: 12px;
  }

  .form-section {
    padding: 16px;
    margin-bottom: 12px;
  }

  .user-avatar-large {
    width: 100px;
    height: 100px;
    font-size: 2rem;
  }

  .change-avatar-btn {
    padding: 8px 16px;
    font-size: 0.9rem;
  }

  .form-label {
    font-size: 0.9rem;
  }

  .form-input,
  .form-select,
  .readonly-value {
    padding: 12px 14px;
    font-size: 0.95rem;
  }

  .form-select {
    background-position: right 12px center;
    background-size: 12px;
  }

  .error-message,
  .field-hint {
    font-size: 0.8rem;
  }

  .form-actions {
    padding: 12px;
  }

  .submit-button,
  .cancel-button {
    padding: 12px;
    font-size: 0.95rem;
  }

  .success-text {
    font-size: 1rem;
  }
}
</style>