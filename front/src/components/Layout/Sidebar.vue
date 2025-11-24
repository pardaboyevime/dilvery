<template>
  <div class="sidebar" :class="{ 'sidebar-collapsed': collapsed }">
    <div class="logo" @click="toggleSidebar">
      <div class="logo-icon">
        <el-icon size="24"><Shop /></el-icon>
      </div>
      <h2 class="logo-text" v-show="!collapsed">EVOS Admin</h2>
      <div class="collapse-icon">
        <el-icon><DArrowLeft v-if="!collapsed" /><DArrowRight v-else /></el-icon>
      </div>
    </div>
    
    <div class="sidebar-content">
      <el-menu
        :default-active="currentRoute"
        class="sidebar-menu"
        background-color="#1a1f36"
        text-color="#a0aec0"
        active-text-color="#4299e1"
        :collapse="collapsed"
        router
        unique-opened
      >
        <!-- Dashboard -->
        <el-menu-item index="/">
          <el-icon><Odometer /></el-icon>
          <span>Dashboard</span>
        </el-menu-item>

        <!-- Categories -->
        <el-menu-item index="/categories">
          <el-icon><FolderOpened /></el-icon>
          <span>Categories</span>
          <el-badge v-if="categoriesCount > 0" :value="categoriesCount" class="menu-badge" />
        </el-menu-item>

        <!-- Products -->
        <el-menu-item index="/products">
          <el-icon><Goods /></el-icon>
          <span>Products</span>
        </el-menu-item>

        <!-- Branches -->
        <el-menu-item index="/branches">
          <el-icon><OfficeBuilding /></el-icon>
          <span>Branches</span>
        </el-menu-item>

        <!-- Analytics -->
        <el-menu-item index="/analytics">
          <el-icon><DataAnalysis /></el-icon>
          <span>Analytics</span>
        </el-menu-item>

        <!-- Orders -->
        <el-menu-item index="/orders">
          <el-icon><ShoppingCart /></el-icon>
          <span>Orders</span>
          <el-badge v-if="pendingOrders > 0" :value="pendingOrders" class="menu-badge" type="danger" />
        </el-menu-item>

        <!-- Banners -->
        <el-menu-item index="/banners">
          <el-icon><Picture /></el-icon>
          <span>Banners</span>
        </el-menu-item>
      </el-menu>

      <!-- User Section -->
      <div class="user-section" v-show="!collapsed">
        <div class="user-info">
          <el-avatar :size="40" :src="userAvatar" class="user-avatar">
            <el-icon><User /></el-icon>
          </el-avatar>
          <div class="user-details">
            <div class="user-name">{{ userName }}</div>
            <div class="user-role">{{ userRole }}</div>
          </div>
        </div>
        <el-button 
          class="logout-btn" 
          type="danger" 
          text 
          :icon="SwitchButton"
          @click="handleLogout"
        >
          Logout
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  Odometer,
  FolderOpened,
  Goods,
  OfficeBuilding,
  DataAnalysis,
  ShoppingCart,
  Picture,
  User,
  SwitchButton,
  Shop,
  DArrowLeft,
  DArrowRight
} from '@element-plus/icons-vue'

const props = defineProps({
  collapsed: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:collapsed'])

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const categoriesCount = ref(12) // API dan olinadi
const pendingOrders = ref(5) // API dan olinadi

const currentRoute = computed(() => route.path)

const userAvatar = computed(() => authStore.admin?.avatar || '')
const userName = computed(() => authStore.admin?.name || 'Admin')
const userRole = computed(() => authStore.admin?.role || 'Administrator')

const toggleSidebar = () => {
  emit('update:collapsed', !props.collapsed)
}

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

onMounted(() => {
  // Stats larni API dan olish
})
</script>

<style scoped>
.sidebar {
  width: 280px;
  height: 100vh;
  background: linear-gradient(180deg, #1a1f36 0%, #2d3748 100%);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  border-right: 1px solid #2d3748;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 1000;
  overflow: hidden;
}

.sidebar-collapsed {
  width: 80px;
}

.logo {
  height: 70px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  border-bottom: 1px solid #2d3748;
  background: rgba(26, 31, 54, 0.95);
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.logo:hover {
  background: rgba(45, 55, 72, 0.8);
}

.logo-icon {
  color: #4299e1;
  margin-right: 12px;
  flex-shrink: 0;
}

.logo-text {
  color: #fff;
  margin: 0;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.5px;
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
}

.collapse-icon {
  color: #a0aec0;
  transition: transform 0.3s ease;
}

.logo:hover .collapse-icon {
  color: #fff;
}

.sidebar-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.sidebar-menu {
  border: none;
  flex: 1;
  background: transparent !important;
  padding: 16px 8px;
}

.sidebar-menu .el-menu-item {
  height: 52px;
  line-height: 52px;
  margin: 4px 0;
  border-radius: 12px;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.sidebar-menu .el-menu-item:before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  height: 100%;
  width: 3px;
  background: #4299e1;
  transform: scaleY(0);
  transition: transform 0.3s ease;
}

.sidebar-menu .el-menu-item:hover {
  background: rgba(66, 153, 225, 0.1) !important;
  color: #fff !important;
  transform: translateX(4px);
}

.sidebar-menu .el-menu-item:hover:before {
  transform: scaleY(1);
}

.sidebar-menu .el-menu-item.is-active {
  background: rgba(66, 153, 225, 0.15) !important;
  color: #4299e1 !important;
  font-weight: 600;
}

.sidebar-menu .el-menu-item.is-active:before {
  transform: scaleY(1);
}

.sidebar-menu .el-icon {
  font-size: 20px;
  margin-right: 12px;
  transition: transform 0.3s ease;
}

.sidebar-menu .el-menu-item:hover .el-icon {
  transform: scale(1.1);
}

.menu-badge {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
}

.user-section {
  padding: 20px;
  border-top: 1px solid #2d3748;
  background: rgba(26, 31, 54, 0.8);
}

.user-info {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.user-avatar {
  margin-right: 12px;
  border: 2px solid #4299e1;
}

.user-details {
  flex: 1;
}

.user-name {
  color: #fff;
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 2px;
}

.user-role {
  color: #a0aec0;
  font-size: 12px;
}

.logout-btn {
  width: 100%;
  justify-content: center;
  border: 1px solid #e53e3e;
  color: #e53e3e;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: #e53e3e;
  color: #fff;
  transform: translateY(-1px);
}

/* Scrollbar styling */
.sidebar-menu ::-webkit-scrollbar {
  width: 4px;
}

.sidebar-menu ::-webkit-scrollbar-track {
  background: #2d3748;
}

.sidebar-menu ::-webkit-scrollbar-thumb {
  background: #4a5568;
  border-radius: 2px;
}

.sidebar-menu ::-webkit-scrollbar-thumb:hover {
  background: #718096;
}

/* Responsive design */
@media (max-width: 768px) {
  .sidebar {
    transform: translateX(-100%);
    width: 280px;
  }
  
  .sidebar.mobile-open {
    transform: translateX(0);
  }
  
  .sidebar-collapsed {
    width: 280px;
  }
}

/* Animation for menu items */
@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.sidebar-menu .el-menu-item {
  animation: slideIn 0.3s ease forwards;
}

.sidebar-menu .el-menu-item:nth-child(1) { animation-delay: 0.1s; }
.sidebar-menu .el-menu-item:nth-child(2) { animation-delay: 0.15s; }
.sidebar-menu .el-menu-item:nth-child(3) { animation-delay: 0.2s; }
.sidebar-menu .el-menu-item:nth-child(4) { animation-delay: 0.25s; }
.sidebar-menu .el-menu-item:nth-child(5) { animation-delay: 0.3s; }
.sidebar-menu .el-menu-item:nth-child(6) { animation-delay: 0.35s; }
.sidebar-menu .el-menu-item:nth-child(7) { animation-delay: 0.4s; }
</style>