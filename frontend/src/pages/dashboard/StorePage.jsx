import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Copy, Check, ExternalLink, Globe, Plus } from 'lucide-react'
import api from '../../lib/api'

export default function StorePage() {
  const [stores, setStores] = useState([])
  const [selected, setSelected] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [copied, setCopied] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    name: '',
    description: '',
    logo_url: '',
    primary_color: '#287D57',
  })
  const [creatingNew, setCreatingNew] = useState(false)

  const fetchStores = async () => {
    try {
      const res = await api.get('/api/stores')
      setStores(res.data)
      if (res.data.length > 0 && !creatingNew) {
        const s = selected ? res.data.find((x) => x.id === selected.id) || res.data[0] : res.data[0]
        setSelected(s)
        setForm({
          name: s.name,
          description: s.description || '',
          logo_url: s.logo_url || '',
          primary_color: s.primary_color || '#287D57',
        })
      }
    } catch (err) {
      setError('Failed to load stores')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchStores()
  }, [])

  const handleCreateOrUpdate = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')
    setSaving(true)
    try {
      if (creatingNew || !selected) {
        const res = await api.post('/api/stores', form)
        setCreatingNew(false)
        setSelected(res.data)
        setMessage('Store created successfully!')
      } else {
        const res = await api.put(`/api/stores/${selected.id}`, form)
        setSelected(res.data)
        setMessage('Store updated successfully!')
      }
      await fetchStores()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save store')
    } finally {
      setSaving(false)
    }
  }

  const handleTogglePublish = async () => {
    if (!selected) return
    setError('')
    setMessage('')
    try {
      const endpoint = selected.is_published
        ? `/api/stores/${selected.id}/unpublish`
        : `/api/stores/${selected.id}/publish`
      const res = await api.post(endpoint)
      setSelected(res.data)
      setMessage(res.data.is_published ? 'Store is now published!' : 'Store unpublished.')
      await fetchStores()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update publishing status')
    }
  }

  const publicUrl = selected ? `${window.location.origin}/store/${selected.slug}` : ''

  const copyUrl = () => {
    if (!publicUrl) return
    navigator.clipboard.writeText(publicUrl)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (loading) return <div className="text-sm text-brand-text-secondary">Loading store...</div>

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-brand-text-primary">My Store</h1>
          <p className="text-sm text-brand-text-secondary mt-0.5">
            Configure your storefront branding, public slug, and publishing status.
          </p>
        </div>

        <button
          onClick={() => {
            setCreatingNew(true)
            setSelected(null)
            setForm({ name: '', description: '', logo_url: '', primary_color: '#287D57' })
          }}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg border border-brand-border bg-white text-sm font-medium text-brand-text-primary hover:bg-brand-bg"
        >
          <Plus className="w-4 h-4" />
          <span>New Store</span>
        </button>
      </div>

      {stores.length > 1 && (
        <div className="flex flex-wrap gap-2">
          {stores.map((s) => (
            <button
              key={s.id}
              onClick={() => {
                setCreatingNew(false)
                setSelected(s)
                setForm({
                  name: s.name,
                  description: s.description || '',
                  logo_url: s.logo_url || '',
                  primary_color: s.primary_color || '#287D57',
                })
              }}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium border ${
                selected?.id === s.id && !creatingNew
                  ? 'bg-brand-primary text-white border-brand-primary'
                  : 'bg-white text-brand-text-primary border-brand-border'
              }`}
            >
              {s.name}
            </button>
          ))}
        </div>
      )}

      {selected && !creatingNew && (
        <div className="bg-white p-5 rounded-xl border border-brand-border shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1 min-w-0">
            <div className="flex items-center gap-2">
              <Globe className="w-4 h-4 text-brand-primary shrink-0" />
              <span className="text-sm font-semibold text-brand-text-primary">Public Storefront</span>
              <span
                className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                  selected.is_published
                    ? 'bg-emerald-50 text-brand-primary'
                    : 'bg-amber-50 text-brand-warning'
                }`}
              >
                {selected.is_published ? 'Published' : 'Draft'}
              </span>
            </div>
            <div className="text-xs text-brand-text-secondary truncate">{publicUrl}</div>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <button
              onClick={copyUrl}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-brand-border text-xs font-medium text-brand-text-primary hover:bg-brand-bg"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-brand-primary" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? 'Copied' : 'Copy URL'}</span>
            </button>

            {selected.is_published && (
              <Link
                to={`/store/${selected.slug}`}
                target="_blank"
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-brand-border text-xs font-medium text-brand-text-primary hover:bg-brand-bg"
              >
                <ExternalLink className="w-3.5 h-3.5" />
                <span>Preview</span>
              </Link>
            )}

            <button
              onClick={handleTogglePublish}
              className={`px-3.5 py-2 rounded-lg text-xs font-medium text-white transition-colors ${
                selected.is_published
                  ? 'bg-brand-text-secondary hover:bg-brand-text-primary'
                  : 'bg-brand-primary hover:bg-brand-primary/90'
              }`}
            >
              {selected.is_published ? 'Unpublish' : 'Publish Store'}
            </button>
          </div>
        </div>
      )}

      <div className="bg-white p-6 rounded-xl border border-brand-border shadow-sm">
        <h2 className="text-base font-semibold text-brand-text-primary mb-4">
          {creatingNew || !selected ? 'Create a New Store' : 'Store Settings'}
        </h2>

        {message && (
          <div className="mb-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-brand-primary">
            {message}
          </div>
        )}
        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-brand-error">
            {error}
          </div>
        )}

        <form onSubmit={handleCreateOrUpdate} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-brand-text-primary mb-1">Store Name</label>
            <input
              type="text"
              required
              value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })}
              placeholder="Urban Essentials"
              className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary/30"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-brand-text-primary mb-1">Description</label>
            <textarea
              rows={3}
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              placeholder="Minimal clothing and everyday essentials."
              className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary/30"
            />
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-brand-text-primary mb-1">Logo URL (optional)</label>
              <input
                type="url"
                value={form.logo_url}
                onChange={(e) => setForm({ ...form, logo_url: e.target.value })}
                placeholder="https://example.com/logo.png"
                className="w-full px-3.5 py-2 rounded-lg border border-brand-border text-sm focus:outline-none focus:ring-2 focus:ring-brand-primary/30"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-brand-text-primary mb-1">Accent Color</label>
              <div className="flex items-center gap-2">
                <input
                  type="color"
                  value={form.primary_color}
                  onChange={(e) => setForm({ ...form, primary_color: e.target.value })}
                  className="h-9 w-12 rounded border border-brand-border cursor-pointer"
                />
                <input
                  type="text"
                  value={form.primary_color}
                  onChange={(e) => setForm({ ...form, primary_color: e.target.value })}
                  className="flex-1 px-3 py-2 rounded-lg border border-brand-border text-sm font-mono"
                />
              </div>
            </div>
          </div>

          <div className="pt-2">
            <button
              type="submit"
              disabled={saving}
              className="px-5 py-2.5 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90 disabled:opacity-60"
            >
              {saving ? 'Saving...' : creatingNew || !selected ? 'Create Store' : 'Save Changes'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
