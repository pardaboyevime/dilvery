<template>
  <div class="restaurants-container">
    <!-- Header -->
    <header class="header">
      <button @click="$router.back()" class="back-button">
        <span class="back-icon">←</span>
      </button>
      <h1 class="logo">Restoranlar</h1>
      <button @click="getCurrentLocation" class="location-button">
        <span class="location-icon">📍</span>
      </button>
    </header>

    <!-- Map Container -->
    <div class="map-fullscreen">
      <div ref="mapContainer" class="map-container" id="map"></div>
      
      <!-- Map Controls -->
      <div class="map-controls">
        <button @click="zoomIn" class="control-btn">
          <span class="control-icon">+</span>
        </button>
        <button @click="zoomOut" class="control-btn">
          <span class="control-icon">-</span>
        </button>
        <button @click="getCurrentLocation" class="control-btn location-control">
          <span class="control-icon">📍</span>
        </button>
      </div>

      <!-- User Location Info -->
      <div v-if="userLocation" class="user-location-info">
        <div class="location-badge">
          <span class="location-icon">📍</span>
          Sizning joylashuvingiz
          <span class="location-radius">(30 km radius)</span>
        </div>
      </div>
    </div>

    <!-- Bottom Navbar -->
    <BottomNav :product-item-count="productItemCount" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import BottomNav from '../components/BottomNav.vue'

const router = useRouter()
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Reactive state
const loading = ref(false)
const mapContainer = ref(null)
const map = ref(null)
const branches = ref([])
const userLocation = ref(null)
const selectedBranch = ref(null)
const currentLang = ref('uz')
const userMarker = ref(null)
const branchMarkers = ref([])
const deliveryRadiusCircle = ref(null)

// Cookie management
const getCookie = (name) => {
  const value = `; ${document.cookie}`
  const parts = value.split(`; ${name}=`)
  if (parts.length === 2) return parts.pop().split(';').shift()
  return null
}

// Load user data
const loadUserData = () => {
  const userDataCookie = getCookie('user_data')
  if (userDataCookie) {
    try {
      const userData = JSON.parse(userDataCookie)
      currentLang.value = userData.lang || 'uz'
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

// Load branches from API with location
const loadBranches = async (lat = null, lon = null) => {
  try {
    let url = `${API_URL}/api/branches`
    if (lat && lon) {
      url += `?lat=${lat}&lon=${lon}`
    }
    const response = await fetch(url)
    if (response.ok) {
      const data = await response.json()
      branches.value = data.filter(branch => branch.is_active)
      console.log('Active branches loaded:', branches.value)
    } else {
      throw new Error('Failed to load branches')
    }
  } catch (error) {
    console.error('Error loading branches:', error)
    branches.value = [
      {
        "id": 1,
        "name_uz": "EVOS Chilonzor",
        "name_ru": "EVOS Чиланзар",
        "address_uz": "Chilonzor, Bunyodkor ko'chasi 1",
        "address_ru": "Чиланзар, улица Бунёдкор 1",
        "lat": 41.2856,
        "lon": 69.2034,
        "phone": "+998712000000",
        "work_hours": "09:00-23:00",
        "delivery_radius": 5,
        "is_active": 1
      },
      {
        "id": 2,
        "name_uz": "EVOS Sergeli",
        "name_ru": "EVOS Сергели",
        "address_uz": "Sergeli, Yangi Sergeli 5",
        "address_ru": "Сергели, Янги Сергели 5",
        "lat": 41.214,
        "lon": 69.223,
        "phone": "+998712000001",
        "work_hours": "09:00-23:00",
        "delivery_radius": 5,
        "is_active": 1
      },
      {
        "id": 3,
        "name_uz": "EVOS Yunusobod",
        "name_ru": "EVOS Юнусабад",
        "address_uz": "Yunusobod, Amir Temur 15",
        "address_ru": "Юнусабад, Амир Темур 15",
        "lat": 41.3344,
        "lon": 69.289,
        "phone": "+998712000002",
        "work_hours": "09:00-23:00",
        "delivery_radius": 5,
        "is_active": 1
      }
    ]
  }
}

// Calculate distance between two coordinates (Haversine formula)
const calculateDistance = (lat1, lon1, lat2, lon2) => {
  const R = 6371 // Earth radius in km
  const dLat = (lat2 - lat1) * Math.PI / 180
  const dLon = (lon2 - lon1) * Math.PI / 180
  const a = 
    Math.sin(dLat/2) * Math.sin(dLat/2) +
    Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * 
    Math.sin(dLon/2) * Math.sin(dLon/2)
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a))
  return R * c
}

// Initialize map
const initMap = () => {
  console.log('Initializing map...')
  const container = mapContainer.value || document.getElementById('map')
  if (!container) {
    console.error('Map container not found')
    setTimeout(initMap, 100)
    return
  }

  const defaultCenter = [41.2995, 69.2401]
  try {
    if (typeof window.L === 'undefined') {
      console.error('Leaflet not loaded')
      setTimeout(initMap, 100)
      return
    }

    if (map.value) {
      map.value.remove()
    }

    map.value = window.L.map(container, {
      zoomControl: false,
      center: defaultCenter,
      zoom: 12
    })

    window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 18
    }).addTo(map.value)

    window.L.control.zoom({
      position: 'bottomright'
    }).addTo(map.value)

    console.log('Map initialized successfully')
    addBranchMarkers()
  } catch (error) {
    console.error('Error initializing map:', error)
    setTimeout(initMap, 100)
  }
}

// Add branch markers to map
const addBranchMarkers = () => {
  if (!map.value) {
    console.log('Map not available for adding markers')
    return
  }

  branchMarkers.value.forEach(marker => {
    if (marker && map.value) {
      map.value.removeLayer(marker)
    }
  })
  branchMarkers.value = []

  console.log('Adding markers for branches:', branches.value)

  branches.value.forEach(branch => {
    try {
      const isAvailable = userLocation.value ? 
        calculateDistance(userLocation.value.lat, userLocation.value.lng, branch.lat, branch.lon) <= branch.delivery_radius : 
        true

      const icon = window.L.divIcon({
        html: `
          <div class="branch-marker ${!isAvailable ? 'branch-marker--unavailable' : ''}">
            <div class="marker-pin"></div>
            <div class="marker-label">${currentLang.value === 'ru' ? branch.name_ru : branch.name_uz}</div>
          </div>
        `,
        className: 'custom-marker',
        iconSize: [30, 42],
        iconAnchor: [15, 42]
      })

      const marker = window.L.marker([branch.lat, branch.lon], { icon })
        .addTo(map.value)
        .on('click', () => {
          selectBranchFromMap(branch, marker)
        })

      branchMarkers.value.push(marker)
    } catch (error) {
      console.error('Error adding branch marker:', error, branch)
    }
  })
}

// Select branch from map click
const selectBranchFromMap = (branch, marker) => {
  selectedBranch.value = {
    ...branch,
    distance: userLocation.value ? 
      calculateDistance(userLocation.value.lat, userLocation.value.lng, branch.lat, branch.lon) : 0
  }

  const popupContent = `
    <div class="branch-info-popup">
      <h3 class="branch-name">${currentLang.value === 'ru' ? branch.name_ru : branch.name_uz}</h3>
      <p class="branch-address">
        <span class="detail-icon">📍</span>
        ${currentLang.value === 'ru' ? branch.address_ru : branch.address_uz}
      </p>
      <p class="branch-phone">
        <span class="detail-icon">📞</span>
        ${branch.phone}
      </p>
      <p class="branch-hours">
        <span class="detail-icon">🕒</span>
        ${branch.work_hours}
      </p>
      <p class="branch-distance">
        <span class="detail-icon">📏</span>
        ${selectedBranch.value.distance?.toFixed(1) || '0'} km uzoqlikda
      </p>
      <div class="delivery-info">
        <span class="delivery-status ${selectedBranch.value.distance <= branch.delivery_radius ? 'delivery-available' : 'delivery-unavailable'}">
          ${selectedBranch.value.distance <= branch.delivery_radius ? '✅ Yetkazib berish mavjud' : '❌ Yetkazib berish mavjud emas'}
        </span>
        <span class="delivery-radius">(${branch.delivery_radius} km radius)</span>
      </div>
    </div>
  `

  marker.bindPopup(popupContent, {
    className: 'custom-popup',
    offset: [0, -30], // Position popup above marker
    autoClose: true,
    closeOnClick: true
  }).openPopup()
}

// Get current location
const getCurrentLocation = () => {
  if (navigator.geolocation) {
    loading.value = true
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords
        userLocation.value = { lat: latitude, lng: longitude }
        console.log('User location:', userLocation.value)
        await loadBranches(latitude, longitude)
        if (map.value) {
          map.value.setView([latitude, longitude], 13)
          if (userMarker.value) {
            map.value.removeLayer(userMarker.value)
          }
          userMarker.value = window.L.marker([latitude, longitude])
            .addTo(map.value)
            .bindPopup('Sizning joylashuvingiz')
            .openPopup()
          if (deliveryRadiusCircle.value) {
            map.value.removeLayer(deliveryRadiusCircle.value)
          }
          deliveryRadiusCircle.value = window.L.circle([latitude, longitude], {
            color: '#28a745',
            fillColor: '#28a745',
            fillOpacity: 0.1,
            radius: 30000
          }).addTo(map.value)
          addBranchMarkers()
        }
        loading.value = false
      },
      (error) => {
        console.error('Error getting location:', error)
        alert('Joylashuvni olishda xatolik yuz berdi. Toshkent markazi ko\'rsatilmoqda.')
        loading.value = false
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 60000
      }
    )
  } else {
    alert("Brauzeringiz joylashuvni qo'llab-quvvatlamaydi")
    loading.value = false
  }
}

// Map controls
const zoomIn = () => {
  if (map.value) {
    map.value.zoomIn()
  }
}

const zoomOut = () => {
  if (map.value) {
    map.value.zoomOut()
  }
}

// Lifecycle
onMounted(async () => {
  loadUserData()
  loadCart()
  await loadBranches()
  await nextTick()
  if (!document.querySelector('link[href*="leaflet"]')) {
    const leafletCSS = document.createElement('link')
    leafletCSS.rel = 'stylesheet'
    leafletCSS.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css'
    leafletCSS.integrity = 'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY='
    leafletCSS.crossOrigin = ''
    document.head.appendChild(leafletCSS)
  }
  const initMapWithRetry = () => {
    if (mapContainer.value || document.getElementById('map')) {
      initMap()
      loading.value = false
    } else {
      setTimeout(initMapWithRetry, 50)
    }
  }
  initMapWithRetry()
})

onUnmounted(() => {
  if (map.value) {
    map.value.remove()
  }
})
</script>

<style scoped>
.restaurants-container {
  height: 100vh;
  width: 100vw;
  position: fixed;
  top: 0;
  left: 0;
  margin: 0;
  padding: 0;
  overflow: hidden;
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
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  z-index: 1000;
}

.back-button {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  transition: background-color 0.2s ease;
}

.back-button:hover {
  background: rgba(255, 255, 255, 0.3);
}

.logo {
  font-weight: 700;
  font-size: 1.25rem;
  margin: 0;
  flex: 1;
  text-align: center;
}

.location-button {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  transition: background-color 0.2s ease;
}

.location-button:hover {
  background: rgba(255, 255, 255, 0.3);
}

/* Fullscreen Map */
.map-fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: 1;
}

.map-container {
  width: 100vw;
  height: 100vh;
  background: #f8f9fa;
}

/* Map Controls */
.map-controls {
  position: fixed;
  top: 80px;
  right: 16px;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.control-btn {
  background: white;
  border: none;
  width: 44px;
  height: 44px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  transition: all 0.2s ease;
}

.control-btn:hover {
  background: #f8f9fa;
  transform: scale(1.05);
}

.location-control {
  background: #28a745;
  color: white;
}

.location-control:hover {
  background: #218838;
}

/* User Location Info */
.user-location-info {
  position: fixed;
  bottom: 80px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1000;
}

.location-badge {
  background: rgba(255, 255, 255, 0.95);
  padding: 8px 16px;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
  font-size: 0.8rem;
  font-weight: 500;
  color: #333;
  display: flex;
  align-items: center;
  gap: 6px;
}

.location-icon {
  color: #28a745;
}

.location-radius {
  color: #666;
  font-size: 0.7rem;
}

/* Bottom Navbar */
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 1000;
}

/* Responsive Design */
@media (max-width: 768px) {
  .map-controls {
    top: 70px;
    right: 8px;
  }
  
  .user-location-info {
    bottom: 80px;
  }
}

@media (max-width: 480px) {
  .header {
    padding: 10px 12px;
  }
  
  .logo {
    font-size: 1.1rem;
  }
}
</style>

<style>
/* Global Leaflet marker styles */
.branch-marker {
  position: relative;
  text-align: center;
}

.marker-pin {
  width: 30px;
  height: 30px;
  background: #28a745;
  border: 3px solid white;
  border-radius: 50% 50% 50% 0;
  transform: rotate(-45deg);
  box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}

.branch-marker--unavailable .marker-pin {
  background: #dc3545;
}

.marker-label {
  position: absolute;
  top: -20px;
  left: 50%;
  transform: translateX(-50%);
  background: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 600;
  white-space: nowrap;
  box-shadow: 0 1px 3px rgba(0,0,0,0.2);
  color: #333;
}

/* Leaflet container fixes */
.leaflet-container {
  background: #f8f9fa;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  height: 100vh !important;
  width: 100vw !important;
  position: fixed;
  top: 0;
  left: 0;
}

/* Popup styles */
.custom-popup .leaflet-popup-content-wrapper {
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  background: white;
}

.custom-popup .leaflet-popup-content {
  margin: 12px;
  font-size: 0.9rem;
  max-width: 250px;
}

.branch-info-popup {
  padding: 0;
}

.branch-info-popup .branch-name {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0 0 8px 0;
  color: #333;
}

.branch-info-popup p {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin: 0 0 8px 0;
  color: #666;
  font-size: 0.85rem;
  line-height: 1.4;
}

.branch-info-popup .detail-icon {
  font-size: 0.9rem;
  opacity: 0.7;
  flex-shrink: 0;
  margin-top: 1px;
}

.branch-info-popup .branch-distance {
  color: #28a745;
  font-weight: 600;
}

.branch-info-popup .delivery-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin: 8px 0;
  padding: 8px;
  background: #f8f9fa;
  border-radius: 8px;
}

.branch-info-popup .delivery-status {
  font-weight: 600;
  font-size: 0.85rem;
}

.branch-info-popup .delivery-available {
  color: #28a745;
}

.branch-info-popup .delivery-unavailable {
  color: #dc3545;
}

.branch-info-popup .delivery-radius {
  font-size: 0.75rem;
  color: #666;
}

.leaflet-control-zoom {
  border: none !important;
}

.leaflet-control-zoom a {
  background: white !important;
  border: none !important;
  color: #333 !important;
  border-radius: 8px !important;
  margin: 4px !important;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15) !important;
}

.leaflet-control-zoom a:hover {
  background: #f8f9fa !important;
}

/* Custom marker animations */
.custom-marker {
  animation: markerBounce 0.5s ease;
}

@keyframes markerBounce {
  0% { transform: translateY(-10px); opacity: 0; }
  100% { transform: translateY(0); opacity: 1; }
}

/* Ensure map takes full space */
.leaflet-container {
  height: 100vh !important;
  width: 100vw !important;
}
</style>