<!-- src/views/Products.vue -->
<template>
  <div class="admin-wrapper">
    <Sidebar @toggle="isSidebarCollapsed = !isSidebarCollapsed" />
    
    <div class="main-content" :class="{ 'content-expanded': !isSidebarCollapsed }">
      <div class="products-container">
        <!-- Header -->
        <div class="page-header">
          <div class="header-content">
            <h1>🛒 Mahsulotlar Boshqaruvi</h1>
            <p>Barcha mahsulotlarni boshqaring va tahrirlang</p>
          </div>
          <button @click="openModal" class="btn btn-primary add-btn">
            <span class="btn-icon">+</span>
            Yangi Mahsulot
          </button>
        </div>

        <!-- Filters and Stats -->
        <div class="filters-and-stats">
          <div class="filters">
            <select v-model="selectedCategory" @change="fetchProducts" class="filter-select">
              <option value="">Barcha Kategoriyalar</option>
              <option v-for="category in categories" :key="category.id" :value="category.id">
                {{ category.name_uz }}
              </option>
            </select>
            <input
              v-model="searchText"
              placeholder="Mahsulot qidirish..."
              class="search-input"
              @input="fetchProductsDebounced"
            />
          </div>
          <div class="stats-cards">
            <div class="stat-card">
              <div class="stat-icon">🛒</div>
              <div class="stat-info">
                <span class="stat-number">{{ products.length }}</span>
                <span class="stat-label">Jami Mahsulot</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">✅</div>
              <div class="stat-info">
                <span class="stat-number">{{ activeProducts }}</span>
                <span class="stat-label">Faol Mahsulot</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Modal -->
        <div v-if="showAddForm" class="modal-backdrop">
          <div class="modal">
            <div class="modal-content">
              <div class="modal-header">
                <h3>{{ editingProduct ? 'Mahsulotni Tahrirlash' : 'Yangi Mahsulot Qo\'shish' }}</h3>
                <button @click="closeModal" class="modal-close">×</button>
              </div>
              <form @submit.prevent="handleSubmit" class="modal-form">
                <div class="form-group">
                  <label>Nomi (UZ)</label>
                  <input v-model="form.name_uz" required maxlength="100" placeholder="Mahsulot nomi (UZ)" />
                </div>
                <div class="form-group">
                  <label>Nomi (RU)</label>
                  <input v-model="form.name_ru" required maxlength="100" placeholder="Mahsulot nomi (RU)" />
                </div>
                <div class="form-group">
                  <label>Tavsif (UZ)</label>
                  <textarea v-model="form.description_uz" maxlength="500" placeholder="Mahsulot tavsifi (UZ)" />
                </div>
                <div class="form-group">
                  <label>Tavsif (RU)</label>
                  <textarea v-model="form.description_ru" maxlength="500" placeholder="Mahsulot tavsifi (RU)" />
                </div>
                <div class="form-group">
                  <label>Narxi</label>
                  <input v-model.number="form.price" type="number" min="0" step="0.01" required placeholder="Mahsulot narxi" />
                </div>
                <div class="form-group">
                  <label>Aksiya Narxi (Ixtiyoriy)</label>
                  <input v-model.number="form.sale_price" type="number" min="0" step="0.01" placeholder="Aksiya narxi" />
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
                <div class="form-group checkbox-group">
                  <label class="checkbox-label">
                    <input type="checkbox" v-model="form.is_active" />
                    <span class="checkmark"></span>
                    Faol
                  </label>
                </div>
                <div class="form-actions">
                  <button type="button" @click="closeModal" class="btn btn-secondary">Bekor qilish</button>
                  <button type="submit" class="btn btn-primary">
                    {{ editingProduct ? 'Yangilash' : 'Qo\'shish' }}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="loading-state">
          <div class="spinner-large"></div>
          <p>Mahsulotlar yuklanmoqda...</p>
        </div>

        <!-- Error -->
        <div v-if="error" class="error-state">
          <div class="error-icon">⚠️</div>
          <div class="error-content">
            <h3>Xatolik yuz berdi</h3>
            <p>{{ error }}</p>
            <button @click="fetchProducts" class="btn btn-primary">Qayta urinish</button>
          </div>
        </div>

        <!-- Empty -->
        <div v-if="!loading && !error && products.length === 0" class="empty-state">
          <div class="empty-icon">🛒</div>
          <h3>Hozircha mahsulotlar mavjud emas</h3>
          <p>Birinchi mahsulotni qo'shish uchun quyidagi tugmani bosing</p>
          <button @click="openModal" class="btn btn-primary">
            + Mahsulot Qo'shish
          </button>
        </div>

        <!-- Products Grid -->
        <div v-if="!loading && products.length > 0" class="products-grid">
          <div 
            class="product-card" 
            v-for="product in products" 
            :key="product.id"
            :class="{ 'inactive': !product.is_active }"
          >
            <div class="card-header">
              <div class="product-image">
                <img
                  :src="product.image_url"
                  :alt="product.name_uz"
                  v-if="product.image_url && isValidImage(product.image_url)"
                  @error="handleImageError"
                />
                <div class="no-image" v-else>
                  <span>📷</span>
                </div>
              </div>
              <div class="product-badge" :class="getProductBadge(product.order_index)">
                #{{ product.order_index }}
              </div>
            </div>

            <div class="card-body">
              <h3 class="product-name">{{ product.name_uz }}</h3>
              <p class="product-name-ru">{{ product.name_ru }}</p>
              <p class="product-category">
                Kategoriya: {{ getCategoryName(product.category_id) }}
              </p>
              <p class="product-price">
                Narxi: {{ product.price.toFixed(2) }} UZS
              </p>
              <p v-if="product.sale_price" class="product-sale-price">
                Aksiya Narxi: {{ product.sale_price.toFixed(2) }} UZS
              </p>
              
              <div class="product-meta">
                <span class="meta-item">
                  <span class="meta-icon">🔄</span>
                  {{ product.order_index }}-o'rin
                </span>
                <span class="meta-item status" :class="{ active: product.is_active }">
                  <span class="meta-icon">{{ product.is_active ? '✅' : '❌' }}</span>
                  {{ product.is_active ? 'Faol' : 'Nofaol' }}
                </span>
              </div>
            </div>

            <div class="card-actions">
              <button @click="editProduct(product)" class="btn-action btn-edit" title="Tahrirlash">
                <span class="action-icon">✏️</span>
                <span class="action-text">Tahrirlash</span>
              </button>
              
              <button 
                @click="toggleProductStatus(product)" 
                class="btn-action btn-status"
                :class="{ 'btn-inactive': !product.is_active }"
                :title="product.is_active ? 'Nofaollashtirish' : 'Faollashtirish'"
              >
                <span class="action-icon">{{ product.is_active ? '🚫' : '✅' }}</span>
                <span class="action-text">
                  {{ product.is_active ? 'Nofaol' : 'Faol' }}
                </span>
              </button>
              
              <button 
                @click="deleteProduct(product.id)" 
                class="btn-action btn-delete"
                title="O'chirish"
              >
                <span class="action-icon">🗑️</span>
                <span class="action-text">O'chirish</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import { debounce } from 'lodash';
import Sidebar from '../components/Sidebar.vue';

const router = useRouter();
const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const products = ref([]);
const categories = ref([]);
const loading = ref(false);
const error = ref(null);
const showAddForm = ref(false);
const editingProduct = ref(null);
const isSidebarCollapsed = ref(false);
const selectedCategory = ref('');
const searchText = ref('');

const form = ref({
  name_uz: '',
  name_ru: '',
  description_uz: null,
  description_ru: null,
  price: 0,
  sale_price: null,
  image_url: null,
  category_id: '',
  order_index: 0,
  is_active: true,
  options: [],
});

// Computed properties
const activeProducts = computed(() => 
  products.value.filter(prod => prod.is_active).length
);

// Get token from cookie
function getTokenFromCookie() {
  const match = document.cookie.match(/(^| )token=([^;]+)/);
  return match ? match[2] : null;
}

// Check token
function checkAuth() {
  const token = getTokenFromCookie();
  if (!token) {
    router.push('/admin/login');
    return null;
  }
  return token;
}

// Fetch categories for filter dropdown
const fetchCategories = async () => {
  const token = checkAuth();
  if (!token) return;

  try {
    const res = await fetch(`${API_URL}/api/categories`, {
      headers: { Authorization: `Bearer ${token}` },
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) throw new Error(`Kategoriyalarni olishda xato: ${res.status}`);
    categories.value = await res.json();
  } catch (err) {
    error.value = err.message;
  }
};

// Fetch products
const fetchProducts = async () => {
  loading.value = true;
  error.value = null;

  const token = checkAuth();
  if (!token) return;

  try {
    const params = new URLSearchParams();
    if (selectedCategory.value) params.append('category_id', selectedCategory.value);
    if (searchText.value) params.append('search', searchText.value);

    const res = await fetch(`${API_URL}/api/products?${params.toString()}`, {
      headers: { Authorization: `Bearer ${token}` },
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) throw new Error(`Mahsulotlarni olishda xato: ${res.status}`);
    products.value = await res.json();
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
};

const fetchProductsDebounced = debounce(fetchProducts, 300);

// Logout helper
function logout() {
  document.cookie = 'token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;';
  alert('Sessiya tugagan. Qayta tizimga kiring.');
  router.push('/admin/login');
}

// CRUD Operations
const createProduct = async (data) => {
  const token = checkAuth();
  if (!token) return;

  const payload = {
    ...data,
    options: data.options || [],
  };

  try {
    const res = await fetch(`${API_URL}/api/products`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) {
      const errorData = await res.json();
      throw new Error(errorData.detail || `Yaratishda xato: ${res.status}`);
    }

    return await res.json();
  } catch (err) {
    throw new Error(err.message);
  }
};

const updateProduct = async (id, data) => {
  const token = checkAuth();
  if (!token) return;

  const payload = {
    ...data,
    options: data.options || [],
  };

  try {
    const res = await fetch(`${API_URL}/api/products/${id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) {
      const errorData = await res.json();
      throw new Error(errorData.detail || `Yangilashda xato: ${res.status}`);
    }

    return await res.json();
  } catch (err) {
    throw new Error(err.message);
  }
};

const deleteProductFromAPI = async (id) => {
  const token = checkAuth();
  if (!token) return;

  try {
    const res = await fetch(`${API_URL}/api/products/${id}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` },
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) {
      const errorData = await res.json();
      throw new Error(errorData.detail || `O'chirishda xato: ${res.status}`);
    }

    return true;
  } catch (err) {
    throw new Error(err.message);
  }
};

// UI Handlers
const openModal = () => {
  console.log('Opening modal');
  showAddForm.value = true;
  if (!editingProduct.value) {
    resetForm();
  }
};

const closeModal = () => {
  console.log('Closing modal');
  showAddForm.value = false;
  editingProduct.value = null;
  resetForm();
};

const handleSubmit = async () => {
  try {
    const data = {
      name_uz: form.value.name_uz,
      name_ru: form.value.name_ru,
      description_uz: form.value.description_uz || null,
      description_ru: form.value.description_ru || null,
      price: form.value.price,
      sale_price: form.value.sale_price || null,
      image_url: form.value.image_url || null,
      category_id: form.value.category_id,
      order_index: form.value.order_index,
      is_active: form.value.is_active,
      options: form.value.options || [],
    };

    if (editingProduct.value) {
      const updated = await updateProduct(editingProduct.value.id, data);
      const i = products.value.findIndex((p) => p.id === editingProduct.value.id);
      if (i !== -1) products.value[i] = updated;
    } else {
      const newProd = await createProduct(data);
      if (newProd) products.value.push(newProd);
    }
    closeModal();
  } catch (err) {
    alert(`Xato: ${err.message}`);
  }
};

const editProduct = (prod) => {
  console.log('Editing product:', prod);
  editingProduct.value = { ...prod };
  form.value = {
    name_uz: prod.name_uz || '',
    name_ru: prod.name_ru || '',
    description_uz: prod.description_uz || null,
    description_ru: prod.description_ru || null,
    price: prod.price || 0,
    sale_price: prod.sale_price || null,
    image_url: prod.image_url || null,
    category_id: prod.category_id || '',
    order_index: prod.order_index || 0,
    is_active: !!prod.is_active,
    options: prod.options || [],
  };
  openModal();
};

const toggleProductStatus = async (prod) => {
  try {
    const updated = await updateProduct(prod.id, {
      ...prod,
      is_active: !prod.is_active,
    });
    const i = products.value.findIndex((p) => p.id === prod.id);
    if (i !== -1) products.value[i] = updated;
  } catch (err) {
    alert(`Status xatosi: ${err.message}`);
  }
};

const deleteProduct = async (id) => {
  if (!confirm("Rostan ham o'chirmoqchimisiz?")) return;
  try {
    await deleteProductFromAPI(id);
    products.value = products.value.filter((p) => p.id !== id);
  } catch (err) {
    alert(`O'chirishda xato: ${err.message}`);
  }
};

// Helper Functions
const isValidImage = (url) => url && (url.startsWith('http') || url.startsWith('data:image'));

const handleImageError = (e) => {
  e.target.style.display = 'none';
//   e.target.nextElementSibling?.style.display = 'flex';
};

const getProductBadge = (order) => {
  if (order <= 3) return 'badge-primary';
  if (order <= 6) return 'badge-secondary';
  return 'badge-tertiary';
};

const getCategoryName = (categoryId) => {
  const category = categories.value.find(cat => cat.id === categoryId);
  return category ? category.name_uz : 'Noma\'lum';
};

const resetForm = () => {
  form.value = {
    name_uz: '',
    name_ru: '',
    description_uz: null,
    description_ru: null,
    price: 0,
    sale_price: null,
    image_url: null,
    category_id: '',
    order_index: 0,
    is_active: true,
    options: [],
  };
};

// Lifecycle
onMounted(() => {
  const token = getTokenFromCookie();
  if (!token) {
    router.push('/admin/login');
  } else {
    fetchCategories();
    fetchProducts();
  }
});

// Watch search and category changes
watch([selectedCategory, searchText], () => {
  fetchProductsDebounced();
});
</script>

<style scoped>
/* Main Layout */
.admin-wrapper {
  display: flex;
  min-height: 100vh;
  background: #f8fafc;
  position: relative;
}

.main-content {
  flex: 1;
  margin-left: 280px;
  transition: margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow-x: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
}

.content-expanded {
  margin-left: 70px;
}

.products-container {
  padding: 1.5rem;
  max-width: 1400px;
  margin: 0 auto;
  flex: 1;
  overflow-y: auto;
  max-height: calc(100vh - 50px);
  position: relative;
}

/* Header */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.5rem;
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.header-content h1 {
  font-size: 1.75rem;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.header-content p {
  color: #6b7280;
  font-size: 1rem;
}

.add-btn {
  background: #4f46e5;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.add-btn:hover {
  background: #4338ca;
  transform: translateY(-2px);
}

.btn-icon {
  font-size: 1rem;
}

/* Filters and Stats */
.filters-and-stats {
  margin-bottom: 1.5rem;
}

.filters {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.filter-select,
.search-input {
  padding: 0.75rem;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 0.875rem;
  color: #2d3748;
  background: white;
  min-width: 200px;
  flex: 1;
}

.filter-select:focus,
.search-input:focus {
  outline: none;
  border-color: #4f46e5;
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1rem;
}

.stat-card {
  background: white;
  padding: 1.25rem;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  display: flex;
  align-items: center;
  gap: 0.75rem;
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 1.5rem;
  background: #4f46e5;
  border-radius: 8px;
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-number {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2d3748;
}

.stat-label {
  font-size: 0.875rem;
  color: #6b7280;
  font-weight: 500;
}

/* Modal - Fixed Styles */
.modal-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10000;
  backdrop-filter: blur(2px);
}

.modal {
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
  background: white;
  border-radius: 12px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  animation: modal-appear 0.3s ease-out;
}

.modal-content {
  padding: 0;
  position: relative;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 1.5rem 0;
  margin-bottom: 1rem;
}

.modal-header h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.modal-close {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: #6b7280;
  cursor: pointer;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.2s ease;
}

.modal-close:hover {
  background: #f3f4f6;
  color: #374151;
}

.modal-form {
  padding: 0 1.5rem 1.5rem;
}

.form-group {
  margin-bottom: 1.25rem;
}

.form-group label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: #374151;
  margin-bottom: 0.5rem;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 0.875rem;
  color: #374151;
  background: white;
  transition: all 0.2s ease;
}

.form-group textarea {
  resize: vertical;
  min-height: 100px;
  max-height: 200px;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #4f46e5;
  box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
}

.checkbox-group {
  display: flex;
  align-items: center;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  cursor: pointer;
  font-weight: 500;
  color: #374151;
}

.checkbox-label input[type="checkbox"] {
  width: auto;
  margin: 0;
}

.checkmark {
  width: 1.25rem;
  height: 1.25rem;
  border: 2px solid #d1d5db;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.checkbox-label input[type="checkbox"]:checked + .checkmark {
  background: #4f46e5;
  border-color: #4f46e5;
}

.checkbox-label input[type="checkbox"]:checked + .checkmark::after {
  content: '✓';
  color: white;
  font-size: 0.75rem;
  font-weight: bold;
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  justify-content: flex-end;
  margin-top: 2rem;
  padding-top: 1rem;
  border-top: 1px solid #e5e7eb;
}

.btn {
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  border: none;
  transition: all 0.2s ease;
  font-size: 0.875rem;
}

.btn-primary {
  background: #4f46e5;
  color: white;
}

.btn-primary:hover {
  background: #4338ca;
  transform: translateY(-1px);
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover {
  background: #e5e7eb;
}

/* Products Grid */
.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.25rem;
  padding-bottom: 1rem;
}

.product-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  border: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
}

.product-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.08);
}

.product-card.inactive {
  opacity: 0.7;
  background: #f9fafb;
}

.card-header {
  position: relative;
  padding: 1rem;
}

.product-image {
  width: 100%;
  height: 140px;
  border-radius: 8px;
  overflow: hidden;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-image {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  color: #9ca3af;
}

.product-badge {
  position: absolute;
  top: 1rem;
  right: 1rem;
  padding: 0.375rem 0.75rem;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  color: white;
}

.badge-primary { background: #ef4444; }
.badge-secondary { background: #3b82f6; }
.badge-tertiary { background: #10b981; }

.card-body {
  padding: 1rem;
  flex: 1;
}

.product-name {
  font-size: 1rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 0.25rem;
  line-height: 1.4;
}

.product-name-ru {
  font-size: 0.875rem;
  color: #6b7280;
  margin-bottom: 0.5rem;
  line-height: 1.4;
}

.product-category,
.product-price,
.product-sale-price {
  font-size: 0.875rem;
  color: #6b7280;
  margin-bottom: 0.5rem;
}

.product-sale-price {
  color: #ef4444;
}

.product-meta {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.75rem;
  color: #6b7280;
  background: #f3f4f6;
  padding: 0.375rem 0.75rem;
  border-radius: 6px;
}

.meta-item.status.active {
  background: #d1fae5;
  color: #065f46;
}

.meta-item.status:not(.active) {
  background: #fee2e2;
  color: #b91c1c;
}

.meta-icon {
  font-size: 0.875rem;
}

.card-actions {
  padding: 0.75rem 1rem;
  display: flex;
  gap: 0.5rem;
  border-top: 1px solid #e5e7eb;
  background: #fafafa;
}

.btn-action {
  flex: 1;
  padding: 0.5rem;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.375rem;
  font-size: 0.75rem;
  font-weight: 600;
  transition: all 0.3s ease;
  min-height: 2.5rem;
}

.btn-edit {
  background: #fef3c7;
  color: #b45309;
}

.btn-edit:hover {
  background: #fcd34d;
  transform: translateY(-1px);
}

.btn-status {
  background: #ecfdf5;
  color: #047857;
}

.btn-status.btn-inactive {
  background: #fef2f2;
  color: #b91c1c;
}

.btn-status:hover {
  transform: translateY(-1px);
}

.btn-delete {
  background: #fef2f2;
  color: #b91c1c;
}

.btn-delete:hover {
  background: #fee2e2;
  transform: translateY(-1px);
}

.action-icon {
  font-size: 0.875rem;
}

.action-text {
  font-size: 0.75rem;
}

/* States */
.loading-state,
.error-state,
.empty-state {
  text-align: center;
  padding: 3rem 2rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  margin: 1rem 0;
}

.spinner-large {
  width: 3rem;
  height: 3rem;
  border: 3px solid #e5e7eb;
  border-top: 3px solid #4f46e5;
  border-radius: 50%;
  margin: 0 auto 1rem;
  animation: spin 1s linear infinite;
}

.error-icon,
.empty-icon {
  font-size: 4rem;
  margin-bottom: 1rem;
  color: #6b7280;
}

.error-content h3,
.empty-state h3 {
  font-size: 1.25rem;
  color: #2d3748;
  margin-bottom: 0.5rem;
}

.error-content p,
.empty-state p {
  color: #6b7280;
  margin-bottom: 1.5rem;
  line-height: 1.5;
}

/* Animations */
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@keyframes modal-appear {
  from {
    opacity: 0;
    transform: scale(0.9) translateY(-10px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

/* Responsive */
@media (max-width: 1024px) {
  .main-content {
    margin-left: 0;
  }
  
  .products-container {
    padding: 1rem;
  }
  
  .page-header {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
  
  .products-grid {
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  }
}

@media (max-width: 768px) {
  .filters {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filter-select,
  .search-input {
    min-width: auto;
    width: 100%;
  }
  
  .stats-cards {
    grid-template-columns: 1fr;
  }
  
  .card-actions {
    flex-direction: column;
  }
  
  .btn-action {
    justify-content: flex-start;
    padding: 0.75rem;
  }
  
  .modal {
    width: 95%;
    margin: 1rem;
  }
  
  .form-actions {
    flex-direction: column;
  }
}

@media (max-width: 480px) {
  .page-header {
    padding: 1rem;
  }
  
  .header-content h1 {
    font-size: 1.5rem;
  }
  
  .products-grid {
    grid-template-columns: 1fr;
  }
  
  .modal-header {
    padding: 1rem 1rem 0;
  }
  
  .modal-form {
    padding: 0 1rem 1rem;
  }
}

/* Custom Scrollbar */
.products-container::-webkit-scrollbar {
  width: 6px;
}

.products-container::-webkit-scrollbar-track {
  background: #f3f4f6;
  border-radius: 3px;
}

.products-container::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
}

.products-container::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}

.modal::-webkit-scrollbar {
  width: 6px;
}

.modal::-webkit-scrollbar-track {
  background: #f3f4f6;
  border-radius: 3px;
}

.modal::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
}

.modal::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>