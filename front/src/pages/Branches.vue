<!-- src/views/Branches.vue -->
<template>
  <div class="admin-wrapper">
    <Sidebar @toggle="isSidebarCollapsed = !isSidebarCollapsed" />
    
    <div class="main-content" :class="{ 'content-expanded': !isSidebarCollapsed }">
      <div class="branches-container">
        <!-- Header -->
        <div class="page-header">
          <div class="header-content">
            <h1>🏬 Filiallar Boshqaruvi</h1>
            <p>Barcha filiallar ro'yxatini boshqaring va tahrirlang</p>
          </div>
          <button @click="openModal" class="btn btn-primary add-btn">
            <span class="btn-icon">+</span>
            Yangi Filial
          </button>
        </div>

        <!-- Filters and Stats -->
        <div class="filters-and-stats">
          <div class="filters">
            <input
              v-model="searchText"
              placeholder="Filial qidirish..."
              class="search-input"
              @input="fetchBranchesDebounced"
            />
          </div>
          <div class="stats-cards">
            <div class="stat-card">
              <div class="stat-icon">🏬</div>
              <div class="stat-info">
                <span class="stat-number">{{ branches.length }}</span>
                <span class="stat-label">Jami Filial</span>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">✅</div>
              <div class="stat-info">
                <span class="stat-number">{{ activeBranches }}</span>
                <span class="stat-label">Faol Filial</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Modal -->
        <div v-if="showAddForm" class="modal-backdrop">
          <div class="modal">
            <div class="modal-content">
              <div class="modal-header">
                <h3>{{ editingBranch ? 'Filialni Tahrirlash' : 'Yangi Filial Qo\'shish' }}</h3>
                <button @click="closeModal" class="modal-close">×</button>
              </div>
              <form @submit.prevent="handleSubmit" class="modal-form">
                <div class="form-group">
                  <label>Nomi (UZ)</label>
                  <input v-model="form.name_uz" required maxlength="100" placeholder="Filial nomi (UZ)" />
                </div>
                <div class="form-group">
                  <label>Nomi (RU)</label>
                  <input v-model="form.name_ru" required maxlength="100" placeholder="Filial nomi (RU)" />
                </div>
                <div class="form-group">
                  <label>Manzil (UZ)</label>
                  <input v-model="form.address_uz" required maxlength="200" placeholder="Filial manzili (UZ)" />
                </div>
                <div class="form-group">
                  <label>Manzil (RU)</label>
                  <input v-model="form.address_ru" required maxlength="200" placeholder="Filial manzili (RU)" />
                </div>
                <div class="form-group">
                  <label>Latituda</label>
                  <input v-model.number="form.lat" step="0.000001" required placeholder="Masalan: 41.2995" />
                </div>
                <div class="form-group">
                  <label>Longituda</label>
                  <input v-model.number="form.lon" step="0.000001" required placeholder="Masalan: 69.2401" />
                </div>
                <div class="form-group">
                  <label>Telefon (Ixtiyoriy)</label>
                  <input v-model="form.phone" maxlength="20" placeholder="+998901234567" />
                </div>
                <div class="form-group">
                  <label>Ish Vaqti</label>
                  <input v-model="form.work_hours" required maxlength="50" placeholder="Masalan: 09:00-23:00" />
                </div>
                <div class="form-group">
                  <label>Yetkazib Berish Radiusi (km)</label>
                  <input v-model.number="form.delivery_radius" type="number" min="0" step="0.1" required placeholder="Masalan: 5.0" />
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
                    {{ editingBranch ? 'Yangilash' : 'Qo\'shish' }}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>

        <!-- Loading -->
        <div v-if="loading" class="loading-state">
          <div class="spinner-large"></div>
          <p>Filiallar yuklanmoqda...</p>
        </div>

        <!-- Error -->
        <div v-if="error" class="error-state">
          <div class="error-icon">⚠️</div>
          <div class="error-content">
            <h3>Xatolik yuz berdi</h3>
            <p>{{ error }}</p>
            <button @click="fetchBranches" class="btn btn-primary">Qayta urinish</button>
          </div>
        </div>

        <!-- Empty -->
        <div v-if="!loading && !error && branches.length === 0" class="empty-state">
          <div class="empty-icon">🏬</div>
          <h3>Hozircha filiallar mavjud emas</h3>
          <p>Birinchi filialni qo'shish uchun quyidagi tugmani bosing</p>
          <button @click="openModal" class="btn btn-primary">
            + Filial Qo'shish
          </button>
        </div>

        <!-- Branches Grid -->
        <div v-if="!loading && branches.length > 0" class="branches-grid">
          <div 
            class="branch-card" 
            v-for="branch in branches" 
            :key="branch.id"
            :class="{ 'inactive': !branch.is_active }"
          >
            <div class="card-body">
              <h3 class="branch-name">{{ branch.name_uz }}</h3>
              <p class="branch-name-ru">{{ branch.name_ru }}</p>
              <p class="branch-address">{{ branch.address_uz }}</p>
              <p class="branch-phone" v-if="branch.phone">Telefon: {{ branch.phone }}</p>
              <p class="branch-work-hours">Ish vaqti: {{ branch.work_hours }}</p>
              <p class="branch-location">Koordinatalar: {{ branch.lat.toFixed(6) }}, {{ branch.lon.toFixed(6) }}</p>
              <p class="branch-delivery-radius">Yetkazib berish radiusi: {{ branch.delivery_radius }} km</p>
              
              <div class="branch-meta">
                <span class="meta-item status" :class="{ active: branch.is_active }">
                  <span class="meta-icon">{{ branch.is_active ? '✅' : '❌' }}</span>
                  {{ branch.is_active ? 'Faol' : 'Nofaol' }}
                </span>
              </div>
            </div>

            <div class="card-actions">
              <button @click="editBranch(branch)" class="btn-action btn-edit" title="Tahrirlash">
                <span class="action-icon">✏️</span>
                <span class="action-text">Tahrirlash</span>
              </button>
              
              <button 
                @click="toggleBranchStatus(branch)" 
                class="btn-action btn-status"
                :class="{ 'btn-inactive': !branch.is_active }"
                :title="branch.is_active ? 'Nofaollashtirish' : 'Faollashtirish'"
              >
                <span class="action-icon">{{ branch.is_active ? '🚫' : '✅' }}</span>
                <span class="action-text">
                  {{ branch.is_active ? 'Nofaol' : 'Faol' }}
                </span>
              </button>
              
              <button 
                @click="deleteBranch(branch.id)" 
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

const branches = ref([]);
const loading = ref(false);
const error = ref(null);
const showAddForm = ref(false);
const editingBranch = ref(null);
const isSidebarCollapsed = ref(false);
const searchText = ref('');

const form = ref({
  name_uz: '',
  name_ru: '',
  address_uz: '',
  address_ru: '',
  lat: null,
  lon: null,
  phone: null,
  work_hours: '09:00-23:00',
  delivery_radius: 5.0,
  is_active: true,
});

// Computed properties
const activeBranches = computed(() => 
  branches.value.filter(branch => branch.is_active).length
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

// Fetch branches
const fetchBranches = async () => {
  loading.value = true;
  error.value = null;

  const token = checkAuth();
  if (!token) return;

  try {
    const params = new URLSearchParams();
    if (searchText.value) params.append('search', searchText.value);

    const res = await fetch(`${API_URL}/api/branches?${params.toString()}`, {
      headers: { Authorization: `Bearer ${token}` },
    });

    if (res.status === 401) {
      logout();
      return;
    }

    if (!res.ok) {
      const errorData = await res.json();
      throw new Error(errorData.detail || `Filiallar olishda xato: ${res.status}`);
    }

    branches.value = await res.json();
  } catch (err) {
    error.value = err.message;
  } finally {
    loading.value = false;
  }
};

const fetchBranchesDebounced = debounce(fetchBranches, 300);

// Logout helper
function logout() {
  document.cookie = 'token=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;';
  alert('Sessiya tugagan. Qayta tizimga kiring.');
  router.push('/admin/login');
}

// CRUD Operations
const createBranch = async (data) => {
  const token = checkAuth();
  if (!token) return;

  const payload = {
    ...data,
    is_active: data.is_active ? 1 : 0,
  };

  try {
    const res = await fetch(`${API_URL}/api/branches`, {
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

const updateBranch = async (id, data) => {
  const token = checkAuth();
  if (!token) return;

  const payload = {
    ...data,
    is_active: data.is_active ? 1 : 0,
  };

  try {
    const res = await fetch(`${API_URL}/api/branches/${id}`, {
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

const deleteBranchFromAPI = async (id) => {
  const token = checkAuth();
  if (!token) return;

  try {
    const res = await fetch(`${API_URL}/api/branches/${id}`, {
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
  if (!editingBranch.value) {
    resetForm();
  }
};

const closeModal = () => {
  console.log('Closing modal');
  showAddForm.value = false;
  editingBranch.value = null;
  resetForm();
};

const handleSubmit = async () => {
  try {
    const data = {
      name_uz: form.value.name_uz,
      name_ru: form.value.name_ru,
      address_uz: form.value.address_uz,
      address_ru: form.value.address_ru,
      lat: form.value.lat,
      lon: form.value.lon,
      phone: form.value.phone || null,
      work_hours: form.value.work_hours,
      delivery_radius: form.value.delivery_radius,
      is_active: form.value.is_active,
    };

    if (editingBranch.value) {
      const updated = await updateBranch(editingBranch.value.id, data);
      const i = branches.value.findIndex((b) => b.id === editingBranch.value.id);
      if (i !== -1) branches.value[i] = updated;
    } else {
      const newBranch = await createBranch(data);
      if (newBranch) branches.value.push(newBranch);
    }
    closeModal();
  } catch (err) {
    alert(`Xato: ${err.message}`);
  }
};

const editBranch = (branch) => {
  console.log('Editing branch:', branch);
  editingBranch.value = { ...branch };
  form.value = {
    name_uz: branch.name_uz || '',
    name_ru: branch.name_ru || '',
    address_uz: branch.address_uz || '',
    address_ru: branch.address_ru || '',
    lat: branch.lat || null,
    lon: branch.lon || null,
    phone: branch.phone || null,
    work_hours: branch.work_hours || '09:00-23:00',
    delivery_radius: branch.delivery_radius || 5.0,
    is_active: !!branch.is_active,
  };
  openModal();
};

const toggleBranchStatus = async (branch) => {
  try {
    const updated = await updateBranch(branch.id, {
      ...branch,
      is_active: branch.is_active ? 0 : 1,
    });
    const i = branches.value.findIndex((b) => b.id === branch.id);
    if (i !== -1) branches.value[i] = updated;
  } catch (err) {
    alert(`Status xatosi: ${err.message}`);
  }
};

const deleteBranch = async (id) => {
  if (!confirm("Rostan ham o'chirmoqchimisiz?")) return;
  try {
    await deleteBranchFromAPI(id);
    branches.value = branches.value.filter((b) => b.id !== id);
  } catch (err) {
    alert(`O'chirishda xato: ${err.message}`);
  }
};

// Helper Functions
const resetForm = () => {
  form.value = {
    name_uz: '',
    name_ru: '',
    address_uz: '',
    address_ru: '',
    lat: null,
    lon: null,
    phone: null,
    work_hours: '09:00-23:00',
    delivery_radius: 5.0,
    is_active: true,
  };
};

// Lifecycle
onMounted(() => {
  const token = getTokenFromCookie();
  if (!token) {
    router.push('/admin/login');
  } else {
    fetchBranches();
  }
});

// Watch search changes
watch(searchText, () => {
  fetchBranchesDebounced();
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

.branches-container {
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

.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 0.875rem;
  color: #374151;
  background: white;
  transition: all 0.2s ease;
}

.form-group input:focus {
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

/* Branches Grid */
.branches-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.25rem;
  padding-bottom: 1rem;
}

.branch-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  border: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
}

.branch-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.08);
}

.branch-card.inactive {
  opacity: 0.7;
  background: #f9fafb;
}

.card-body {
  padding: 1rem;
  flex: 1;
}

.branch-name {
  font-size: 1rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 0.25rem;
  line-height: 1.4;
}

.branch-name-ru,
.branch-address,
.branch-phone,
.branch-work-hours,
.branch-location,
.branch-delivery-radius {
  font-size: 0.875rem;
  color: #6b7280;
  margin-bottom: 0.5rem;
  line-height: 1.4;
}

.branch-meta {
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
  
  .branches-container {
    padding: 1rem;
  }
  
  .page-header {
    flex-direction: column;
    gap: 1rem;
    text-align: center;
  }
  
  .branches-grid {
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  }
}

@media (max-width: 768px) {
  .filters {
    flex-direction: column;
    align-items: stretch;
  }
  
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
  
  .branches-grid {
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
.branches-container::-webkit-scrollbar {
  width: 6px;
}

.branches-container::-webkit-scrollbar-track {
  background: #f3f4f6;
  border-radius: 3px;
}

.branches-container::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 3px;
}

.branches-container::-webkit-scrollbar-thumb:hover {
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