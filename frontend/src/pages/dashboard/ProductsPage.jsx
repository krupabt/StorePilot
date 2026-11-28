import { useEffect, useState } from 'react'
import { Plus, Search, Pencil, Trash2, X } from 'lucide-react'
import api from '../../lib/api'

export default function ProductsPage() {
  const [products, setProducts] = useState([])
  const [stores, setStores] = useState([])
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [sortBy, setSortBy] = useState('created_at')
  const [loading, setLoading] = useState(true)
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    store_id: '',
    name: '',
    description: '',
    category: 'General',
    price: '',
    stock_quantity: '',
    image_url: '',
    sku: '',
  })

  const loadData = async () => {
    try {
      const [prodRes, storeRes] = await Promise.all([
        api.get('/api/products', {
          params: {
            search: search || undefined,
            category: category || undefined,
            sort_by: sortBy,
          },
        }),
        api.get('/api/stores'),
      ])
      setProducts(prodRes.data)
      setStores(storeRes.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [search, category, sortBy])

  const openAdd = () => {
    setEditing(null)
    setError('')
    setForm({
      store_id: stores[0]?.id || '',
      name: '',
      description: '',
      category: 'General',
      price: '',
      stock_quantity: '10',
      image_url: '',
      sku: '',
    })
    setModalOpen(true)
  }

  const openEdit = (p) => {
    setEditing(p)
    setError('')
    setForm({
      store_id: p.store_id,
      name: p.name,
      description: p.description || '',
      category: p.category || 'General',
      price: String(p.price),
      stock_quantity: String(p.stock_quantity),
      image_url: p.image_url || '',
      sku: p.sku || '',
    })
    setModalOpen(true)
  }

  const handleSave = async (e) => {
    e.preventDefault()
    setError('')
    const price = parseFloat(form.price)
    const stock = parseInt(form.stock_quantity, 10)
    if (isNaN(price) || price <= 0) {
      setError('Price must be greater than 0')
      return
    }
    if (isNaN(stock) || stock < 0) {
      setError('Stock cannot be negative')
      return
    }
    try {
      if (editing) {
        await api.put(`/api/products/${editing.id}`, {
          name: form.name,
          description: form.description,
          category: form.category,
          price,
          stock_quantity: stock,
          image_url: form.image_url,
          sku: form.sku,
        })
      } else {
        await api.post('/api/products', {
          ...form,
          price,
          stock_quantity: stock,
        })
      }
      setModalOpen(false)
      loadData()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save product')
    }
  }

  const handleDelete = async (p) => {
    if (!window.confirm(`Delete "${p.name}"?`)) return
    try {
      await api.delete(`/api/products/${p.id}`)
      loadData()
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to delete product')
    }
  }

  const categories = [...new Set(products.map((p) => p.category).filter(Boolean))]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-brand-text-primary">Products</h1>
          <p className="text-sm text-brand-text-secondary mt-0.5">
            Manage your catalog. Changes sync instantly with Claude MCP and your storefront.
          </p>
        </div>

        <button
          onClick={openAdd}
          disabled={stores.length === 0}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90 disabled:opacity-50"
        >
          <Plus className="w-4 h-4" />
          <span>Add Product</span>
        </button>
      </div>

      {stores.length === 0 && !loading && (
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-sm text-brand-warning">
          Create a store in <strong>My Store</strong> before adding products.
        </div>
      )}

      {/* Filters */}
      <div className="bg-white p-4 rounded-xl border border-brand-border flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-brand-text-secondary absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search products..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-2 rounded-lg border border-brand-border text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary/30"
          />
        </div>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="px-3 py-2 rounded-lg border border-brand-border text-sm bg-white"
        >
          <option value="">All Categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value)}
          className="px-3 py-2 rounded-lg border border-brand-border text-sm bg-white"
        >
          <option value="created_at">Newest</option>
          <option value="price">Price</option>
          <option value="stock_quantity">Stock</option>
          <option value="name">Name</option>
        </select>
      </div>

      {/* Product Table */}
      <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-6 text-sm text-brand-text-secondary">Loading products...</div>
        ) : products.length === 0 ? (
          <div className="p-8 text-center text-sm text-brand-text-secondary">
            No products found. Click <strong>Add Product</strong> or ask Claude to add one.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-brand-bg text-xs text-brand-text-secondary uppercase">
                <tr>
                  <th className="px-5 py-3 font-medium">Product</th>
                  <th className="px-5 py-3 font-medium">Category</th>
                  <th className="px-5 py-3 font-medium">Price</th>
                  <th className="px-5 py-3 font-medium">Stock</th>
                  <th className="px-5 py-3 font-medium">SKU</th>
                  <th className="px-5 py-3 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-brand-border">
                {products.map((p) => (
                  <tr key={p.id} className="hover:bg-brand-bg/40">
                    <td className="px-5 py-3">
                      <div className="font-medium text-brand-text-primary">{p.name}</div>
                      {p.description && (
                        <div className="text-xs text-brand-text-secondary truncate max-w-xs">{p.description}</div>
                      )}
                    </td>
                    <td className="px-5 py-3 text-brand-text-secondary">{p.category}</td>
                    <td className="px-5 py-3 font-medium">₹{p.price.toLocaleString('en-IN')}</td>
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
                        {p.stock_quantity}
                      </span>
                    </td>
                    <td className="px-5 py-3 text-xs text-brand-text-secondary font-mono">{p.sku || '—'}</td>
                    <td className="px-5 py-3 text-right space-x-2">
                      <button
                        onClick={() => openEdit(p)}
                        className="p-1.5 rounded hover:bg-brand-bg text-brand-text-secondary hover:text-brand-text-primary"
                        title="Edit"
                      >
                        <Pencil className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(p)}
                        className="p-1.5 rounded hover:bg-red-50 text-brand-text-secondary hover:text-brand-error"
                        title="Delete"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Modal */}
      {modalOpen && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl border border-brand-border max-w-lg w-full p-6 shadow-lg max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-brand-text-primary">
                {editing ? 'Edit Product' : 'Add Product'}
              </h2>
              <button onClick={() => setModalOpen(false)} className="text-brand-text-secondary hover:text-brand-text-primary">
                <X className="w-5 h-5" />
              </button>
            </div>

            {error && (
              <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-brand-error">
                {error}
              </div>
            )}

            <form onSubmit={handleSave} className="space-y-4">
              {!editing && stores.length > 0 && (
                <div>
                  <label className="block text-sm font-medium mb-1">Store</label>
                  <select
                    value={form.store_id}
                    onChange={(e) => setForm({ ...form, store_id: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm bg-white"
                  >
                    {stores.map((s) => (
                      <option key={s.id} value={s.id}>{s.name}</option>
                    ))}
                  </select>
                </div>
              )}

              <div>
                <label className="block text-sm font-medium mb-1">Product Name</label>
                <input
                  type="text"
                  required
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Description</label>
                <textarea
                  rows={2}
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                  className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium mb-1">Category</label>
                  <input
                    type="text"
                    value={form.category}
                    onChange={(e) => setForm({ ...form, category: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">SKU</label>
                  <input
                    type="text"
                    value={form.sku}
                    onChange={(e) => setForm({ ...form, sku: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium mb-1">Price (₹)</label>
                  <input
                    type="number"
                    step="0.01"
                    min="0.01"
                    required
                    value={form.price}
                    onChange={(e) => setForm({ ...form, price: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Stock Quantity</label>
                  <input
                    type="number"
                    min="0"
                    required
                    value={form.stock_quantity}
                    onChange={(e) => setForm({ ...form, stock_quantity: e.target.value })}
                    className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Image URL (optional)</label>
                <input
                  type="url"
                  value={form.image_url}
                  onChange={(e) => setForm({ ...form, image_url: e.target.value })}
                  placeholder="https://example.com/product.jpg"
                  className="w-full px-3 py-2 rounded-lg border border-brand-border text-sm"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="px-4 py-2 rounded-lg border border-brand-border text-sm font-medium"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90"
                >
                  {editing ? 'Update Product' : 'Add Product'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
