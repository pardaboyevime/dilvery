<template>
  <div class="sidebar" :class="{ 'sidebar-collapsed': isCollapsed }">
    <!-- Logo Section -->
    <div class="sidebar-logo">
      <div class="logo-icon">🍔</div>
      <span v-if="!isCollapsed" class="logo-text">FastFood Admin</span>
      <button @click="toggleSidebar" class="sidebar-toggle">
        {{ isCollapsed ? '→' : '←' }}
      </button>
    </div>

    <!-- Navigation Menu -->
    <nav class="sidebar-nav">
      <div class="nav-section">
        <div class="section-label" v-if="!isCollapsed">ASOSIY MENYU</div>
        <ul class="nav-list">
          <li v-for="item in menuItems" :key="item.name">
            <router-link 
              :to="item.path" 
              class="nav-link"
              :class="{ 
                active: $route.path === item.path,
                'collapsed': isCollapsed
              }"
            >
              <span class="nav-icon">{{ item.icon }}</span>
              <span v-if="!isCollapsed" class="nav-text">{{ item.text }}</span>
              <span v-if="!isCollapsed && item.badge" class="nav-badge">{{ item.badge }}</span>
            </router-link>
          </li>
        </ul>
      </div>

      <!-- Quick Stats (Expanded only) -->
      <div v-if="!isCollapsed" class="sidebar-stats">
        <div class="stats-label">STATISTIKA</div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.categories }}</span>
          <span class="stat-label">Kategoriya</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ stats.products }}</span>
          <span class="stat-label">Mahsulot</span>
        </div>
      </div>
    </nav>

    <!-- User Profile -->
    <div class="sidebar-profile">
      <div class="profile-avatar">
        <span>👨‍💼</span>
      </div>
      <div v-if="!isCollapsed" class="profile-info">
        <span class="profile-name">Admin User</span>
        <span class="profile-role">Super Admin</span>
      </div>
      <button 
        @click="logout" 
        class="logout-btn"
        :title="isCollapsed ? 'Chiqish' : ''"
      >
        <span class="logout-icon">🚪</span>
        <span v-if="!isCollapsed" class="logout-text">Chiqish</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const isCollapsed = ref(false)

const stats = reactive({
  categories: 12,
  products: 45
})

const menuItems = [
  {
    name: 'categories',
    path: '/admin/categories',
    text: 'Kategoriyalar',
    icon: '📁',
    badge: '12'
  },
  {
    name: 'products',
    path: '/admin/products',
    text: 'Mahsulotlar',
    icon: '📦',
    badge: '45'
  },
  {
    name: 'branches',
    path: '/admin/branches',
    text: 'Filiallar',
    icon: '🏢',
    badge: '3'
  },
  {
    name: 'analytics',
    path: '/admin/analytics',
    text: 'Analitika',
    icon: '📊',
    badge: 'New'
  }
]

const toggleSidebar = () => {
  isCollapsed.value = !isCollapsed.value
}

const logout = () => {
  document.cookie = "token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;"
  router.push('/admin/login')
}
</script>

<style scoped>
.sidebar {
  width: 280px;
  height: 100vh;
  background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
  color: white;
  position: fixed;
  left: 0;
  top: 0;
  display: flex;
  flex-direction: column;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 4px 0 20px rgba(0, 0, 0, 0.1);
  z-index: 1000;
  overflow: hidden;
}

.sidebar-collapsed {
  width: 70px;
}

/* Logo Section */
.sidebar-logo {
  padding: 24px 20px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  position: relative;
}

.logo-icon {
  font-size: 28px;
  background: linear-gradient(135deg, #3498db, #9b59b6);
  border-radius: 12px;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(135deg, #3498db, #9b59b6);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.sidebar-toggle {
  position: absolute;
  right: 15px;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  width: 30px;
  height: 30px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.sidebar-toggle:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: scale(1.1);
}

/* Navigation */
.sidebar-nav {
  flex: 1;
  padding: 20px 0;
  overflow-y: auto;
}

.nav-section {
  margin-bottom: 25px;
}

.section-label {
  padding: 0 20px 10px;
  font-size: 11px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.5);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-link {
  display: flex;
  align-items: center;
  padding: 12px 20px;
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  transition: all 0.3s ease;
  position: relative;
  border-left: 3px solid transparent;
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border-left-color: #3498db;
}

.nav-link.active {
  background: linear-gradient(90deg, rgba(52, 152, 219, 0.2) 0%, transparent 100%);
  color: white;
  border-left-color: #3498db;
}

.nav-icon {
  font-size: 18px;
  margin-right: 12px;
  min-width: 24px;
  text-align: center;
}

.nav-text {
  flex: 1;
  font-weight: 500;
  font-size: 14px;
}

.nav-badge {
  background: #e74c3c;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 10px;
  font-weight: 600;
}

/* Collapsed state */
.sidebar-collapsed .nav-link {
  justify-content: center;
  padding: 15px 0;
}

.sidebar-collapsed .nav-icon {
  margin-right: 0;
  font-size: 20px;
}

/* Stats Section */
.sidebar-stats {
  padding: 20px;
  background: rgba(255, 255, 255, 0.05);
  margin: 20px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.stats-label {
  font-size: 11px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.5);
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 18px;
  font-weight: 700;
  color: #3498db;
}

.stat-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.7);
}

/* Profile Section */
.sidebar-profile {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(0, 0, 0, 0.2);
}

.profile-avatar {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #e74c3c, #e67e22);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.profile-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.profile-name {
  font-size: 14px;
  font-weight: 600;
  color: white;
}

.profile-role {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.6);
}

.logout-btn {
  background: rgba(231, 76, 60, 0.2);
  border: 1px solid rgba(231, 76, 60, 0.3);
  color: #e74c3c;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.3s ease;
  font-size: 12px;
}

.logout-btn:hover {
  background: rgba(231, 76, 60, 0.3);
  transform: translateY(-1px);
}

/* Scrollbar Styling */
.sidebar-nav::-webkit-scrollbar {
  width: 4px;
}

.sidebar-nav::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
}

.sidebar-nav::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
}

.sidebar-nav::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.5);
}

/* Mobile Responsive */
@media (max-width: 768px) {
  .sidebar {
    transform: translateX(-100%);
  }
  
  .sidebar.sidebar-mobile-open {
    transform: translateX(0);
  }
  
  .sidebar-collapsed {
    width: 280px;
  }
}
</style>