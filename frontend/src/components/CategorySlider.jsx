import React from 'react';

const CategorySlider = ({ categories, selectedCategory, onCategoryClick }) => {
  return (
    <div className="category-slider">
      <div className="category-list">
        <div 
          className={`category-item ${!selectedCategory ? 'active' : ''}`}
          onClick={() => onCategoryClick(null)}
        >
          <div className="category-icon">
            <span style={{ fontSize: '24px' }}>🍽️</span>
          </div>
          <div className="category-name">Hammasi</div>
        </div>

        {categories.map(category => (
          <div 
            key={category.id}
            className={`category-item ${selectedCategory === category.id ? 'active' : ''}`}
            onClick={() => onCategoryClick(category.id)}
          >
            <div className="category-icon">
              <img 
                src={category.image_url || '/category-placeholder.png'} 
                alt={category.name_uz}
                onError={(e) => e.target.innerHTML = '🍔'}
              />
            </div>
            <div className="category-name">{category.name_uz}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default CategorySlider;