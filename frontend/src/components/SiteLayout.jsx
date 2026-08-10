import { Menu, Search, ShoppingBag, UserRound, X } from 'lucide-react'
import { useState } from 'react'
import { Link, NavLink, Outlet } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'

const navItems = [
  { label: 'Shop', to: '/products' },
  { label: 'Collections', to: '/collections' },
  { label: 'Our story', to: '/about' },
  { label: 'Contact', to: '/contact' },
]

export default function SiteLayout() {
  const [menuOpen, setMenuOpen] = useState(false)
  const { user } = useAuth()
  return <div className="min-h-screen bg-[#f6f2eb] text-[#19332c]">
    <div className="bg-[#19332c] px-5 py-2 text-center text-[10px] font-semibold uppercase tracking-[0.22em] text-[#f6f2eb]">Complimentary shipping on orders over Rs. 2,500</div>
    <header className="sticky top-0 z-20 border-b border-[#d6d0c6]/70 bg-[#f6f2eb]/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-5 lg:px-10">
        <button className="lg:hidden" onClick={() => setMenuOpen((open) => !open)} aria-label={menuOpen ? 'Close menu' : 'Open menu'}>{menuOpen ? <X size={21} strokeWidth={1.5} /> : <Menu size={21} strokeWidth={1.5} />}</button>
        <Link to="/" className="font-serif text-2xl tracking-[-0.04em]">FRIEND'S BRAND<span className="text-[#c96e4b]">.</span></Link>
        <nav className="hidden items-center gap-8 text-xs font-semibold uppercase tracking-[0.16em] lg:flex">{navItems.map((item) => <NavLink key={item.to} to={item.to} className={({ isActive }) => isActive ? 'text-[#c96e4b]' : ''}>{item.label}</NavLink>)}</nav>
        <div className="flex items-center gap-4"><Link to="/search" aria-label="Search"><Search size={19} strokeWidth={1.5} /></Link><Link to={user ? '/account' : '/login'} aria-label="Account"><UserRound size={18} strokeWidth={1.5} /></Link><Link to="/cart" aria-label="Shopping bag"><ShoppingBag size={19} strokeWidth={1.5} /></Link></div>
      </div>
      {menuOpen && <nav className="border-t border-[#d6d0c6] px-5 py-5 lg:hidden">{navItems.map((item) => <NavLink key={item.to} onClick={() => setMenuOpen(false)} to={item.to} className="block border-b border-[#d6d0c6] py-3 text-xs font-bold uppercase tracking-[0.16em]">{item.label}</NavLink>)}</nav>}
    </header>
    <Outlet />
    <footer className="mx-auto flex max-w-7xl flex-col gap-4 px-5 py-10 text-xs uppercase tracking-[0.16em] text-[#6d7d75] sm:flex-row sm:items-center sm:justify-between lg:px-10"><span>© 2026 Friend's Brand</span><span>Considered clothing, made in India</span></footer>
  </div>
}
