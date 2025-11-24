<template>
  <div class="admin-layout">
    <Sidebar :collapsed="sidebarCollapsed" @update:collapsed="sidebarCollapsed = $event" />
    
    <div class="main-content" :class="{ 'content-collapsed': sidebarCollapsed }">
      <div class="content-wrapper">
        <router-view />
      </div>
    </div>

    <!-- Mobile Overlay -->
    <div 
      v-if="isMobile && !sidebarCollapsed" 
      class="mobile-overlay"
      @click="sidebarCollapsed = true"
    ></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import Sidebar from './Sidebar.vue'

const sidebarCollapsed = ref(false)
const isMobile = ref(false)

const checkMobile = () => {
  isMobile.value = window.innerWidth < 768
  if (isMobile.value) {
    sidebarCollapsed.value = true
  }
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
})
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f7fafc;
}

.main-content {
  flex: 1;
  margin-left: 280px;
  transition: margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  min-height: 100vh;
  position: relative;
}

.content-collapsed {
  margin-left: 80px;
}

.content-wrapper {
  padding: 0;
  min-height: 100vh;
}

.mobile-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 999;
  backdrop-filter: blur(2px);
}

/* Responsive design */
@media (max-width: 768px) {
  .main-content {
    margin-left: 0 !important;
  }
  
  .content-collapsed {
    margin-left: 0;
  }
}

/* Smooth transitions */
.main-content {
  animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Custom scrollbar for main content */
.main-content ::-webkit-scrollbar {
  width: 8px;
}

.main-content ::-webkit-scrollbar-track {
  background: #f1f5f9;
}

.main-content ::-webkit-scrollbar-thumb {
  background: #cbd5e0;
  border-radius: 4px;
}

.main-content ::-webkit-scrollbar-thumb:hover {
  background: #a0aec0;
}
</style>