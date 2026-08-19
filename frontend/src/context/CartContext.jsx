import { createContext, useContext, useEffect, useState } from 'react'

import api from '../services/api'

const CART_SESSION_KEY = 'friends_brand_cart_session'
const CartContext = createContext(null)

function sessionId() {
  return localStorage.getItem(CART_SESSION_KEY)
}

function saveSession(id) {
  if (id) localStorage.setItem(CART_SESSION_KEY, id)
}

function headers() {
  const id = sessionId()
  return id ? { 'X-Cart-Session': id } : undefined
}

export function CartProvider({ children }) {
  const [cart, setCart] = useState({ items: [], subtotal: '0.00', item_count: 0 })
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')

  async function syncCart() {
    const { data } = await api.get('/cart', { headers: headers() })
    saveSession(data.session_id)
    setCart(data)
    return data
  }

  useEffect(() => {
    syncCart().catch(() => setError('Your bag is unavailable right now.')).finally(() => setIsLoading(false))
  }, [])

  async function addItem(productVariantId, quantity = 1) {
    const { data } = await api.post('/cart/items', { product_variant_id: productVariantId, quantity }, { headers: headers() })
    saveSession(data.session_id)
    setCart(data)
    return data
  }

  async function updateItem(itemId, quantity) {
    const { data } = await api.put(`/cart/items/${itemId}`, { quantity }, { headers: headers() })
    saveSession(data.session_id)
    setCart(data)
    return data
  }

  async function removeItem(itemId) {
    const { data } = await api.delete(`/cart/items/${itemId}`, { headers: headers() })
    saveSession(data.session_id)
    setCart(data)
    return data
  }

  async function clearCart() {
    try {
      await api.delete('/cart', { headers: headers() })
    } catch (_) {}
    setCart({ items: [], subtotal: '0.00', item_count: 0 })
  }

  return <CartContext.Provider value={{ cart, isLoading, error, addItem, updateItem, removeItem, clearCart, refreshCart: syncCart }}>{children}</CartContext.Provider>
}

export function useCart() {
  const context = useContext(CartContext)
  if (!context) throw new Error('useCart must be used within CartProvider')
  return context
}
