import React, { createContext, useContext, useState, useEffect } from 'react';

const CartContext = createContext();

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within CartProvider');
  }
  return context;
};

export const CartProvider = ({ children }) => {
  const [cart, setCart] = useState([]);

  // Cart'ni localStorage'dan yuklash
  useEffect(() => {
    const savedCart = JSON.parse(localStorage.getItem('evos_cart') || '[]');
    setCart(savedCart);
  }, []);

  // Cart o'zgarganda saqlash
  useEffect(() => {
    localStorage.setItem('evos_cart', JSON.stringify(cart));
  }, [cart]);

  // Mahsulot qo'shish
  const addToCart = (product, quantity = 1, options = {}) => {
    setCart(prevCart => {
      const existingIndex = prevCart.findIndex(
        item => item.id === product.id && JSON.stringify(item.options) === JSON.stringify(options)
      );

      if (existingIndex >= 0) {
        const newCart = [...prevCart];
        newCart[existingIndex].quantity += quantity;
        return newCart;
      }

      return [...prevCart, {
        id: product.id,
        name: product.name_uz,
        price: product.sale_price || product.price,
        image: product.image_url,
        quantity,
        options
      }];
    });
  };

  // Miqdorni yangilash
  const updateQuantity = (index, quantity) => {
    if (quantity <= 0) {
      removeFromCart(index);
      return;
    }

    setCart(prevCart => {
      const newCart = [...prevCart];
      newCart[index].quantity = quantity;
      return newCart;
    });
  };

  // O'chirish
  const removeFromCart = (index) => {
    setCart(prevCart => prevCart.filter((_, i) => i !== index));
  };

  // Tozalash
  const clearCart = () => {
    setCart([]);
  };

  // Jami summa
  const getTotalPrice = () => {
    return cart.reduce((total, item) => total + (item.price * item.quantity), 0);
  };

  // Jami mahsulotlar soni
  const getTotalItems = () => {
    return cart.reduce((total, item) => total + item.quantity, 0);
  };

  return (
    <CartContext.Provider value={{
      cart,
      addToCart,
      updateQuantity,
      removeFromCart,
      clearCart,
      getTotalPrice,
      getTotalItems
    }}>
      {children}
    </CartContext.Provider>
  );
};