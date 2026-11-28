import { useEffect, useState } from 'react'
import { Search, Eye, X } from 'lucide-react'
import api from '../../lib/api'

const VALID_TRANSITIONS = {
  Pending: ['Confirmed', 'Cancelled'],
  Confirmed: ['Processing', 'Cancelled'],
  Processing: ['Shipped', 'Cancelled'],
  Shipped: ['Delivered'],
  Delivered: [],
  Cancelled: [],
}

export default function OrdersPage() {
  const [orders, setOrders] = useState([])
  const [statusFilter, setStatusFilter] = useState('')
  const [search, setSearch] = useState('')
  const [selectedOrder, setSelectedOrder] = useState(null)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const res = await api.get('/api/orders', {
        params: {
          status: statusFilter || undefined,
          search: search || undefined,
        },
      })
      setOrders(res.data)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [statusFilter, search])

  const openDetail = async (id) => {
    try {
      const res = await api.get(`/api/orders/${id}`)
      setSelectedOrder(res.data)
    } catch (err) {
      alert('Failed to load order details')
    }
  }

  const updateStatus = async (id, newStatus) => {
    try {
      await api.put(`/api/orders/${id}/status`, { status: newStatus })
      await load()
      if (selectedOrder?.id === id) {
        const res = await api.get(`/api/orders/${id}`)
        setSelectedOrder(res.data)
      }
    } catch (err) {
      alert(err.response?.data?.detail || 'Invalid status transition')
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-brand-text-primary">Orders</h1>
        <p className="text-sm text-brand-text-secondary mt-0.5">
          Track customer orders and manage fulfillment statuses.
        </p>
      </div>

      <div className="bg-white p-4 rounded-xl border border-brand-border flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-brand-text-secondary absolute left-3 top-2.5" />
          <input
            type="text"
            placeholder="Search by order number..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-2 rounded-lg border border-brand-border text-sm"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="px-3 py-2 rounded-lg border border-brand-border text-sm bg-white"
        >
          <option value="">All Statuses</option>
          {['Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled'].map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>

      <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
        {loading ? (
          <div className="p-6 text-sm text-brand-text-secondary">Loading orders...</div>
        ) : orders.length === 0 ? (
          <div className="p-8 text-center text-sm text-brand-text-secondary">No orders found.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-brand-bg text-xs text-brand-text-secondary uppercase">
                <tr>
                  <th className="px-5 py-3 font-medium">Order #</th>
                  <th className="px-5 py-3 font-medium">Customer</th>
                  <th className="px-5 py-3 font-medium">Total</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                  <th className="px-5 py-3 font-medium">Update Status</th>
                  <th className="px-5 py-3 font-medium text-right">Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-brand-border">
                {orders.map((o) => {
                  const nextOptions = VALID_TRANSITIONS[o.status] || []
                  return (
                    <tr key={o.id} className="hover:bg-brand-bg/40">
                      <td className="px-5 py-3 font-medium text-brand-text-primary">{o.order_number}</td>
                      <td className="px-5 py-3 text-brand-text-secondary">{o.customer_name}</td>
                      <td className="px-5 py-3 font-medium">₹{o.total_amount.toLocaleString('en-IN')}</td>
                      <td className="px-5 py-3">
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-brand-bg border border-brand-border">
                          {o.status}
                        </span>
                      </td>
                      <td className="px-5 py-3">
                        {nextOptions.length > 0 ? (
                          <select
                            defaultValue=""
                            onChange={(e) => {
                              if (e.target.value) updateStatus(o.id, e.target.value)
                            }}
                            className="px-2.5 py-1 rounded border border-brand-border text-xs bg-white"
                          >
                            <option value="" disabled>Transition to...</option>
                            {nextOptions.map((st) => (
                              <option key={st} value={st}>{st}</option>
                            ))}
                          </select>
                        ) : (
                          <span className="text-xs text-brand-text-secondary">Final</span>
                        )}
                      </td>
                      <td className="px-5 py-3 text-right">
                        <button
                          onClick={() => openDetail(o.id)}
                          className="inline-flex items-center gap-1 text-xs font-medium text-brand-primary hover:underline"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>View</span>
                        </button>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {selectedOrder && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl border border-brand-border max-w-lg w-full p-6 shadow-lg max-h-[90vh] overflow-y-auto space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-brand-text-primary">
                Order {selectedOrder.order_number}
              </h2>
              <button onClick={() => setSelectedOrder(null)}>
                <X className="w-5 h-5 text-brand-text-secondary" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 text-sm bg-brand-bg p-4 rounded-lg border border-brand-border">
              <div>
                <div className="text-xs text-brand-text-secondary">Customer</div>
                <div className="font-medium">{selectedOrder.customer_name}</div>
                <div className="text-xs text-brand-text-secondary">{selectedOrder.customer_email}</div>
                {selectedOrder.customer_phone && (
                  <div className="text-xs text-brand-text-secondary">{selectedOrder.customer_phone}</div>
                )}
              </div>
              <div>
                <div className="text-xs text-brand-text-secondary">Status & Payment</div>
                <div className="font-medium">{selectedOrder.status}</div>
                <div className="text-xs text-brand-text-secondary">{selectedOrder.payment_method}</div>
              </div>
              <div className="col-span-2">
                <div className="text-xs text-brand-text-secondary">Delivery Address</div>
                <div className="text-sm">{selectedOrder.delivery_address}</div>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold mb-2">Items</h3>
              <ul className="divide-y divide-brand-border border border-brand-border rounded-lg">
                {selectedOrder.items?.map((item) => (
                  <li key={item.id} className="px-4 py-2.5 flex justify-between text-sm">
                    <span>
                      {item.product_name} × {item.quantity}
                    </span>
                    <span className="font-medium">₹{item.total_price.toLocaleString('en-IN')}</span>
                  </li>
                ))}
              </ul>
              <div className="flex justify-between mt-3 text-base font-semibold">
                <span>Total</span>
                <span>₹{selectedOrder.total_amount.toLocaleString('en-IN')}</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
