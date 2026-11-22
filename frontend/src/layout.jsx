import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from './api.js';
import { useAuth } from './auth.jsx';

export function Header() {
  const { user, signOut } = useAuth();
  const [query, setQuery] = useState('');
  const [count, setCount] = useState(0);
  const navigate = useNavigate();
  useEffect(() => {
    let active = true;
    const refreshCount = () => user ? api('/api/cart').then(data => active && setCount(data.item_count)).catch(() => {}) : setCount(0);
    refreshCount();
    window.addEventListener('shopsure:cart-updated', refreshCount);
    return () => { active = false; window.removeEventListener('shopsure:cart-updated', refreshCount); };
  }, [user]);
  function search(event) { event.preventDefault(); navigate(`/?q=${encodeURIComponent(query)}`); }
  return <>
    <div className="topbar"><Link className="brand" to="/"><span className="brand-icon">S</span>shop<span>sure</span></Link><div className="delivery"><small>Delivering to</small><b>your doorstep</b></div><form className="searchbar" onSubmit={search}><select aria-label="Product category"><option>All</option></select><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search ShopSure" aria-label="Search products"/><button aria-label="Search">⌕</button></form><div className="header-actions">{user ? <button className="header-account" onClick={signOut}><small>Hello, {user.name.split(' ')[0]}</small><b>Sign out</b></button> : <Link className="header-account" to="/login"><small>Hello, sign in</small><b>Account & Lists</b></Link>}<Link className="orders-link" to={user ? '/orders' : '/login'}><small>Returns</small><b>& Orders</b></Link><Link className="cart-link" to="/cart"><span>🛒</span><b>{count}</b><strong>Cart</strong></Link></div></div>
    <nav className="subnav"><Link to="/">☰ &nbsp; All</Link><Link to="/?category=Electronics">Electronics</Link><Link to="/?category=Home">Home</Link><Link to="/?category=Kitchen">Kitchen</Link><Link to="/?category=Fashion">Fashion</Link><span>Everyday essentials, delivered simply</span></nav>
  </>;
}

export function Footer() { return <footer className="site-footer"><Link to="/">ShopSure</Link><span>Thoughtful everyday finds · Demo storefront</span><a href="#top">Back to top ↑</a></footer>; }

