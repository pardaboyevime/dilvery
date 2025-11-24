import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useApp } from '../context/AppContext';

const Cart = () => {
  const navigate = useNavigate();
  const { cart, updateQuantity, removeFromCart, getTotalPrice, getTotalItems } = useCart();
  const { t } = useApp();

  if (cart.length === 0) {
    return (
      <div className="cart-page">
        <div className="empty-state">
          <p style={{ fontSize: '48px' }}>🛒</p>
          <p>{t('empty_cart')}</p>
          <button 
            className="checkout-btn"
            onClick={() => navigate('/')}
            style={{ marginTop: '20px' }}
          >
            {t('menu')}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="cart-page">
      <div className="cart-header">
        <h1>{t('cart')}</h1>
        <p style={{ color: 'var(--text-secondary)' }}>
          {getTotalItems()} ta mahsulot
        </p>
      </div>

      <div className="cart-items">
        {cart.map((item, index) => (
          <div key={index} className="cart-item">
            <div className="cart-item-image">
              <img 
                src={item.image || '/placeholder.jpg'} 
                alt={item.name}
                onError={(e) => e.target.src = '/placeholder.jpg'}
              />
            </div>

            <div className="cart-item-info">
              <div className="cart-item-name">{item.name}</div>
              <div className="cart-item-price">
                {item.price.toLocaleString()} so'm
              </div>

              <div className="cart-item-controls">
                <button 
                  className="quantity-btn"
                  onClick={() => updateQuantity(index, item.quantity - 1)}
                >
                  −
                </button>
                <div className="quantity">{item.quantity}</div>
                <button 
                  className="quantity-btn"
                  onClick={() => updateQuantity(index, item.quantity + 1)}
                >
                  +
                </button>

                <button 
                  className="remove-btn"
                  onClick={() => removeFromCart(index)}
                >
                  🗑️
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="cart-summary">
        <div className="summary-row">
          <span>Mahsulotlar</span>
          <span>{getTotalPrice().toLocaleString()} so'm</span>
        </div>
        <div className="summary-row">
          <span>Yetkazib berish</span>
          <span>10,000 so'm</span>
        </div>
        <div className="summary-row total">
          <span>{t('total')}</span>
          <span>{(getTotalPrice() + 10000).toLocaleString()} so'm</span>
        </div>

        <button 
          className="checkout-btn"
          onClick={() => navigate('/checkout')}
        >
          {t('checkout')}
        </button>
      </div>
    </div>
  );
};

export default Cart;