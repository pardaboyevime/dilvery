import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useApp } from '../context/AppContext';

const tg = window.Telegram?.WebApp;

const Checkout = () => {
  const navigate = useNavigate();
  const { cart, getTotalPrice, clearCart } = useCart();
  const { submitOrder, user, t } = useApp();

  const [formData, setFormData] = useState({
    delivery_type: 'delivery',
    address: '',
    phone: user?.phone || '',
    payment_type: 'cash',
    comment: ''
  });

  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.phone) {
      alert('Telefon raqamni kiriting!');
      return;
    }

    if (formData.delivery_type === 'delivery' && !formData.address) {
      alert('Manzilni kiriting!');
      return;
    }

    setLoading(true);

    try {
      const orderData = {
        items: cart.map(item => ({
          product_id: item.id,
          quantity: item.quantity,
          options: item.options || {}
        })),
        ...formData,
        delivery_fee: 10000,
        discount: 0
      };

      // Backend'ga yuborish
      const order = await submitOrder(orderData);

      // Cart'ni tozalash
      clearCart();

      // Telegram bot'ga xabar
      if (tg) {
        tg.showAlert('✅ Buyurtma qabul qilindi!\n\nBuyurtma raqami: #' + order.id);
        tg.close();
      } else {
        alert('✅ Buyurtma qabul qilindi!');
        navigate('/');
      }
    } catch (error) {
      console.error('Order error:', error);
      alert('❌ Xatolik yuz berdi. Qaytadan urinib ko\'ring.');
    } finally {
      setLoading(false);
    }
  };

  const deliveryFee = 10000;
  const total = getTotalPrice();
  const finalTotal = total + deliveryFee;

  return (
    <div className="checkout-page">
      <h1 style={{ marginBottom: '24px' }}>Buyurtmani rasmiylashtirish</h1>

      <form onSubmit={handleSubmit}>
        {/* Yetkazib berish turi */}
        <div className="form-group">
          <label>Yetkazib berish turi</label>
          <div className="radio-group">
            <div 
              className={`radio-option ${formData.delivery_type === 'delivery' ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, delivery_type: 'delivery' })}
            >
              🚗 {t('delivery')}
            </div>
            <div 
              className={`radio-option ${formData.delivery_type === 'pickup' ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, delivery_type: 'pickup' })}
            >
              🏪 {t('pickup')}
            </div>
          </div>
        </div>

        {/* Manzil */}
        {formData.delivery_type === 'delivery' && (
          <div className="form-group">
            <label>{t('address')}</label>
            <input
              type="text"
              name="address"
              value={formData.address}
              onChange={handleChange}
              placeholder="Manzilni kiriting"
              required
            />
          </div>
        )}

        {/* Telefon */}
        <div className="form-group">
          <label>{t('phone')}</label>
          <input
            type="tel"
            name="phone"
            value={formData.phone}
            onChange={handleChange}
            placeholder="+998 90 123 45 67"
            required
          />
        </div>

        {/* To'lov turi */}
        <div className="form-group">
          <label>To'lov turi</label>
          <div className="radio-group">
            <div 
              className={`radio-option ${formData.payment_type === 'cash' ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, payment_type: 'cash' })}
            >
              💵 {t('cash')}
            </div>
            <div 
              className={`radio-option ${formData.payment_type === 'card' ? 'active' : ''}`}
              onClick={() => setFormData({ ...formData, payment_type: 'card' })}
            >
              💳 {t('card')}
            </div>
          </div>
        </div>

        {/* Izoh */}
        <div className="form-group">
          <label>{t('comment')}</label>
          <textarea
            name="comment"
            value={formData.comment}
            onChange={handleChange}
            placeholder="Buyurtmaga izoh qoldiring"
            rows="3"
          />
        </div>

        {/* Jami */}
        <div style={{ 
          background: 'var(--evos-gray)', 
          padding: '16px', 
          borderRadius: '12px',
          marginBottom: '20px'
        }}>
          <div className="summary-row">
            <span>Mahsulotlar</span>
            <span>{total.toLocaleString()} so'm</span>
          </div>
          <div className="summary-row">
            <span>Yetkazib berish</span>
            <span>{deliveryFee.toLocaleString()} so'm</span>
          </div>
          <div className="summary-row total">
            <span>{t('total')}</span>
            <span>{finalTotal.toLocaleString()} so'm</span>
          </div>
        </div>

        {/* Yuborish */}
        <button 
          type="submit" 
          className="checkout-btn"
          disabled={loading}
        >
          {loading ? 'Yuborilmoqda...' : 'Buyurtma berish'}
        </button>
      </form>
    </div>
  );
};

export default Checkout;