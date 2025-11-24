import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './styles/App.css';

// Context
import { AppProvider } from './context/AppContext';
import { CartProvider } from './context/CartContext';

// Pages
import Home from './pages/Home';
import Category from './pages/Category';
import Cart from './pages/Cart';
import Checkout from './pages/Checkout';
import Profile from './pages/Profile';

// Components
import BottomNav from './components/BottomNav';
import CartButton from './components/CartButton';

// Telegram WebApp SDK
const tg = window.Telegram?.WebApp;

function App() {
  useEffect(() => {
    // Telegram WebApp sozlamalari
    if (tg) {
      tg.ready();
      tg.expand();
      tg.enableClosingConfirmation();
      
      // Theme
      document.documentElement.style.setProperty('--tg-theme-bg-color', tg.backgroundColor || '#ffffff');
      document.documentElement.style.setProperty('--tg-theme-text-color', tg.textColor || '#000000');
    }
  }, []);

  return (
    <Router>
      <AppProvider>
        <CartProvider>
          <div className="app">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/category/:id" element={<Category />} />
              <Route path="/cart" element={<Cart />} />
              <Route path="/checkout" element={<Checkout />} />
              <Route path="/profile" element={<Profile />} />
            </Routes>
            
            <CartButton />
            <BottomNav />
          </div>
        </CartProvider>
      </AppProvider>
    </Router>
  );
}

export default App;