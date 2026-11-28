import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './lib/auth'
import { CartProvider } from './lib/cart'

import DashboardLayout from './components/DashboardLayout'
import StorefrontLayout from './components/StorefrontLayout'

import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'

import OverviewPage from './pages/dashboard/OverviewPage'
import StorePage from './pages/dashboard/StorePage'
import ProductsPage from './pages/dashboard/ProductsPage'
import InventoryPage from './pages/dashboard/InventoryPage'
import OrdersPage from './pages/dashboard/OrdersPage'
import AnalyticsPage from './pages/dashboard/AnalyticsPage'
import ConnectPage from './pages/dashboard/ConnectPage'
import ActivityPage from './pages/dashboard/ActivityPage'
import SettingsPage from './pages/dashboard/SettingsPage'

import StoreHome from './pages/storefront/StoreHome'
import ProductDetail from './pages/storefront/ProductDetail'
import CartPage from './pages/storefront/CartPage'
import CheckoutPage from './pages/storefront/CheckoutPage'
import OrderTracking from './pages/storefront/OrderTracking'

function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-bg">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent"></div>
      </div>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return children
}

export default function App() {
  return (
    <AuthProvider>
      <CartProvider>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<OverviewPage />} />
            <Route path="store" element={<StorePage />} />
            <Route path="products" element={<ProductsPage />} />
            <Route path="inventory" element={<InventoryPage />} />
            <Route path="orders" element={<OrdersPage />} />
            <Route path="analytics" element={<AnalyticsPage />} />
            <Route path="connect" element={<ConnectPage />} />
            <Route path="activity" element={<ActivityPage />} />
            <Route path="settings" element={<SettingsPage />} />
          </Route>

          <Route path="/store/:slug" element={<StorefrontLayout />}>
            <Route index element={<StoreHome />} />
            <Route path="product/:id" element={<ProductDetail />} />
            <Route path="cart" element={<CartPage />} />
            <Route path="checkout" element={<CheckoutPage />} />
            <Route path="order/:token" element={<OrderTracking />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </CartProvider>
    </AuthProvider>
  )
}
