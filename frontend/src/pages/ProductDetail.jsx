import { ArrowLeft, ArrowRight, Heart, Minus, Plus, ShoppingBag } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { useCart } from '../context/CartContext'
import api from '../services/api'

function formatPrice(value) { return `Rs. ${Number(value).toLocaleString('en-IN')}` }

export default function ProductDetail() {
  const { productId } = useParams()
  const { addItem } = useCart()
  const [product, setProduct] = useState(null)
  const [selectedVariant, setSelectedVariant] = useState(null)
  const [selectedImage, setSelectedImage] = useState(0)
  const [quantity, setQuantity] = useState(1)
  const [status, setStatus] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    api.get(`/products/${productId}`)
      .then(({ data }) => { setProduct(data); setSelectedVariant(data.variants?.find((variant) => variant.is_active && variant.stock_quantity > 0) || data.variants?.[0]) })
      .catch(() => setError('This piece could not be found.'))
  }, [productId])

  if (error) return <section className="mx-auto max-w-7xl px-5 py-24 text-center"><p className="font-serif text-3xl">{error}</p><Link to="/products" className="mt-6 inline-flex items-center gap-2 text-xs font-bold uppercase tracking-[0.16em]"><ArrowLeft size={15} /> Back to shop</Link></section>
  if (!product) return <section className="mx-auto max-w-7xl px-5 py-24 text-sm text-[#6d7d75]">Loading the piece...</section>

  const images = product.images || []
  const colors = [...new Set(product.variants?.map((variant) => variant.color) || [])]
  const sizes = [...new Set(product.variants?.map((variant) => variant.size) || [])]
  const price = selectedVariant?.sale_price || selectedVariant?.price || product.sale_price || product.base_price

  async function addToCart() {
    if (!selectedVariant) return
    setStatus('')
    try { await addItem(selectedVariant.id, quantity); setStatus('Added to your bag.') } catch (requestError) { setStatus(requestError.response?.data?.detail || 'Could not add this piece.') }
  }

  function chooseOption(key, value) {
    const next = product.variants.find((variant) => variant[key] === value && variant.is_active) || selectedVariant
    setSelectedVariant(next)
    setQuantity(1)
  }

  return <section className="mx-auto max-w-7xl px-5 py-10 lg:px-10 lg:py-16"><div className="grid gap-10 lg:grid-cols-[1.15fr_0.85fr] lg:gap-16"><div className="grid gap-3 sm:grid-cols-[92px_1fr]"><div className="order-2 flex gap-3 overflow-auto sm:order-1 sm:flex-col">{images.map((image, index) => <button type="button" key={image.id || image.image_url} onClick={() => setSelectedImage(index)} className={`shrink-0 overflow-hidden bg-[#d5c8b4] ${selectedImage === index ? 'ring-1 ring-[#19332c]' : ''}`}><img src={image.image_url} alt={image.alt_text || product.name} className="h-20 w-16 object-cover sm:h-24 sm:w-[92px]" /></button>)}</div><div className="order-1 overflow-hidden bg-[#d5c8b4] sm:order-2"><img src={images[selectedImage]?.image_url} alt={images[selectedImage]?.alt_text || product.name} className="aspect-[0.82] w-full object-cover" /></div></div><div className="lg:pt-4"><p className="text-xs font-semibold uppercase tracking-[0.22em] text-[#c96e4b]">{product.brand}</p><h1 className="mt-4 font-serif text-5xl leading-[0.96] tracking-[-0.05em]">{product.name}</h1><p className="mt-5 max-w-lg text-sm leading-6 text-[#6d7d75]">{product.short_description || product.description}</p><div className="mt-7 flex items-baseline gap-3"><span className="text-lg">{formatPrice(price)}</span>{product.sale_price && <span className="text-sm text-[#8b918b] line-through">{formatPrice(product.base_price)}</span>}</div><p className="mt-2 text-xs uppercase tracking-[0.14em] text-[#6d7d75]">SKU {selectedVariant?.sku || product.sku}</p><div className="mt-9 border-t border-[#d6d0c6] pt-6"><div className="flex items-center justify-between"><span className="text-xs font-bold uppercase tracking-[0.16em]">Color: {selectedVariant?.color || 'Select'}</span><span className="text-xs text-[#6d7d75]">{selectedVariant?.stock_quantity || 0} available</span></div><div className="mt-4 flex flex-wrap gap-2">{colors.map((color) => <button type="button" key={color} onClick={() => chooseOption('color', color)} className={`border px-4 py-2 text-xs ${selectedVariant?.color === color ? 'border-[#19332c] bg-[#19332c] text-[#f6f2eb]' : 'border-[#bdb7ad]'}`}>{color}</button>)}</div><p className="mt-7 text-xs font-bold uppercase tracking-[0.16em]">Size</p><div className="mt-4 flex flex-wrap gap-2">{sizes.map((size) => <button type="button" key={size} onClick={() => chooseOption('size', size)} className={`border px-4 py-2 text-xs ${selectedVariant?.size === size ? 'border-[#19332c] bg-[#19332c] text-[#f6f2eb]' : 'border-[#bdb7ad]'}`}>{size}</button>)}</div></div><div className="mt-8 flex gap-3"><div className="flex items-center border border-[#19332c]"><button type="button" className="p-3" onClick={() => setQuantity((value) => Math.max(1, value - 1))} aria-label="Decrease quantity"><Minus size={15} /></button><span className="w-8 text-center text-sm">{quantity}</span><button type="button" className="p-3" onClick={() => setQuantity((value) => Math.min(selectedVariant?.stock_quantity || 1, value + 1))} aria-label="Increase quantity"><Plus size={15} /></button></div><button type="button" disabled={!selectedVariant?.stock_quantity} onClick={addToCart} className="flex flex-1 items-center justify-center gap-3 bg-[#19332c] px-4 py-3 text-xs font-bold uppercase tracking-[0.16em] text-[#f6f2eb] disabled:opacity-50"><ShoppingBag size={16} /> Add to bag</button><button type="button" className="border border-[#19332c] p-3" aria-label="Save product"><Heart size={17} /></button></div>{status && <p className="mt-4 text-sm text-[#c96e4b]">{status}</p>}<div className="mt-10 grid gap-4 border-t border-[#d6d0c6] pt-6 text-sm leading-6 text-[#48635b] sm:grid-cols-2"><p><strong className="block text-xs uppercase tracking-[0.14em] text-[#19332c]">Shipping</strong>Complimentary delivery over Rs. 2,500.</p><p><strong className="block text-xs uppercase tracking-[0.14em] text-[#19332c]">Returns</strong>Easy returns within 7 days of delivery.</p></div></div></div><div className="mt-16 grid gap-8 border-t border-[#d6d0c6] pt-10 lg:grid-cols-2"><div><p className="mb-3 text-xs font-bold uppercase tracking-[0.16em]">About the piece</p><p className="max-w-lg text-sm leading-7 text-[#48635b]">{product.description}</p></div><Link to="/products" className="flex items-start gap-3 text-xs font-bold uppercase tracking-[0.16em]">Continue exploring <ArrowRight size={15} /></Link></div></section>
}
