import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import axios from 'axios';

const tg = window.Telegram?.WebApp;

const Profile = () => {
  const { user, lang, setLang, API_URL } = useApp();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      fetchOrders();
    }
  }, [user]);

  const fetchOrders = async () => {
    try {
      const response = await axios.get(
        `${API_URL}/api/orders/my/${user.telegram_id}`
      );
      setOrders(response.data);
    } catch (error) {
      console.error('Error fetching orders:', error);
    } finally {
      setLoading(false);
    }
  };
  console.log(user);

  const statusText = {
    pending: '⏳ Kutilmoqda',
    confirmed: '✅ Tasdiqlandi',
    cooking: '👨‍🍳 Tayyorlanmoqda',
    delivering: '🚗 Yo\'lda',
    done: '✅ Yetkazildi',
    cancelled: '❌ Bekor qilindi'
  };

  return (
    <div className="checkout-page">
      <h1 style={{ marginBottom: '24px' }}>Profil</h1>

      {/* User Info */}
      <div style={{ 
        background: 'white', 
        padding: '20px', 
        borderRadius: '16px',
        boxShadow: 'var(--shadow)',
        marginBottom: '20px'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{
            width: '60px',
            height: '60px',
            borderRadius: '50%',
            background: 'var(--evos-green)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '24px',
            color: 'white'
          }}>
            👤
          </div>
          <div>
            <h3>{user?.name || 'Foydalanuvchi'}</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '14px' }}>
              {user?.phone || 'Telefon kiritilmagan'}
            </p>
          </div>
        </div>

        {/* Language Switcher */}
        <div style={{ marginTop: '20px', paddingTop: '20px', borderTop: '1px solid var(--border-color)' }}>
          <label style={{ display: 'block', marginBottom: '8px', fontWeight: '600' }}>
            Til / Язык
          </label>
          <select 
            value={lang}
            onChange={(e) => setLang(e.target.value)}
            style={{
              width: '100%',
              padding: '12px',
              borderRadius: '8px',
              border: '1px solid var(--border-color)'
            }}
          >
            <option value="uz">🇺🇿 O'zbekcha</option>
            <option value="ru">🇷🇺 Русский</option>
          </select>
        </div>
      </div>

      {/* Orders History */}
      <h2 style={{ marginBottom: '16px' }}>Buyurtmalar tarixi</h2>

      {loading ? (
        <div className="loading">Yuklanmoqda...</div>
      ) : orders.length === 0 ? (
        <div className="empty-state">
          <p>📭 Buyurtmalar yo'q</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {orders.map(order => (
            <div 
              key={order.id}
              style={{
                background: 'white',
                padding: '16px',
                borderRadius: '12px',
                boxShadow: 'var(--shadow)'
              }}
            >
              <div style={{ 
                display: 'flex', 
                justifyContent: 'space-between',
                marginBottom: '12px'
              }}>
                <div>
                  <h3 style={{ fontSize: '16px', marginBottom: '4px' }}>
                    Buyurtma #{order.id}
                  </h3>
                  <p style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
                    {new Date(order.created_at).toLocaleDateString('uz-UZ')}
                  </p>
                </div>
                <div style={{ 
                  fontSize: '16px', 
                  fontWeight: '600',
                  color: 'var(--evos-green)'
                }}>
                  {order.final_total.toLocaleString()} so'm
                </div>
              </div>

              <div style={{
                padding: '8px 12px',
                background: order.status === 'done' ? '#e8f5e9' : '#fff3e0',
                borderRadius: '8px',
                fontSize: '14px',
                display: 'inline-block'
              }}>
                {statusText[order.status] || order.status}
              </div>

              {order.items && order.items.length > 0 && (
                <div style={{ marginTop: '12px', paddingTop: '12px', borderTop: '1px solid var(--border-color)' }}>
                  {order.items.slice(0, 3).map((item, i) => (
                    <div key={i} style={{ fontSize: '14px', marginBottom: '4px' }}>
                      • {item.name_snapshot} x{item.quantity}
                    </div>
                  ))}
                  {order.items.length > 3 && (
                    <div style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
                      ... va yana {order.items.length - 3} ta
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* App Info */}
      <div style={{ 
        marginTop: '40px',
        padding: '20px',
        textAlign: 'center',
        color: 'var(--text-secondary)',
        fontSize: '14px'
      }}>
        <p>EVOS Delivery</p>
        <p>Versiya 1.0.0</p>
        <p style={{ marginTop: '8px' }}>📞 +998 71 200 00 00</p>
      </div>
    </div>
  );
};

export default Profile;