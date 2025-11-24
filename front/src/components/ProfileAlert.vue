<template>
  <div v-if="show && !isComplete" class="profile-alert">
    <div class="alert-content">
      <span class="alert-text">Iltimos, shaxsiy ma'lumotlaringizni to'liq kiriting</span>
      <router-link to="/profile/edit" class="alert-button">Tahrirlash</router-link>
      <button @click="$emit('dismiss')" class="alert-close">×</button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  show: {
    type: Boolean,
    default: false
  },
  isComplete: {
    type: Boolean,
    default: false
  }
})

defineEmits(['dismiss'])
</script>

<style scoped>
.profile-alert {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background: linear-gradient(135deg, #ff6b6b, #ee5a52);
  color: white;
  padding: 12px 16px;
  z-index: 1000;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  animation: slideDown 0.3s ease-out;
}

@keyframes slideDown {
  from {
    transform: translateY(-100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.alert-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  max-width: 500px;
  margin: 0 auto;
  gap: 12px;
}

.alert-text {
  flex: 1;
  font-size: 0.9rem;
  font-weight: 500;
  line-height: 1.4;
}

.alert-button {
  background: rgba(255, 255, 255, 0.2);
  color: white;
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 6px 12px;
  border-radius: 6px;
  text-decoration: none;
  font-size: 0.85rem;
  font-weight: 500;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.alert-button:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-1px);
}

.alert-close {
  background: none;
  border: none;
  color: white;
  font-size: 1.2rem;
  cursor: pointer;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background-color 0.2s ease;
}

.alert-close:hover {
  background: rgba(255, 255, 255, 0.1);
}

/* Responsive Design */
@media (max-width: 480px) {
  .profile-alert {
    padding: 10px 12px;
  }
  
  .alert-content {
    gap: 8px;
  }
  
  .alert-text {
    font-size: 0.85rem;
  }
  
  .alert-button {
    padding: 5px 10px;
    font-size: 0.8rem;
  }
}
</style>