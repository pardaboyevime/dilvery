import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default {
  // Auth
  login(credentials) {
    return api.post('/admin/login', credentials);
  },

  // Users
  getUsers() {
    return api.get('/users');
  },
  getUser(telegramId) {
    return api.get(`/users/${telegramId}`);
  },
  updateUser(telegramId, data) {
    return api.patch(`/users/update/${telegramId}`, data);
  },

  // Categories
  getCategories() {
    return api.get('/categories');
  },
  createCategory(data) {
    return api.post('/categories', data);
  },

  // Products
  getProducts(categoryId = null) {
    return api.get('/products', { params: { category_id: categoryId } });
  },
  createProduct(data) {
    return api.post('/products', data);
  },
  updateProduct(id, data) {
    return api.put(`/products/${id}`, data);
  },
  deleteProduct(id) {
    return api.delete(`/products/${id}`);
  },

  // Orders
  getOrders(userId = null, status = null) {
    return api.get('/orders', { params: { user_id: userId, status } });
  },
  updateOrder(id, data) {
    return api.patch(`/orders/${id}`, data);
  },

  // Branches
  getBranches() {
    return api.get('/branches');
  },
  createBranch(data) {
    return api.post('/branches', data);
  },
  updateBranch(id, data) {
    return api.put(`/branches/${id}`, data);
  },
  deleteBranch(id) {
    return api.delete(`/branches/${id}`);
  },

  // Banners
  getBanners() {
    return api.get('/banners');
  },
  createBanner(data) {
    return api.post('/banners', data);
  },
  updateBanner(id, data) {
    return api.put(`/banners/${id}`, data);
  },
  deleteBanner(id) {
    return api.delete(`/banners/${id}`);
  },

  // Dashboard
  getDashboard() {
    return api.get('/admin/dashboard');
  },
};