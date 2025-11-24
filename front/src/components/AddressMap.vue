<template>
  <div class="address-map-container">
    <!-- Map Container -->
    <div ref="mapContainer" class="map-container"></div>
    
    <!-- Controls -->
    <div class="map-controls">
      <button @click="getCurrentLocation" class="location-button">
        <span class="location-icon">📍</span>
        Joriy joylashuv
      </button>
    </div>

    <!-- Selected Address Info -->
    <div v-if="selectedAddress" class="selected-address-info">
      <h4>Tanlangan manzil:</h4>
      <p class="address-text">{{ selectedAddress.address }}</p>
      <p class="distance-info">
        Eng yaqin filial: {{ selectedAddress.nearestBranch?.name_uz }} 
        ({{ selectedAddress.nearestBranch?.distance.toFixed(1) }} km)
      </p>
    </div>

    <!-- Branches List -->
    <div class="branches-list">
      <h4>Filiallar (10km radiusda):</h4>
      <div 
        v-for="branch in nearbyBranches" 
        :key="branch.id"
        class="branch-item"
        :class="{ 'branch-item--nearby': branch.distance <= 10 }"
      >
        <div class="branch-info">
          <h5>{{ currentLang === 'ru' ? branch.name_ru : branch.name_uz }}</h5>
          <p>{{ currentLang === 'ru' ? branch.address_ru : branch.address_uz }}</p>
          <p class="branch-distance">{{ branch.distance.toFixed(1) }} km</p>
        </div>
        <div class="branch-status">
          <span v-if="branch.distance <= 10" class="status-available">✅ Yetkazib beriladi</span>
          <span v-else class="status-unavailable">❌ Yetkazib berilmaydi</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  currentLang: {
    type: String,
    default: 'uz'
  }
})

const emit = defineEmits(['address-selected'])

// Reactive state
const mapContainer = ref(null)
const map = ref(null)
const selectedAddress = ref(null)
const nearbyBranches = ref([])
const branches = ref([])
const userMarker = ref(null)
const branchMarkers = ref([])

// Load branches from API
const loadBranches = async () => {
  try {
    const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
    const response = await fetch(`${API_URL}/api/branches`)
    if (response.ok) {
      branches.value = await response.json()
    }
  } catch (error) {
    console.error('Error loading branches:', error)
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

// Find nearest branches
const findNearbyBranches = (userLat, userLon) => {
  return branches.value
    .map(branch => ({
      ...branch,
      distance: calculateDistance(userLat, userLon, branch.lat, branch.lon)
    }))
    .sort((a, b) => a.distance - b.distance)
}

// Initialize map
const initMap = () => {
  // Tashkent center coordinates
  const tashkentCenter = [41.2995, 69.2401]
  
  // Initialize Leaflet map
  map.value = L.map(mapContainer.value).setView(tashkentCenter, 12)

  // Add tile layer
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors'
  }).addTo(map.value)

  // Add branch markers
  addBranchMarkers()

  // Add click event to map
  map.value.on('click', onMapClick)
}

// Add branch markers to map
const addBranchMarkers = () => {
  // Clear existing markers
  branchMarkers.value.forEach(marker => map.value.removeLayer(marker))
  branchMarkers.value = []

  branches.value.forEach(branch => {
    const marker = L.marker([branch.lat, branch.lon])
      .addTo(map.value)
      .bindPopup(`
        <div class="branch-popup">
          <h4>${props.currentLang === 'ru' ? branch.name_ru : branch.name_uz}</h4>
          <p>${props.currentLang === 'ru' ? branch.address_ru : branch.address_uz}</p>
          <p>📞 ${branch.phone}</p>
          <p>🕒 ${branch.work_hours}</p>
        </div>
      `)
    
    branchMarkers.value.push(marker)
  })
}

// Map click handler
const onMapClick = (e) => {
  const { lat, lng } = e.latlng
  
  // Remove previous user marker
  if (userMarker.value) {
    map.value.removeLayer(userMarker.value)
  }

  // Add new user marker
  userMarker.value = L.marker([lat, lng])
    .addTo(map.value)
    .bindPopup('Sizning manzilingiz')
    .openPopup()

  // Find nearby branches
  const branchesWithDistance = findNearbyBranches(lat, lng)
  nearbyBranches.value = branchesWithDistance

  // Find nearest branch
  const nearestBranch = branchesWithDistance[0]

  // Get address using reverse geocoding (simplified)
  getAddressFromCoordinates(lat, lng, nearestBranch)
}

// Get address from coordinates
const getAddressFromCoordinates = async (lat, lng, nearestBranch) => {
  try {
    // Using OpenStreetMap Nominatim for reverse geocoding
    const response = await fetch(
      `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}&zoom=18&addressdetails=1`
    )
    
    if (response.ok) {
      const data = await response.json()
      const address = data.display_name || `${lat.toFixed(6)}, ${lng.toFixed(6)}`
      
      selectedAddress.value = {
        lat,
        lon: lng,
        address,
        nearestBranch
      }

      emit('address-selected', selectedAddress.value)
    }
  } catch (error) {
    console.error('Error getting address:', error)
    // Fallback address
    const address = `${lat.toFixed(6)}, ${lng.toFixed(6)}`
    selectedAddress.value = {
      lat,
      lon: lng,
      address,
      nearestBranch
    }
    emit('address-selected', selectedAddress.value)
  }
}

// Get current location
const getCurrentLocation = () => {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords
        map.value.setView([latitude, longitude], 15)
        
        // Simulate click on current location
        const event = {
          latlng: L.latLng(latitude, longitude)
        }
        onMapClick(event)
      },
      (error) => {
        console.error('Error getting location:', error)
        alert('Joylashuvni olishda xatolik yuz berdi')
      }
    )
  } else {
    alert('Brauzeringiz joylashuvni qo\'llab-quvvatlamaydi')
  }
}

// Lifecycle
onMounted(async () => {
  await loadBranches()
  initMap()
})

onUnmounted(() => {
  if (map.value) {
    map.value.remove()
  }
})
</script>

<style scoped>
.address-map-container {
  height: 600px;
  display: flex;
  flex-direction: column;
}

.map-container {
  flex: 1;
  height: 300px;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 16px;
}

.map-controls {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.location-button {
  background: #28a745;
  color: white;
  border: none;
  padding: 10px 16px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  transition: all 0.2s ease;
}

.location-button:hover {
  background: #218838;
  transform: translateY(-1px);
}

.selected-address-info {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 16px;
  border-left: 4px solid #28a745;
}

.selected-address-info h4 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 1rem;
}

.address-text {
  margin: 0 0 8px 0;
  color: #666;
  font-weight: 500;
}

.distance-info {
  margin: 0;
  color: #28a745;
  font-size: 0.9rem;
  font-weight: 600;
}

.branches-list {
  max-height: 200px;
  overflow-y: auto;
}

.branches-list h4 {
  margin: 0 0 12px 0;
  color: #333;
  font-size: 1rem;
}

.branch-item {
  background: white;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 8px;
  transition: all 0.2s ease;
}

.branch-item--nearby {
  border-color: #28a745;
  background: #f8fff9;
}

.branch-info h5 {
  margin: 0 0 4px 0;
  color: #333;
  font-size: 0.9rem;
}

.branch-info p {
  margin: 0 0 4px 0;
  color: #666;
  font-size: 0.8rem;
}

.branch-distance {
  color: #28a745;
  font-weight: 600;
  font-size: 0.8rem;
}

.branch-status {
  margin-top: 8px;
}

.status-available {
  color: #28a745;
  font-weight: 600;
  font-size: 0.8rem;
}

.status-unavailable {
  color: #dc3545;
  font-weight: 600;
  font-size: 0.8rem;
}

/* Leaflet popup styles */
:deep(.branch-popup) {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

:deep(.branch-popup h4) {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 1rem;
}

:deep(.branch-popup p) {
  margin: 4px 0;
  color: #666;
  font-size: 0.9rem;
}
</style>