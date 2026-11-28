import { useEffect, useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, Truck } from 'lucide-react'
import api from '../../lib/api'
import { useCart } from '../../hooks/useCart'

export default function CheckoutPage() {
  const { slug } = useParams()
  const navigate = useNavigate()
  const { initCart, items, total, clearCart } = useCart()
  const [store, setStore] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [idempotencyKey] = useState(() => crypto.randomUUID())

  const [form, setForm] = useState({
    customer_name: '',
    customer_email: '',
    customer_phone: '',
    delivery_address: '',
  })

  useEffect(() => {
    initCart(slug)
    api.get(`/api/storefront/${slug}`).then((res) => setStore(res.data))
  }, [slug, initCart])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!store || items.length === 0) return
    setError('')
    setSubmitting(true)
    try {
      await api.post('/api/storefront/checkout', {
        store_id: store.id,
        ...form,
        items: items.map((i) => ({ product_id: i.id, quantity: i.quantity })),
        idempotency_key: idempotencyKey,
      })
      clearCart()
      navigate(`/store/${slug}/order/${idempotencyKey}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Checkout failed. Please check stock and try again.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-brand-bg">
      <header className="bg-white border-b border-brand-border">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link
            to={`/store/${slug}/cart`}
            className="inline-flex items-center gap-2 text-sm font-medium text-brand-text-primary hover:text-brand-primary"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Cart</span>
          </Link>
          <span className="font-semibold text-sm">Cash on Delivery Checkout</span>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-8 grid md:grid-cols-3 gap-6">
        <div className="md:col-span-2 bg-white p-6 rounded-xl border border-brand-border shadow-sm">
          <h1 className="text-lg font-semibold text-brand-text-primary mb-4">Delivery Details</h1>

          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-brand-error">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">Full Name</label>
              <input
                type="text"
                required
                value={form.customer_name}
                onChange={(e) => setForm({ ...form, customer_name: e.target.value })}
                className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm"
              />
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium mb-1">Email</label>
                <input
                  type="email"
                  required
                  value={form.customer_email}
                  onChange={(e) => setForm({ ...form, customer_email: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm"
                />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Phone</label>
                <input
                  type="tel"
                  required
                  value={form.customer_phone}
                  onChange={(e) => setForm({ ...form, customer_phone: e.target.value })}
                  className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Delivery Address</label>
              <textarea
                rows={3}
                required
                minLength={5}
                value={form.delivery_address}
                onChange={(e) => setForm({ ...form, delivery_address: e.target.value })}
                className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm"
              />
            </div>

            <div className="p-3.5 rounded-lg bg-brand-bg border border-brand-border flex items-center gap-3 text-sm">
              <Truck className="w-5 h-5 text-brand-primary shrink-0" />
              <div>
                <div className="font-medium text-brand-text-primary">Payment Method: Cash on Delivery</div>
                <div className="text-xs text-brand-text-secondary">Pay when your order arrives.</div>
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting || items.length === 0}
              className="w-full py-3 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90 disabled:opacity-50"
            >
              {submitting ? 'Placing Order...' : `Place Order (₹${total.toLocaleString('en-IN')})`}
            </button>
          </form>
        </div>

        <div className="bg-white p-5 rounded-xl border border-brand-border shadow-sm h-fit space-y-4">
          <h2 className="text-base font-semibold">Order Summary</h2>
          <ul className="divide-y divide-brand-border text-sm">
            {items.map((i) => (
              <li key={i.id} className="py-2 flex justify-between">
                <span className="text-brand-text-secondary">
                  {i.name} × {i.quantity}
                </span>
                <span className="font-medium">₹{(i.price * i.quantity).toLocaleString('en-IN')}</span>
              </li>
            ))}
          </ul>
          <div className="pt-3 border-t border-brand-border flex justify-between font-bold text-base">
            <span>Total</span>
            <span>₹{total.toLocaleString('en-IN')}</span>
          </div>
        </div>
      </main>
    </div>
  )
}
