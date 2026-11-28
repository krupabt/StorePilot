import { useEffect, useState } from 'react'
import api from '../../lib/api'

export default function InventoryPage() {
  const [products, setProducts] = useState([])
  const [stocks, setStocks] = useState({})
  const [savingId, setSavingId] = useState(null)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const res = await api.get('/api/products')
      setProducts(res.data)
      const map = {}
      res.data.forEach((p) => {
        map[p.id] = p.stock_quantity
      })
      setStocks(map)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const updateStock = async (id) => {
    const qty = parseInt(stocks[id], 10)
    if (isNaN(qty) || qty < 0) return
    setSavingId(id)
    try {
      await api.put(`/api/products/${id}/inventory`, { stock_quantity: qty })
      await load()
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update stock')
    } finally {
      setSavingId(null)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-brand-text-primary">Inventory</h1>
        <p className="text-sm text-brand-text-secondary mt-0.5">
          Monitor stock levels and update quantities in real time.
        </p>
      </div>

      <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-6 text-sm text-brand-text-secondary">Loading inventory...</div>
        ) : products.length === 0 ? (
          <div className="p-8 text-center text-sm text-brand-text-secondary">No products available.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-brand-bg text-xs text-brand-text-secondary uppercase">
                <tr>
                  <th className="px-5 py-3 font-medium">Product</th>
                  <th className="px-5 py-3 font-medium">SKU</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                  <th className="px-5 py-3 font-medium">Stock Quantity</th>
                  <th className="px-5 py-3 font-medium text-right">Update</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-brand-border">
                {products.map((p) => (
                  <tr key={p.id}>
                    <td className="px-5 py-3 font-medium text-brand-text-primary">{p.name}</td>
                    <td className="px-5 py-3 text-xs font-mono text-brand-text-secondary">{p.sku || '—'}</td>
                    <td className="px-5 py-3">
                      <span
                        className={`px-2 py-0.5 rounded text-xs font-medium ${
                          p.stock_quantity === 0
                            ? 'bg-red-50 text-brand-error'
                            : p.stock_quantity <= 5
                            ? 'bg-amber-50 text-brand-warning'
                            : 'bg-emerald-50 text-brand-primary'
                        }`}
                      >
                        {p.stock_quantity === 0
                          ? 'Out of Stock'
                          : p.stock_quantity <= 5
                          ? 'Low Stock'
                          : 'In Stock'}
                      </span>
                    </td>
                    <td className="px-5 py-3">
                      <input
                        type="number"
                        min="0"
                        value={stocks[p.id] ?? 0}
                        onChange={(e) => setStocks({ ...stocks, [p.id]: e.target.value })}
                        className="w-24 px-2.5 py-1.5 rounded-lg border border-brand-border text-sm"
                      />
                    </td>
                    <td className="px-5 py-3 text-right">
                      <button
                        onClick={() => updateStock(p.id)}
                        disabled={savingId === p.id}
                        className="px-3 py-1.5 rounded-lg bg-brand-primary text-white text-xs font-medium hover:bg-brand-primary/90 disabled:opacity-50"
                      >
                        {savingId === p.id ? 'Saving...' : 'Save'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
