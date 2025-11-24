<template>
  <nav class="bottom-nav">
    <router-link to="/" class="nav-item" :class="{ 'nav-item--active': $route.path === '/' }">
      <span class="nav-icon">🏠</span>
      <span class="nav-label">Menyu</span>
    </router-link>
    <router-link to="/restaurants" class="nav-item" :class="{ 'nav-item--active': $route.path === '/restaurants' }">
      <span class="nav-icon">🏪</span>
      <span class="nav-label">Restoranlar</span>
    </router-link>
    <router-link to="/cart" class="nav-item" :class="{ 'nav-item--active': $route.path === '/cart' }">
      <span class="nav-icon">🛒</span>
      <span class="nav-label">Savat</span>
      <span v-if="productItemCount > 0" class="cart-badge">{{ productItemCount }}</span>
    </router-link>
    <router-link to="/profile" class="nav-item" :class="{ 'nav-item--active': $route.path === '/profile' }">
      <span class="nav-icon">👤</span>
      <span class="nav-label">Profile</span>
    </router-link>
  </nav>
</template>

<script setup>
defineProps({
  productItemCount: {
    type: Number,
    default: 0
  }
})
</script>

<style scoped>
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: space-around;
  padding: 10px 0;
  box-shadow: 0 -2px 10px rgba(0,0,0,0.05);
  z-index: 1000;
}

.nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-decoration: none;
  color: #6c757d;
  font-size: 0.75rem;
  width: 25%;
  position: relative;
  transition: color 0.2s ease;
}

.nav-item--active,
.nav-item.router-link-exact-active {
  color: #28a745;
}

.nav-icon {
  font-size: 1.2rem;
  margin-bottom: 4px;
}

.nav-label {
  font-weight: 500;
}

.cart-badge {
  position: absolute;
  top: -2px;
  right: 8px;
  background: #dc3545;
  color: white;
  font-size: 0.7rem;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  border: 2px solid white;
}

/* Responsive Design */
@media (max-width: 480px) {
  .bottom-nav {
    padding: 8px 0;
  }

  .nav-icon {
    font-size: 1.1rem;
  }

  .cart-badge {
    top: -1px;
    right: 6px;
    width: 16px;
    height: 16px;
    font-size: 0.65rem;
  }
}
</style>