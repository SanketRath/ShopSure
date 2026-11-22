import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { api } from './api.js';
import { useAuth } from './auth.jsx';

const money = value => `$${Number(value).toFixed(2)}`;
const stars = rating => <span className="stars">{'★'.repeat(Math.floor(rating))}<span>{'☆'.repeat(5 - Math.floor(rating))}</span></span>;

function ProductCard({ product }) {
  const { user } = useAuth();
  const [notice, setNotice] = useState('');
  async function addToCart(event) {
    event.preventDefault();
    if (!user) return window.location.assign('/login');
    try { await api(`/api/cart/items/${product.id}`, { method: 'POST', body: JSON.stringify({ quantity: 1 }) }); window.dispatchEvent(new Event('shopsure:cart-updated')); setNotice('Added to cart'); }
    catch (error) { setNotice(error.message); }
  }
  return <article className="product-card"><Link to={`/products/${product.id}`} className="product-photo"><img src={product.image} alt={product.name}/><span className="photo-badge">Popular pick</span></Link><div className="product-card-content"><p className="category-label">{product.category}</p><Link to={`/products/${product.id}`} className="product-name">{product.name}</Link><div className="rating-line">{stars(product.rating)} <small>{product.reviews.toLocaleString()}</small></div><div className="product-price">{money(product.price)}</div><p className="delivery-note">FREE delivery on eligible orders</p><button className="add-button" onClick={addToCart}>Add to Cart</button>{notice && <small className="inline-notice">{notice}</small>}</div></article>;
}

export function HomePage() {
  const location = useLocation();
  const params = new URLSearchParams(location.search);
  const query = params.get('q') || '';
  const category = params.get('category') || '';
  const [products, setProducts] = useState([]);
  const [error, setError] = useState('');
  useEffect(() => { api(`/api/products${location.search}`).then(setProducts).catch(e => setError(e.message)); }, [location.search]);
  return <main className="store-main">
    <section className="hero"><div className="hero-copy"><span className="hero-kicker">GOOD THINGS, RIGHT ON TIME</span><h1>Find your next<br/><em>everyday favorite.</em></h1><p>Thoughtful essentials for home, work and everywhere in between.</p><Link to="#collection" className="hero-cta">Explore the collection <b>→</b></Link></div><div className="hero-image"><img src="https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=1400&q=85" alt="Bright modern lifestyle store"/><div className="hero-sticker"><span>THE DAILY EDIT</span><b>small upgrades,<br/>big difference</b></div></div></section>
    <div className="benefit-strip"><span>✓ &nbsp; Carefully selected finds</span><span>↗ &nbsp; Easy, secure checkout</span><span>♡ &nbsp; Made for everyday</span></div>
    <section id="collection" className="collection"><div className="collection-heading"><div><p className="eyebrow">SHOP THE COLLECTION</p><h2>{query ? `Results for “${query}”` : category ? `${category} picks` : 'Popular right now'}</h2></div><span>{products.length} products</span></div>{error ? <p className="error-banner">{error}. Start the API and refresh.</p> : products.length ? <div className="product-grid">{products.map(product => <ProductCard key={product.id} product={product}/>)}</div> : <p className="empty-state">No products found. Try another search.</p>}</section>
  </main>;
}

export function ProductPage() {
  const { productId } = useParams();
  const { user } = useAuth();
  const [product, setProduct] = useState(null);
  const [message, setMessage] = useState('');
  useEffect(() => { api(`/api/products/${productId}`).then(setProduct).catch(e => setMessage(e.message)); }, [productId]);
  async function add() {
    if (!user) return window.location.assign('/login');
    try { await api(`/api/cart/items/${product.id}`, { method: 'POST', body: JSON.stringify({ quantity: 1 }) }); window.dispatchEvent(new Event('shopsure:cart-updated')); setMessage('Added to your cart.'); }
    catch (e) { setMessage(e.message); }
  }
  if (!product) return <main className="content-page">{message || 'Loading product…'}</main>;
  return <main className="content-page product-detail"><div className="detail-photo"><img src={product.image} alt={product.name}/></div><div className="detail-copy"><p className="eyebrow">{product.category.toUpperCase()}</p><h1>{product.name}</h1><div className="rating-line">{stars(product.rating)} <small>{product.reviews.toLocaleString()} customer reviews</small></div><div className="detail-price">{money(product.price)}</div><p>{product.description}</p><div className="detail-delivery"><b>FREE delivery</b><br/>Available while supplies last · {product.stock} in stock</div><button className="buy-button" onClick={add}>Add to Cart</button>{message && <p className="inline-notice">{message}</p>}<p className="demo-note">Secure demo storefront · No payment is collected here.</p></div></main>;
}

export function CartPage() {
  const [cart, setCart] = useState(null);
  const [error, setError] = useState('');
  async function refresh() { try { setCart(await api('/api/cart')); } catch (e) { setError(e.message); } }
  useEffect(() => { refresh(); }, []);
  async function quantity(productId, value) {
    if (value < 1) return api(`/api/cart/items/${productId}`, { method: 'DELETE' }).then(() => { window.dispatchEvent(new Event('shopsure:cart-updated')); return refresh(); }).catch(e => setError(e.message));
    try { await api(`/api/cart/items/${productId}`, { method: 'PUT', body: JSON.stringify({ quantity: value }) }); window.dispatchEvent(new Event('shopsure:cart-updated')); await refresh(); } catch (e) { setError(e.message); }
  }
  if (!cart) return <main className="content-page">{error || 'Loading your cart…'}</main>;
  return <main className="content-page cart-page"><div className="cart-panel"><div className="cart-title"><h1>Shopping Cart</h1><span>Price</span></div>{cart.items.length ? cart.items.map(({ product, quantity: qty }) => <article className="cart-item" key={product.id}><Link to={`/products/${product.id}`}><img src={product.image} alt=""/></Link><div className="cart-item-info"><Link to={`/products/${product.id}`} className="product-name">{product.name}</Link><p className="stock-note">In stock · Ships from ShopSure</p><p className="delivery-note">FREE delivery on eligible orders</p><div className="quantity-control"><button aria-label="Decrease quantity" onClick={() => quantity(product.id, qty - 1)}>−</button><b>{qty}</b><button aria-label="Increase quantity" onClick={() => quantity(product.id, qty + 1)}>+</button><button className="remove-link" onClick={() => quantity(product.id, 0)}>Delete</button></div></div><strong>{money(product.price * qty)}</strong></article>) : <div className="cart-empty"><span>🛍</span><h2>Your ShopSure cart is empty</h2><Link to="/" className="primary-link">Discover popular picks</Link></div>}{error && <p className="error-banner">{error}</p>}</div><aside className="subtotal-card"><p>Subtotal ({cart.item_count} items): <b>{money(cart.subtotal)}</b></p><small>Shipping and taxes calculated at checkout.</small><Link className="buy-button" to={cart.items.length ? '/checkout' : '/'}>Proceed to checkout</Link><span className="demo-note">Demo checkout · no payment collected</span></aside></main>;
}

export function CheckoutPage() {
  const [cart, setCart] = useState(null);
  const [error, setError] = useState('');
  const navigate = useNavigate();
  useEffect(() => { api('/api/cart').then(setCart).catch(e => setError(e.message)); }, []);
  async function submit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const payload = Object.fromEntries(form.entries());
    try { const order = await api('/api/checkout', { method: 'POST', body: JSON.stringify(payload) }); window.dispatchEvent(new Event('shopsure:cart-updated')); sessionStorage.setItem('shopsure_last_order', JSON.stringify(order)); navigate('/order-success'); }
    catch (e) { setError(e.message); }
  }
  if (!cart) return <main className="content-page">{error || 'Loading checkout…'}</main>;
  if (!cart.items.length) return <main className="content-page cart-empty"><h1>Your cart is empty</h1><Link to="/" className="primary-link">Continue shopping</Link></main>;
  return <main className="content-page checkout-page"><div><p className="eyebrow">ALMOST THERE</p><h1>Secure checkout</h1><p className="checkout-subtitle">Your order ships right to your door.</p>{error && <p className="error-banner">{error}</p>}<form id="checkout-form" onSubmit={submit} className="checkout-form"><section><h2>1. Shipping address</h2><div className="form-grid"><label>Full name<input name="shipping_name" required minLength="2" maxLength="100"/></label><label className="wide">Street address<input name="address" required minLength="5" maxLength="250" placeholder="House number and street"/></label><label>City<input name="city" required minLength="2" maxLength="100"/></label><label>Postal code<input name="postal_code" required minLength="3" maxLength="20"/></label></div></section><section><h2>2. Payment method</h2><label className="payment-option"><input type="radio" name="payment_method" value="card" defaultChecked/> Credit or debit card <span>Demo payment only</span></label><label className="payment-option"><input type="radio" name="payment_method" value="cash_on_delivery"/> Cash on delivery <span>Sample transaction</span></label><p className="demo-note">This project simulates checkout. Do not enter or store real card details.</p></section></form></div><aside className="order-summary"><h2>Order summary</h2>{cart.items.map(({ product, quantity }) => <div className="summary-line" key={product.id}><span>{product.name} × {quantity}</span><b>{money(product.price * quantity)}</b></div>)}<div className="summary-line"><span>Shipping</span><b>FREE</b></div><div className="summary-line grand-total"><b>Order total</b><b>{money(cart.subtotal)}</b></div><button form="checkout-form" type="submit" className="buy-button">Place your order</button><small>By placing your order, you agree this is a simulated transaction.</small></aside></main>;
}

export function OrderSuccessPage() {
  const { user } = useAuth();
  const [orders, setOrders] = useState([]);
  useEffect(() => { api('/api/orders').then(setOrders).catch(() => {}); }, []);
  const lastOrder = (() => { try { return JSON.parse(sessionStorage.getItem('shopsure_last_order') || 'null'); } catch { return null; } })();
  return <main className="content-page success-page"><div className="success-mark">✓</div><p className="eyebrow">ORDER CONFIRMED</p><h1>Thanks, {user?.name.split(' ')[0]}!</h1><p>Your sample transaction is complete. No payment was collected.</p>{lastOrder && <div className="success-order"><span>Order number</span><b>{lastOrder.id}</b><span>Order total</span><b>{money(lastOrder.total)}</b><span>Status</span><b>{lastOrder.status}</b></div>}<h2>Recent orders</h2>{orders.length ? orders.map(order => <div className="order-row" key={order.id}><span>{order.id}</span><span>{order.created_at.slice(0, 10)}</span><b>{money(order.total)}</b></div>) : <p className="demo-note">Your order history appears here.</p>}<Link className="primary-link" to="/">Continue shopping</Link></main>;
}

export function OrdersPage() {
  const [orders, setOrders] = useState(null);
  useEffect(() => { api('/api/orders').then(setOrders).catch(() => setOrders([])); }, []);
  return <main className="content-page orders-page"><p className="eyebrow">YOUR ACCOUNT</p><h1>Your orders</h1><p className="checkout-subtitle">A history of your ShopSure sample transactions.</p>{orders === null ? <p>Loading orders…</p> : orders.length ? orders.map(order => <article className="order-card" key={order.id}><div className="order-card-head"><span>ORDER PLACED<br/><b>{order.created_at.slice(0, 10)}</b></span><span>TOTAL<br/><b>{money(order.total)}</b></span><span>ORDER #<br/><b>{order.id}</b></span><strong>{order.status}</strong></div><div className="order-card-body">{order.items.map(item => <div key={item.product_id}><b>{item.name}</b><span>Qty {item.quantity} · {money(item.unit_price)} each</span></div>)}<small>Payment: {order.payment_method === 'card' ? 'Demo card transaction' : 'Cash on delivery'}</small></div></article>) : <div className="cart-empty"><h2>No orders yet</h2><Link className="primary-link" to="/">Explore the collection</Link></div>}</main>;
}

export function AuthPage({ mode }) {
  const register = mode === 'register';
  const { signIn, user, loading } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState('');
  if (loading) return <main className="auth-shell">Checking your session…</main>;
  if (user) return <main className="auth-shell"><div className="auth-card"><h1>You're signed in</h1><Link to="/">Continue shopping</Link></div></main>;
  async function submit(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    try { await signIn(form.get('email'), form.get('password'), register, form.get('name')); navigate('/'); }
    catch (e) { setError(e.message); }
  }
  return <main className="auth-shell"><Link className="auth-logo" to="/">shop<span>sure</span></Link><div className="auth-card"><h1>{register ? 'Create account' : 'Sign in'}</h1>{error && <p className="error-banner">{error}</p>}<form onSubmit={submit}>{register && <label>Your name<input name="name" required minLength="2" maxLength="100" autoComplete="name"/></label>}<label>Email address<input type="email" name="email" required maxLength="254" autoComplete="email"/></label><label>Password<input type="password" name="password" required minLength="8" maxLength="128" autoComplete={register ? 'new-password' : 'current-password'}/></label>{!register && <p className="password-hint">Use your ShopSure account details to continue.</p>}<button className="buy-button">{register ? 'Create your ShopSure account' : 'Continue'}</button></form><p className="auth-terms">By continuing, you agree to ShopSure's demo Terms of Use and Privacy Notice.</p><div className="auth-switch">{register ? 'Already have an account?' : 'New to ShopSure?'} <Link to={register ? '/login' : '/register'}>{register ? 'Sign in' : 'Create your account'}</Link></div></div></main>;
}

