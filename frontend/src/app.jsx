import { Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './auth.jsx';
import { Header, Footer } from './layout.jsx';
import { HomePage, ProductPage, CartPage, CheckoutPage, OrderSuccessPage, OrdersPage, AuthPage } from './pages.jsx';

function Guard({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <main className="content-page">Checking your session…</main>;
  return user ? children : <Navigate to="/login" replace />;
}

function Store() {
  return <><Header /><Routes>
    <Route path="/" element={<HomePage />} />
    <Route path="/products/:productId" element={<ProductPage />} />
    <Route path="/cart" element={<Guard><CartPage /></Guard>} />
    <Route path="/checkout" element={<Guard><CheckoutPage /></Guard>} />
    <Route path="/order-success" element={<Guard><OrderSuccessPage /></Guard>} />
    <Route path="/orders" element={<Guard><OrdersPage /></Guard>} />
    <Route path="/login" element={<AuthPage mode="login" />} />
    <Route path="/register" element={<AuthPage mode="register" />} />
    <Route path="*" element={<main className="not-found"><h1>Page not found</h1><a href="/">Return to ShopSure</a></main>} />
  </Routes><Footer /></>;
}

export default function App() { return <AuthProvider><Store /></AuthProvider>; }

