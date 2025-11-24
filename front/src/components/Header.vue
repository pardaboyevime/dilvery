<template>
  <header class="header">
    <div class="header-left">
      <h1>{{ pageTitle }}</h1>
    </div>
    <div class="header-right">
      <div class="user-info">
        <span class="user-name">Admin</span>
        <div class="user-avatar">A</div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const pageTitle = computed(() => {
  const titles = {
    '/categories': 'Kategoriyalar',
    '/products': 'Mahsulotlar',
    '/branches': 'Filiallar',
    '/analytics': 'Analitika'
  }
  return titles[route.path] || 'Admin Panel'
})
</script>

<style scoped>
.header {
  height: 70px;
  background-color: white;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-left h1 {
  color: #2c3e50;
  font-size: 1.5rem;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-name {
  color: #2c3e50;
  font-weight: 500;
}

.user-avatar {
  width: 40px;
  height: 40px;
  background-color: #3498db;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
}

@media (max-width: 768px) {
  .header {
    padding: 0 15px;
  }
  
  .header-left h1 {
    font-size: 1.2rem;
  }
}
</style>