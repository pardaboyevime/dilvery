import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const AppContext = createContext();

export const useApp = () => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useApp must be used within AppProvider');
  }
  return context;
};

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const tg = window.Telegram?.WebApp;

export const AppProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [lang, setLang] = useState('uz');
  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [branches, setBranches] = useState([]);
  const [loading, setLoading] = useState(false);

  // Foydalanuvchini yuklash
  useEffect(() => {
    const initUser = async () => {
      if (!tg?.initDataUnsafe?.user) return;

      const telegramUser = tg.initDataUnsafe.user;
      
      try {
        const response = await axios.post(`${API_URL}/api/users`, {
          telegram_id: telegramUser.id,
          name: `${telegramUser.first_name} ${telegramUser.last_name || ''}`.trim(),
          lang: telegramUser.language_code === 'ru' ? 'ru' : 'uz'
        });

        setUser(response.data);
        setLang(response.data.lang);
      } catch (error) {
        console.error('Error initializing user:', error);
      }
    };

    initUser();
  }, []);

  // Kategoriyalarni yuklash
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const response = await axios.get(`${API_URL}/api/categories`);
        setCategories(response.data);
      } catch (error) {
        console.error('Error fetching categories:', error);
      }
    };

    fetchCategories();
  }, []);

  // Mahsulotlarni yuklash
  const fetchProducts = async (categoryId = null, search = null) => {
    setLoading(true);
    try {
      const params = {};
      if (categoryId) params.category_id = categoryId;
      if (search) params.search = search;

      const response = await axios.get(`${API_URL}/api/products`, { params });
      setProducts(response.data);
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  };

  // Filiallarni yuklash
  const fetchBranches = async (lat = null, lon = null) => {
    try {
      const params = {};
      if (lat) params.lat = lat;
      if (lon) params.lon = lon;

      const response = await axios.get(`${API_URL}/api/branches`, { params });
      setBranches(response.data);
    } catch (error) {
      console.error('Error fetching branches:', error);
    }
  };

  // Buyurtma yuborish
  const submitOrder = async (orderData) => {
    try {
      const response = await axios.post(`${API_URL}/api/orders`, {
        telegram_id: tg?.initDataUnsafe?.user?.id,
        ...orderData
      });

      // Telegram WebApp orqali botga ma'lumot yuborish
      if (tg) {
        tg.sendData(JSON.stringify({
          telegram_id: tg.initDataUnsafe.user.id,
          order_id: response.data.id,
          ...orderData
        }));
      }

      return response.data;
    } catch (error) {
      console.error('Error submitting order:', error);
      throw error;
    }
  };

  // Tarjima funksiyasi
  const t = (key) => {
    const translations = {
      uz: {
        home: 'Bosh sahifa',
        menu: 'Menyu',
        cart: 'Savat',
        profile: 'Profil',
        branches: 'Filiallar',
        search: 'Qidirish...',
        add_to_cart: 'Savatga',
        total: 'Jami',
        checkout: 'Buyurtma berish',
        empty_cart: 'Savat bo\'sh',
        delivery: 'Yetkazib berish',
        pickup: 'Olib ketish',
        cash: 'Naqd',
        card: 'Karta',
        address: 'Manzil',
        phone: 'Telefon',
        comment: 'Izoh'
      },
      ru: {
        home: 'Главная',
        menu: 'Меню',
        cart: 'Корзина',
        profile: 'Профиль',
        branches: 'Филиалы',
        search: 'Поиск...',
        add_to_cart: 'В корзину',
        total: 'Итого',
        checkout: 'Оформить заказ',
        empty_cart: 'Корзина пуста',
        delivery: 'Доставка',
        pickup: 'Самовывоз',
        cash: 'Наличные',
        card: 'Карта',
        address: 'Адрес',
        phone: 'Телефон',
        comment: 'Комментарий'
      }
    };

    return translations[lang]?.[key] || key;
  };

  return (
    <AppContext.Provider value={{
      user,
      lang,
      setLang,
      categories,
      products,
      branches,
      loading,
      fetchProducts,
      fetchBranches,
      submitOrder,
      t,
      API_URL
    }}>
      {children}
    </AppContext.Provider>
  );
};