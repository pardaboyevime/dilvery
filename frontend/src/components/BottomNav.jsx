// BottomNav.jsx
import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { useApp } from '../context/AppContext';

const BottomNav = () => {
  const { t } = useApp();
  const location = useLocation();

  // Checkout sahifasida bottom nav ko'rsatmaslik
  if (location.pathname === '/checkout') {
    return null;
  }

  return (
    <nav className="bottom-nav">
      <NavLink to="/" className="nav-item">
        <span>🏠</span>
        <div>{t('home')}</div>
      </NavLink>

      <NavLink to="/cart" className="nav-item">
        <span>🛒</span>
        <div>{t('cart')}</div>
      </NavLink>

      <NavLink to="/profile" className="nav-item">
        <span>👤</span>
        <div>{t('profile')}</div>
      </NavLink>
    </nav>
  );
};

export default BottomNav;
