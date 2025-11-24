<!-- src/components/ProductForm.vue -->
<template>
  <div class="product-form">
    <h3>{{ product ? 'Mahsulotni Tahrirlash' : 'Yangi Mahsulot Qo\'shish' }}</h3>
    <form @submit.prevent="handleSubmit">
      <div class="form-group">
        <label>Nomi (UZ)</label>
        <input v-model="form.name_uz" required maxlength="100" placeholder="Mahsulot nomi (UZ)" />
      </div>
      <div class="form-group">
        <label>Nomi (RU)</label>
        <input v-model="form.name_ru" required maxlength="100" placeholder="Mahsulot nomi (RU)" />
      </div>
      <div class="form-group">
        <label>Rasm URL</label>
        <input v-model="form.image_url" placeholder="https://example.com/image.jpg" />
      </div>
      <div class="form-group">
        <label>Kategoriya</label>
        <select v-model="form.category_id" required>
          <option value="" disabled>Kategoriyani tanlang</option>
          <option v-for="category in categories" :key="category.id" :value="category.id">
            {{ category.name_uz }}
          </option>
        </select>
      </div>
      <div class="form-group">
        <label>Tartib Raqami</label>
        <input v-model.number="form.order_index" type="number" min="0" max="999" required />
      </div>
      <div class="form-group">
        <label>Holati</label>
        <label>
          <input type="checkbox" v-model="form.is_active" />
          Faol
        </label>
      </div>
      <div class="form-actions">
        <button type="button" @click="$emit('cancel')" class="btn btn-secondary">Bekor qilish</button>
        <button type="submit" class="btn btn-primary">Saqlash</button>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';

defineProps({
  product: Object,
  categories: Array,
});

const emit = defineEmits(['save', 'cancel']);

const form = ref({
  name_uz: '',
  name_ru: '',
  image_url: '',
  category_id: '',
  order_index: 0,
  is_active: true,
});

watch(
  () => props.product,
  (newProduct) => {
    if (newProduct) {
      form.value = { ...newProduct, is_active: !!newProduct.is_active };
    } else {
      form.value = {
        name_uz: '',
        name_ru: '',
        image_url: '',
        category_id: '',
        order_index: 0,
        is_active: true,
      };
    }
  },
  { immediate: true }
);

const handleSubmit = () => {
  emit('save', { ...form.value });
};
</script>

<style scoped>
.product-form {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  margin-bottom: 1.5rem;
}

.product-form h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 1rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: #2d3748;
  margin-bottom: 0.25rem;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 0.875rem;
  color: #2d3748;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #4f46e5;
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
}

.btn {
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary {
  background: #4f46e5;
  color: white;
  border: none;
}

.btn-primary:hover {
  background: #4338ca;
}

.btn-secondary {
  background: #e5e7eb;
  color: #2d3748;
  border: none;
}

.btn-secondary:hover {
  background: #d1d5db;
}
</style>