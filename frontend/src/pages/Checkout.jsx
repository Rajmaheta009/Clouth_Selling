import { ArrowRight, Check } from 'lucide-react'
import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import api from '../services/api'

export default function Checkout() {
  const { user } = useAuth()
  const { cart } = useCart()
  const navigate = useNavigate()
  const [address, setAddress] = useState({ full_name: user?.name || '', phone: '', address_line1: '', city: '', state: '', postal_code: '', country: 'India' })
  const [couponCode, setCouponCode] = useState('')
  const [discount, setDiscount] = useState('0.00')
  const [paymentMethod, setPaymentMethod] = useState('cod')
  const [message, setMessage] = useState('')
  const [submitting, setSubmitting] = useState(false)
  if (!user) return <Navigate to="/login" replace />
  if (!cart.item_count) return <section className="mx-auto max-w-2xl px-5 py-24 text-center"><h1 className="font-serif text-4xl">Your bag is empty.</h1><Link to="/products" className="mt-7 inline-flex items-center gap-2 text-xs font-bold uppercase tracking-[0.16em]">Return to shop <ArrowRight size={15} /></Link></section>

  async function validateCoupon() {
    const { data } = await api.post('/coupons/validate', { code: couponCode, subtotal: cart.subtotal })
    setDiscount(data.valid ? data.discount : '0.00')
    setMessage(data.message)
  }

  async function submit(event) {
    event.preventDefault(); setSubmitting(true); setMessage('')
    try {
      const { data } = await api.post('/orders', { shipping_address: address, payment_method: paymentMethod, coupon_code: couponCode || null, idempotency_key: `FB-${Date.now()}-${Math.random().toString(36).slice(2, 8)}` })
      navigate(`/account/orders/${data.id}`)
    } catch (error) { setMessage(error.response?.data?.detail || 'We could not create your order.') } finally { setSubmitting(false) }
  }

  return <section className="mx-auto max-w-6xl px-5 py-12 lg:px-10 lg:py-20"><p className="mb-3 text-xs font-semibold uppercase tracking-[0.22em] text-[#c96e4b]">Almost yours</p><h1 className="font-serif text-5xl tracking-[-0.04em]">Checkout</h1><form onSubmit={submit} className="mt-10 grid gap-12 lg:grid-cols-[1fr_360px]"><div><div className="border-b border-[#d6d0c6] pb-8"><div className="mb-6 flex items-center gap-3"><span className="flex h-7 w-7 items-center justify-center bg-[#19332c] text-xs text-[#f6f2eb]">1</span><h2 className="font-serif text-2xl">Shipping address</h2></div><div className="grid gap-5 sm:grid-cols-2">{[['full_name','Full name'],['phone','Phone'],['address_line1','Address'],['city','City'],['state','State'],['postal_code','Postal code']].map(([key,label]) => <label key={key} className="text-xs font-bold uppercase tracking-[0.14em]">{label}<input required value={address[key]} onChange={(event) => setAddress({ ...address, [key]: event.target.value })} className="mt-2 block w-full border-b border-[#bdb7ad] bg-transparent py-3 text-sm font-normal normal-case tracking-normal outline-none" /></label>)}</div></div><div className="border-b border-[#d6d0c6] py-8"><div className="mb-6 flex items-center gap-3"><span className="flex h-7 w-7 items-center justify-center bg-[#19332c] text-xs text-[#f6f2eb]">2</span><h2 className="font-serif text-2xl">Payment</h2></div><label className="flex items-center gap-3 border border-[#bdb7ad] p-4 text-sm"><input type="radio" checked={paymentMethod === 'cod'} onChange={() => setPaymentMethod('cod')} /> Cash on delivery</label><label className="mt-3 flex items-center gap-3 border border-[#bdb7ad] p-4 text-sm"><input type="radio" checked={paymentMethod === 'razorpay'} onChange={() => setPaymentMethod('razorpay')} /> Razorpay</label></div>{message && <p className="mt-6 text-sm text-[#c96e4b]">{message}</p>}<button disabled={submitting} className="mt-8 flex w-full items-center justify-center gap-3 bg-[#19332c] px-5 py-4 text-xs font-bold uppercase tracking-[0.16em] text-[#f6f2eb] disabled:opacity-50">{submitting ? 'Creating order...' : 'Place order'} <Check size={15} /></button></div><aside className="h-fit bg-[#eee8dd] p-6 sm:p-8"><h2 className="font-serif text-3xl">Order summary</h2><div className="mt-7 flex gap-3 border-b border-[#c9c0b4] pb-5"><input value={couponCode} onChange={(event) => setCouponCode(event.target.value.toUpperCase())} className="min-w-0 flex-1 border-b border-[#19332c] bg-transparent py-2 text-sm outline-none" placeholder="Coupon code" /><button type="button" onClick={validateCoupon} className="text-xs font-bold uppercase tracking-[0.14em]">Apply</button></div><div className="mt-5 flex justify-between text-sm"><span>Subtotal</span><span>Rs. {Number(cart.subtotal).toLocaleString('en-IN')}</span></div><div className="mt-3 flex justify-between text-sm"><span>Discount</span><span>- Rs. {Number(discount).toLocaleString('en-IN')}</span></div><div className="mt-4 flex justify-between border-t border-[#19332c] pt-4 font-semibold"><span>Final total</span><span>Rs. {Math.max(0, Number(cart.subtotal) - Number(discount)).toLocaleString('en-IN')}</span></div></aside></form></section>
}
