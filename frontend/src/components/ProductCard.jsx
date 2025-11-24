import React, { useState } from 'react';
import { useCart } from '../context/CartContext';
import { useApp } from '../context/AppContext';
import ProductModal from './ProductModal';
import '../styles/ProductCard.css';

const ProductCard = ({ product }) => {
  const { addToCart } = useCart();
  const { t, lang } = useApp();
  const [showModal, setShowModal] = useState(false);

  const name = lang === 'uz' ? product.name_uz : product.name_ru;
  const description = lang === 'uz' ? product.description_uz : product.description_ru;
  const price = product.sale_price || product.price;
  const hasDiscount = product.sale_price && product.sale_price < product.price;
  const discountPercent = hasDiscount 
    ? Math.round((1 - product.sale_price / product.price) * 100)
    : 0;

  const handleAddToCart = (e) => {
    e.stopPropagation();
    addToCart(product, 1);
    
    // Telegram haptic feedback
    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.HapticFeedback.impactOccurred('light');
    }
  };

  return (
    <>
      <div className="product-card" onClick={() => setShowModal(true)}>
        {hasDiscount && (
          <div className="discount-badge">-{discountPercent}%</div>
        )}

        <div className="product-image">
          <img 
            src={product.image_url || '/placeholder.jpg'} 
            alt={name}
            onError={(e) => e.target.src = '/placeholder.jpg'}
          />
        </div>

        <div className="product-info">
          <h3 className="product-name">{name}</h3>
          {description && (
            <p className="product-description">{description.substring(0, 60)}...</p>
          )}

          <div className="product-footer">
            <div className="product-price">
              {hasDiscount && (
                <span className="old-price">{product.price.toLocaleString()}</span>
              )}
              <span className="current-price">{price.toLocaleString()} so'm</span>
            </div>

            <button className="add-btn" onClick={handleAddToCart}>
              <span className="plus-icon">+</span>
            </button>
          </div>
        </div>
      </div>

      {showModal && (
        <ProductModal 
          product={product} 
          onClose={() => setShowModal(false)} 
        />
      )}
    </>
  );
};

export default ProductCard;