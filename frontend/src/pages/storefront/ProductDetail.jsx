import { useEffect, useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { ArrowLeft, ShoppingCart, Package } from 'lucide-react'
import api from '../../lib/api'
import { useCart } from '../../hooks/useCart'

export default function ProductDetail() {
  const { slug, id } = useParams()
  const navigate = useNavigate()
  const { initCart, addItem, itemCount } = useCart()
  const [product, setProduct] = useState(null)
  const [qty, setQty] = useState(1)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    initCart(slug)
    api.get(`/api/storefront/${slug}/products/${id}`)
      .then((res) => setProduct(res.data))
      .finally(() => setLoading(false))
  }, [slug, id, initCart])

  if (loading) {
    return <div className="min-h-screen bg-brand-bg flex items-center justify-center text-sm">Loading...</div>
  }

  if (!product) {
    return (
      <div className="min-h-screen bg-brand-bg flex flex-col items-center justify-center p-6">
        <p className="text-sm text-brand-text-secondary">Product not found.</p>
        <Link to={`/store/${slug}`} className="mt-3 text-sm text-brand-primary hover:underline">
          Back to store
        </Link>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-brand-bg">
      <header className="bg-white border-b border-brand-border">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link
            to={`/store/${slug}`}
            className="inline-flex items-center gap-2 text-sm font-medium text-brand-text-primary hover:text-brand-primary"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Store</span>
          </Link>
          <Link
            to={`/store/${slug}/cart`}
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg border border-brand-border text-sm font-medium"
          >
            <ShoppingCart className="w-4 h-4 text-brand-primary" />
            <span>Cart ({itemCount})</span>
          </Link>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-4 sm:px-6 py-10">
        <div className="bg-white rounded-xl border border-brand-border overflow-hidden grid md:grid-cols-2">
          <div className="aspect-square bg-brand-bg flex items-center justify-center">
            {product.image_url ? (
              <img src={product.image_url} alt={product.name} className="w-full h-full object-cover" />
            ) : (
              <Package className="w-16 h-16 text-brand-text-secondary opacity-40" />
            )}
          </div>

          <div className="p-6 sm:p-8 flex flex-col justify-between space-y-6">
            <div>
              <div className="text-xs font-medium text-brand-primary uppercase tracking-wider">
                {product.category}
              </div>
              <h1 className="text-2xl font-bold text-brand-text-primary mt-1">{product.name}</h1>
              <div className="text-2xl font-bold text-brand-text-primary mt-3">
                ₹{product.price.toLocaleString('en-IN')}
              </div>
              <div className="text-xs text-brand-text-secondary mt-1">
                {product.stock_quantity > 0
                  ? `${product.stock_quantity} units in stock`
                  : 'Out of stock'}
              </div>
              {product.description && (
                <p className="mt-4 text-sm text-brand-text-secondary leading-relaxed">
                  {product.description}
                </p>
              )}
            </div>

            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <label className="text-sm font-medium">Quantity</label>
                <input
                  type="number"
                  min="1"
                  max={product.stock_quantity}
                  value={qty}
                  onChange={(e) => setQty(Math.max(1, parseInt(e.target.value, 10) || 1))}
                  className="w-20 px-3 py-2 rounded-lg border border-brand-border text-sm"
                />
              </div>

              <button
                disabled={product.stock_quantity <= 0}
                onClick={() => {
                  addItem(product, qty)
                  navigate(`/store/${slug}/cart`)
                }}
                className="w-full py-3 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90 disabled:opacity-50"
              >
                {product.stock_quantity > 0 ? 'Add to Cart' : 'Out of Stock'}
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
