import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import ProductCard from '../components/ProductCard';
import CategorySlider from '../components/CategorySlider';
import '../styles/Home.css';

const Home = () => {
  const navigate = useNavigate();
  const { categories, products, fetchProducts, loading, t } = useApp();
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    fetchProducts();
  }, []);

  const handleCategoryClick = (categoryId) => {
    setSelectedCategory(categoryId);
    fetchProducts(categoryId);
  };

  const handleSearch = (e) => {
    const query = e.target.value;
    setSearchQuery(query);
    
    if (query.length >= 2) {
      fetchProducts(selectedCategory, query);
    } else if (query.length === 0) {
      fetchProducts(selectedCategory);
    }
  };

  return (
    <div className="home-page">
      {/* Header */}
      <div className="home-header">
        <div className="search-box">
          <span className="search-icon">🔍</span>
          <input
            type="text"
            placeholder={t('search')}
            value={searchQuery}
            onChange={handleSearch}
          />
        </div>
      </div>

      {/* Promo Banner */}
      <div className="promo-banner">
        <div className="promo-content">
          <h2>🎉 Har kuni yangi aksiyalar!</h2>
          <p>20% chegirma barcha kombolarga</p>
        </div>
      </div>

      {/* Category Slider */}
      <CategorySlider
        categories={categories}
        selectedCategory={selectedCategory}
        onCategoryClick={handleCategoryClick}
      />

      {/* Products Grid */}
      <div className="products-section">
        <h3 className="section-title">
          {selectedCategory 
            ? categories.find(c => c.id === selectedCategory)?.name_uz 
            : 'Barcha mahsulotlar'}
        </h3>

        {loading ? (
          <div className="loading">Yuklanmoqda...</div>
        ) : (
          <div className="products-grid">
            {products.map(product => (
              <ProductCard key={product.id} product={product} />
            ))}
          </div>
        )}

        {!loading && products.length === 0 && (
          <div className="empty-state">
            <p>😔 Mahsulotlar topilmadi</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Home;