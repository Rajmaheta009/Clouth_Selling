import { Navigate, Route, Routes } from "react-router-dom";

import SiteLayout from "../components/SiteLayout";
import { AuthProvider } from "../context/AuthContext";
import { CartProvider } from "../context/CartContext";
import Account from "./Account";
import AuthPage from "./AuthPage";
import Home from "./Home";
import PagePlaceholder from "./PagePlaceholder";
import Products from "./Products";
import ProductDetail from "./ProductDetail";
import CartPage from "./CartPage";
import ProtectedRoute from "./ProtectedRoute";
import Checkout from "./Checkout";
import Orders from "./Orders";
import OrderDetail from "./OrderDetail";
import Wishlist from "./Wishlist";
import Contact from "./Contact";
import AdminDashboard from "./AdminDashboard";
import AdminRoute from "./AdminRoute";

export default function AppRoutes() {
  return (
    <AuthProvider>
      <CartProvider>
      <Routes>
        <Route element={<SiteLayout />}>
          <Route index element={<Home />} />
          <Route path="products" element={<Products />} />
          <Route path="products/:productId" element={<ProductDetail />} />
          <Route path="login" element={<AuthPage />} />
          <Route path="register" element={<AuthPage mode="register" />} />
          <Route
            path="collections"
            element={
              <PagePlaceholder title="Collections with a point of view." />
            }
          />
          <Route
            path="about"
            element={
              <PagePlaceholder
                eyebrow="The brand"
                title="Clothing that leaves room for living."
              />
            }
          />
          <Route path="contact" element={<Contact />} />
          <Route path="search" element={<Products />} />
          <Route path="cart" element={<CartPage />} />
          <Route path="checkout" element={<Checkout />} />
          <Route path="*" element={<Navigate to="/" replace />} />
          <Route element={<ProtectedRoute />}>
            <Route path="account" element={<Account />} />
            <Route path="account/orders" element={<Orders />} />
            <Route path="account/orders/:orderId" element={<OrderDetail />} />
            <Route
              path="account/profile"
              element={<PagePlaceholder title="Your profile." />}
            />
            <Route
              path="wishlist"
              element={<Wishlist />}
            />
          </Route>
          <Route element={<AdminRoute />}><Route path="admin" element={<AdminDashboard />} /></Route>
        </Route>
      </Routes>
      </CartProvider>
    </AuthProvider>
  );
}
