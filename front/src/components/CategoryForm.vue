<template>
  <div class="modal-overlay" @click.self="$emit('cancel')">
    <div class="modal-content">
      <div class="modal-header">
        <h3>{{ editingCategory ? 'Kategoriyani Tahrirlash' : 'Yangi Kategoriya' }}</h3>
        <button @click="$emit('cancel')" class="close-btn">×</button>
      </div>
      
      <form @submit.prevent="handleSubmit" class="category-form">
        <div class="form-group">
          <label>Nomi (UZ)</label>
          <input 
            v-model="formData.name_uz" 
            type="text" 
            required 
            placeholder="Kategoriya nomi o'zbekcha"
          >
        </div>
        
        <div class="form-group">
          <label>Название (RU)</label>
          <input 
            v-model="formData.name_ru" 
            type="text" 
            required 
            placeholder="Название категории на русском"
          >
        </div>
        
        <div class="form-group">
          <label>Tartib raqami</label>
          <input 
            v-model="formData.order_index" 
            type="number" 
            required 
            min="0"
          >
        </div>
        
        <div class="form-group">
          <label>Rasm URL</label>
          <input 
            v-model="formData.image_url" 
            type="url" 
            placeholder="https://example.com/image.jpg"
          >
        </div>
        
        <div class="form-group">
          <label class="checkbox-label">
            <input 
              v-model="formData.is_active" 
              type="checkbox" 
              true-value="1" 
              false-value="0"
            >
            <span class="checkmark"></span>
            Faol kategoriya
          </label>
        </div>
        
        <div class="form-actions">
          <button type="button" @click="$emit('cancel')" class="btn btn-secondary">
            Bekor qilish
          </button>
          <button type="submit" class="btn btn-primary">
            {{ editingCategory ? 'Saqlash' : 'Qo\'shish' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  category: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['save', 'cancel'])

const formData = ref({
  name_uz: '',
  name_ru: '',
  order_index: 0,
  image_url: '',
  is_active: 1
})

// Agar kategoriya tahrirlanayotgan bo'lsa, formani to'ldirish
watch(() => props.category, (newCategory) => {
  if (newCategory) {
    formData.value = { ...newCategory }
  } else {
    // Yangi kategoriya - formani tozalash
    formData.value = {
      name_uz: '',
      name_ru: '',
      order_index: 0,
      image_url: '',
      is_active: 1
    }
  }
}, { immediate: true })

const handleSubmit = () => {
  emit('save', formData.value)
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 10px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e1e5e9;
}

.modal-header h3 {
  color: #2c3e50;
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #7f8c8d;
  padding: 5px;
}

.close-btn:hover {
  color: #e74c3c;
}

.category-form {
  padding: 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  color: #2c3e50;
  font-weight: 500;
}

.form-group input[type="text"],
.form-group input[type="number"],
.form-group input[type="url"] {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 5px;
  font-size: 1rem;
  transition: border-color 0.3s ease;
}

.form-group input:focus {
  outline: none;
  border-color: #3498db;
}

.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-weight: normal;
}

.checkbox-label input {
  margin-right: 10px;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 30px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.btn-primary {
  background-color: #3498db;
  color: white;
}

.btn-primary:hover {
  background-color: #2980b9;
}

.btn-secondary {
  background-color: #95a5a6;
  color: white;
}

.btn-secondary:hover {
  background-color: #7f8c8d;
}
</style>