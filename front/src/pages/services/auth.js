// services/auth.js

const API_BASE = 'http://localhost:8000';

class AuthService {
  constructor() {
    this.token = 'ibrohim'; // Doimiy token
    this.admin = {
      id: 1,
      name: 'Admin User',
      email: 'admin@evos.uz',
      role: 'admin'
    };
  }

  // API so'rovlari uchun headers
  getAuthHeaders() {
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${this.token}`,
    };
  }

  // Auth bilan fetch qilish
  async authFetch(url, options = {}) {
    const headers = {
      ...this.getAuthHeaders(),
      ...options.headers,
    };

    try {
      const response = await fetch(`${API_BASE}${url}`, {
        ...options,
        headers,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      return response;
    } catch (error) {
      console.error('Auth fetch error:', error);
      throw error;
    }
  }

  // Token bor-yo'qligini tekshirish (doim true)
  isAuthenticated() {
    return true;
  }

  // Admin ma'lumotlarini olish
  getAdmin() {
    return this.admin;
  }

  // Tizimdan chiqish (faqat localStorage ni tozalash)
  logout() {
    // Login sahifasi yo'q, shuning uchun faqat localStorage ni tozalaymiz
    localStorage.removeItem('admin_token');
    localStorage.removeItem('admin_info');
  }
}

// Singleton instance
export const authService = new AuthService();