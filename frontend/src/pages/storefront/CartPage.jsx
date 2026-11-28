import { useEffect } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, Trash2, Minus, Plus } from 'lucide-react'
import { useCart } from '../../hooks/useCart'

export default function CartPage() {
  const { slug } = useParams()
  const navigate = useNavigate()
  const { initCart, items, updateQuantity, removeItem, total } = useCart()

  useEffect(() => {
    initCart(slug)
  }, [slug, initCart])

  return (
    <div className="min-h-screen bg-brand-bg">
      <header className="bg-white border-b border-brand-border">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link
            to={`/store/${slug}`}
            className="inline-flex items-center gap-2 text-sm font-medium text-brand-text-primary hover:text-brand-primary"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Continue Shopping</span>
          </Link>
          <span className="font-semibold text-sm">Your Cart</span>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
        {items.length === 0 ? (
          <div className="bg-white rounded-xl border border-brand-border p-10 text-center space-y-3">
            <p className="text-sm text-brand-text-secondary">Your cart is empty.</p>
            <Link
              to={`/store/${slug}`}
              className="inline-block px-4 py-2 rounded-lg bg-brand-primary text-white text-sm font-medium"
            >
              Browse Products
            </Link>
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
            <div className="divide-y divide-brand-border">
              {items.map((item) => (
                <div key={item.id} className="p-4 sm:p-5 flex items-center justify-between gap-4">
                  <div className="min-w-0 flex-1">
                    <div className="font-medium text-brand-text-primary truncate">{item.name}</div>
                    <div className="text-xs text-brand-text-secondary">
                      ₹{item.price.toLocaleString('en-IN')} each
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => updateQuantity(item.id, item.quantity - 1)}
                      className="p-1.5 rounded border border-brand-border hover:bg-brand-bg"
                    >
                      <Minus className="w-3.5 h-3.5" />
                    </button>
                    <span className="w-8 text-center text-sm font-medium">{item.quantity}</span>
                    <button
                      onClick={() => updateQuantity(item.id, item.quantity + 1)}
                      className="p-1.5 rounded border border-brand-border hover:bg-brand-bg"
                    >
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  <div className="w-24 text-right font-semibold text-sm">
                    ₹{(item.price * item.quantity).toLocaleString('en-IN')}
                  </div>

                  <button
                    onClick={() => removeItem(item.id)}
                    className="p-1.5 text-brand-text-secondary hover:text-brand-error"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>

            <div className="p-5 bg-brand-bg border-t border-brand-border flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <div className="text-xs text-brand-text-secondary">Total Amount</div>
                <div className="text-xl font-bold text-brand-text-primary">
                  ₹{total.toLocaleString('en-IN')}
                </div>
              </div>
              <button
                onClick={() => navigate(`/store/${slug}/checkout`)}
                className="px-6 py-3 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90"
              >
                Proceed to Checkout
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
