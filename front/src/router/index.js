import { createRouter, createWebHistory } from 'vue-router'
import Home from '../pages/Home.vue'
import Profile from '../pages/Profile.vue'
import ProfileEdit from '../pages/ProfileEdit.vue'
import Categories from "../pages/Categories.vue";
import products from "../pages/Products.vue";
import Branches from "../pages/Branches.vue";
import Analytics from "../pages/Analytics.vue";

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/profile', name: 'Profile', component: Profile },
  { path: '/profile/edit', name: 'ProfileEdit', component: ProfileEdit },
  { path: '/profile/address/:id', name: 'AddressEdit', component: () => import('../pages/AddressEdit.vue') },
  { path: '/cart', name: "Cart", component: () => import('../pages/Cart.vue') },
  { path: '/orders', name: "Orders", component: () => import('../pages/Orders.vue') },
  { path: '/restaurants', name: "restaurants", component: () => import('../pages/Restaurants.vue') },
  { path: "/admin/categories", component: Categories },
  { path: '/admin/login', name: 'AdminLogin', component: () => import('../pages/AdminLogin.vue') },
  { path: "/admin/analytics", component: Analytics },
  { path: "/admin/products", component: products },
  { path: "/admin/branches", component: Branches },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// // Auth guard
// router.beforeEach((to, from, next) => {
//   if (to.meta.requiresAuth) {
//     const telegramId = 8189860290
    
//     if (!telegramId) {
//       next('/')
//       return
//     }
//   }
//   next()
// })

// // Cookie o'qish funksiyasi
// function getCookie(name) {
//   const value = `; ${document.cookie}`
//   const parts = value.split(`; ${name}=`)
//   if (parts.length === 2) return parts.pop().split(';').shift()
// }

export default router