<template>
  <div class="admin-wrapper">
    <Sidebar />
    
    <div class="main-content" :class="{ 'content-expanded': !isSidebarCollapsed }">
      <div class="categories-container">
        <!-- Header -->
        <div class="page-header">
          <div class="header-content">
            <h1>📁 Kategoriyalar Boshqaruvi</h1>
            <p>Barcha mahsulot kategoriyalarini boshqaring</p>
          </div>
          <button @click="showAddForm = true" class="btn btn-primary add-btn">
            <span class="btn-icon">+</span>
            Yangi Kategoriya
          </button>
        </div>

        <!-- Stats Cards -->
        <div class="stats-cards">
          <div class="stat-card">
            <div class="stat-icon">📁</div>
            <div class="stat-info">
              <span class="stat-number">{{ categories.length }}</span>
              <span class="stat-label">Jami Kategoriya</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">✅</div>
            <div class="stat-info">
              <span class="stat-number">{{ activeCategories }}</span>
              <span class="stat-label">Faol Kategoriya</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">📊</div>
            <div class="stat-info">
              <span class="stat-number">{{ totalProducts }}</span>
              <span class="stat-label">Jami Mahsulot</span>
            </div>
          </div>
        </div>

        <!-- Add/Edit Form -->
        <CategoryForm
          v-if="showAddForm || editingCategory"
          :category="editingCategory"
          @save="handleSave"
          @cancel="handleCancel"
        />

        <!-- Main Content Area with Scroll -->
        <div class="content-area">
          <!-- Loading -->
          <div v-if="loading" class="loading-state">
            <div class="spinner-large"></div>
            <p>Kategoriyalar yuklanmoqda...</p>
          </div>

          <!-- Error -->
          <div v-if="error" class="error-state">
            <div class="error-icon">⚠️</div>
            <div class="error-content">
              <h3>Xatolik yuz berdi</h3>
              <p>{{ error }}</p>
              <button @click="fetchCategories" class="btn btn-primary">Qayta urinish</button>
            </div>
          </div>

          <!-- Empty -->
          <div v-if="!loading && !error && categories.length === 0" class="empty-state">
            <div class="empty-icon">📁</div>
            <h3>Hozircha kategoriyalar mavjud emas</h3>
            <p>Birinchi kategoriyani qo'shish uchun quyidagi tugmani bosing</p>
            <button @click="showAddForm = true" class="btn btn-primary">
              + Kategoriya Qo'shish
            </button>
          </div>

          <!-- Categories Grid -->
          <div v-if="!loading && categories.length > 0" class="categories-grid">
            <div 
              class="category-card" 
              v-for="category in categories" 
              :key="category.id"
              :class="{ 'inactive': !category.is_active }"
            >
              <div class="card-header">
                <div class="category-image">
                  <img
                    :src="category.image_url"
                    :alt="category.name_uz"
                    v-if="category.image_url && isValidImage(category.image_url)"
                    @error="handleImageError"
                  />
                  <div class="no-image" v-else>
                    <span>📷</span>
                  </div>
                </div>
                <div class="category-badge" :class="getCategoryBadge(category.order_index)">
                  #{{ category.order_index }}
                </div>
              </div>

              <div class="card-body">
                <h3 class="category-name">{{ category.name_uz }}</h3>
                <p class="category-name-ru">{{ category.name_ru }}</p>
                
                <div class="category-meta">
                  <span class="meta-item">
                    <span class="meta-icon">🔄</span>
                    {{ category.order_index }}-o'rin
                  </span>
                  <span class="meta-item status" :class="{ active: category.is_active }">
                    <span class="meta-icon">{{ category.is_active ? '✅' : '❌' }}</span>
                    {{ category.is_active ? 'Faol' : 'Nofaol' }}
                  </span>
                </div>
              </div>

              <div class="card-actions">
                <button @click="editCategory(category)" class="btn-action btn-edit" title="Tahrirlash">
                  <span class="action-icon">✏️</span>
                  <span class="action-text">Tahrirlash</span>
                </button>
                
                <button 
                  @click="toggleCategoryStatus(category)" 
                  class="btn-action btn-status"
                  :class="{ 'btn-inactive': !category.is_active }"
                  :title="category.is_active ? 'Nofaollashtirish' : 'Faollashtirish'"
                >
                  <span class="action-icon">{{ category.is_active ? '🚫' : '✅' }}</span>
                  <span class="action-text">
                    {{ category.is_active ? 'Nofaol' : 'Faol' }}
                  </span>
                </button>
                
                <button 
                  @click="deleteCategory(category.id)" 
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
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { useRouter } from "vue-router";
import Sidebar from "../components/Sidebar.vue";
import CategoryForm from "../components/CategoryForm.vue";

const router = useRouter();
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const categories = ref([]);
const loading = ref(false);
const error = ref(null);
const showAddForm = ref(false);
const editingCategory = ref(null);
const isSidebarCollapsed = ref(false);

// Computed properties
const activeCategories = computed(() => 
  categories.value.filter(cat => cat.is_active).length
);

const totalProducts = computed(() => 
  categories.value.reduce((sum, cat) => sum + (cat.product_count || 0), 0)
);

// ✅ Get token from cookie
function getTokenFromCookie() {
  const match = document.cookie.match(/(^| )token=([^;]+)/);
  return match ? match[2] : null;
}

// ✅ Check token
function checkAuth() {
  const token = getTokenFromCookie();
  if (!token) {
    router.push("/admin/login");
    return null;
  }
  return token;
}

const fetchCategories = async () => {
  loading.value = true;
  error.value = null;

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

    if (!res.ok) throw new Error(`Server xatosi: ${res.status}`);
    categories.value = await res.json();
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
};

// ✅ Logout helper
function logout() {
  document.cookie = "token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;";
  alert("Sessiya tugagan. Qayta tizimga kiring.");
  router.push("/admin/login");
}

// ✅ CRUD Operations
const createCategory = async (data) => {
  const token = checkAuth();
  if (!token) return;
  
  const res = await fetch(`${API_URL}/api/categories`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(data),
  });

  if (res.status === 401) return logout();
  if (!res.ok) throw new Error(`Yaratishda xato: ${res.status}`);
  return res.json();
};

const updateCategory = async (id, data) => {
  const token = checkAuth();
  if (!token) return;
  
  const res = await fetch(`${API_URL}/api/categories/${id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(data),
  });

  if (res.status === 401) return logout();
  if (!res.ok) throw new Error(`Yangilashda xato: ${res.status}`);
  return res.json();
};

const deleteCategoryFromAPI = async (id) => {
  const token = checkAuth();
  if (!token) return;
  
  const res = await fetch(`${API_URL}/api/categories/${id}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });

  if (res.status === 401) return logout();
  if (!res.ok) throw new Error(`O'chirishda xato: ${res.status}`);
  return true;
};

// ✅ UI Handlers
const handleSave = async (categoryData) => {
  try {
    if (editingCategory.value) {
      const updated = await updateCategory(editingCategory.value.id, categoryData);
      const i = categories.value.findIndex((c) => c.id === editingCategory.value.id);
      if (i !== -1) categories.value[i] = updated;
    } else {
      const newCat = await createCategory(categoryData);
      if (newCat) categories.value.push(newCat);
    }
    showAddForm.value = false;
    editingCategory.value = null;
  } catch (err) {
    alert(`Xato: ${err.message}`);
  }
};

const editCategory = (cat) => (editingCategory.value = { ...cat });

const handleCancel = () => {
  showAddForm.value = false;
  editingCategory.value = null;
};

const toggleCategoryStatus = async (cat) => {
  try {
    const updated = await updateCategory(cat.id, {
      ...cat,
      is_active: cat.is_active ? 0 : 1,
    });
    const i = categories.value.findIndex((c) => c.id === cat.id);
    if (i !== -1) categories.value[i] = updated;
  } catch (err) {
    alert(`Status xatosi: ${err.message}`);
  }
};

const deleteCategory = async (id) => {
  if (!confirm("Rostan ham o'chirmoqchimisiz?")) return;
  try {
    await deleteCategoryFromAPI(id);
    categories.value = categories.value.filter((c) => c.id !== id);
  } catch (err) {
    alert(`O'chirishda xato: ${err.message}`);
  }
};

// ✅ Helper Functions
const isValidImage = (url) => url && (url.startsWith("http") || url.startsWith("data:image"));

const handleImageError = (e) => (e.target.style.display = "none");

const getCategoryBadge = (order) => {
  if (order <= 3) return 'badge-primary';
  if (order <= 6) return 'badge-secondary';
  return 'badge-tertiary';
};

// ✅ Lifecycle
onMounted(() => {
  const token = getTokenFromCookie();
  if (!token) router.push("/admin/login");
  else fetchCategories();
});
</script>

<style scoped>
/* Main Layout */
.admin-wrapper {
  display: flex;
  min-height: 100vh;
  background: #f8fafc;
  overflow: hidden; /* Prevent body scroll */
}

.main-content {
  flex: 1;
  margin-left: 280px;
  transition: margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow-x: hidden;
  height: 100vh; /* Full viewport height */
  display: flex;
  flex-direction: column;
}

.content-expanded {
  margin-left: 70px;
}

.categories-container {
  flex: 1;
  padding: 30px;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* Content Area with Scroll */
.content-area {
  flex: 1;
  overflow-y: auto; /* Enable vertical scrolling */
  padding-bottom: 20px;
}

/* Custom Scrollbar for Content Area */
.content-area::-webkit-scrollbar {
  width: 8px;
}

.content-area::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 4px;
}

.content-area::-webkit-scrollbar-thumb {
  background: #cbd5e0;
  border-radius: 4px;
}

.content-area::-webkit-scrollbar-thumb:hover {
  background: #a0aec0;
}

/* Header */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 30px;
  background: white;
  padding: 30px;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  flex-shrink: 0; /* Prevent header from shrinking */
}

.header-content h1 {
  font-size: 28px;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 8px;
}

.header-content p {
  color: #718096;
  font-size: 16px;
}

.add-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  padding: 14px 24px;
  border-radius: 12px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
  flex-shrink: 0; /* Prevent button from shrinking */
}

.add-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
}

.btn-icon {
  font-size: 18px;
}

/* Stats Cards */
.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
  flex-shrink: 0; /* Prevent stats from shrinking */
}

.stat-card {
  background: white;
  padding: 25px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  gap: 15px;
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
}

.stat-icon {
  font-size: 40px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 12px;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-number {
  font-size: 28px;
  font-weight: 700;
  color: #2d3748;
}

.stat-label {
  font-size: 14px;
  color: #718096;
  font-weight: 500;
}

/* Categories Grid */
.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 25px;
  align-content: flex-start; /* Align items to top */
}

.category-card {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  border: 1px solid #f1f5f9;
  height: fit-content; /* Fit content height */
}

.category-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.category-card.inactive {
  opacity: 0.7;
  background: #f8fafc;
}

.card-header {
  position: relative;
  padding: 20px 20px 0;
}

.category-image {
  width: 100%;
  height: 160px;
  border-radius: 12px;
  overflow: hidden;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.category-image img {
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
  font-size: 48px;
  color: white;
}

.category-badge {
  position: absolute;
  top: 20px;
  right: 20px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
  color: white;
}

.badge-primary { background: #e53e3e; }
.badge-secondary { background: #3182ce; }
.badge-tertiary { background: #38a169; }

.card-body {
  padding: 20px;
}

.category-name {
  font-size: 18px;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 4px;
}

.category-name-ru {
  font-size: 14px;
  color: #718096;
  margin-bottom: 15px;
}

.category-meta {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #718096;
  background: #f7fafc;
  padding: 6px 10px;
  border-radius: 8px;
}

.meta-item.status.active {
  background: #c6f6d5;
  color: #276749;
}

.meta-item.status:not(.active) {
  background: #fed7d7;
  color: #c53030;
}

.meta-icon {
  font-size: 14px;
}

.card-actions {
  padding: 0 20px 20px;
  display: flex;
  gap: 8px;
}

.btn-action {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-edit {
  background: #fef5e7;
  color: #d69e2e;
}

.btn-edit:hover {
  background: #faf089;
  transform: translateY(-1px);
}

.btn-status {
  background: #f0fff4;
  color: #38a169;
}

.btn-status.btn-inactive {
  background: #fff5f5;
  color: #e53e3e;
}

.btn-status:hover {
  transform: translateY(-1px);
}

.btn-delete {
  background: #fff5f5;
  color: #e53e3c;
}

.btn-delete:hover {
  background: #fed7d7;
  transform: translateY(-1px);
}

.action-icon {
  font-size: 14px;
}

.action-text {
  font-size: 11px;
}

/* States */
.loading-state,
.error-state,
.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin: 20px 0;
}

.spinner-large {
  width: 60px;
  height: 60px;
  border: 4px solid #f1f5f9;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  margin: 0 auto 20px;
  animation: spin 1s linear infinite;
}

.error-icon,
.empty-icon {
  font-size: 64px;
  margin-bottom: 20px;
}

.error-content h3,
.empty-state h3 {
  font-size: 20px;
  color: #2d3748;
  margin-bottom: 8px;
}

.error-content p,
.empty-state p {
  color: #718096;
  margin-bottom: 20px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Responsive */
@media (max-width: 1024px) {
  .main-content {
    margin-left: 0;
  }
  
  .categories-container {
    padding: 20px;
  }
  
  .page-header {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .categories-grid {
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  }
}

@media (max-width: 768px) {
  .stats-cards {
    grid-template-columns: 1fr;
  }
  
  .card-actions {
    flex-direction: column;
  }
  
  .btn-action {
    justify-content: flex-start;
  }
  
  .content-area {
    padding-bottom: 10px;
  }
}

/* Extra small devices */
@media (max-width: 480px) {
  .categories-container {
    padding: 15px;
  }
  
  .page-header {
    padding: 20px;
  }
  
  .categories-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .stat-card {
    padding: 20px;
  }
}
</style>