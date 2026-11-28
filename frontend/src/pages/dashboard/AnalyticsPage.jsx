import { useEffect, useState } from 'react'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'
import api from '../../lib/api'

export default function AnalyticsPage() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/api/analytics/summary')
      .then((res) => setSummary(res.data))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="text-sm text-brand-text-secondary">Loading analytics...</div>

  const statusData = Object.entries(summary?.orders_by_status || {}).map(([status, count]) => ({
    status,
    count,
  }))

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-brand-text-primary">Analytics</h1>
        <p className="text-sm text-brand-text-secondary mt-0.5">
          Revenue is calculated from Delivered orders; pending value is tracked separately.
        </p>
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-brand-border">
          <div className="text-xs text-brand-text-secondary">Delivered Revenue</div>
          <div className="text-2xl font-bold mt-1">₹{(summary?.total_revenue ?? 0).toLocaleString('en-IN')}</div>
        </div>
        <div className="bg-white p-5 rounded-xl border border-brand-border">
          <div className="text-xs text-brand-text-secondary">Pending Order Value</div>
          <div className="text-2xl font-bold mt-1">₹{(summary?.pending_revenue ?? 0).toLocaleString('en-IN')}</div>
        </div>
        <div className="bg-white p-5 rounded-xl border border-brand-border">
          <div className="text-xs text-brand-text-secondary">Total Orders</div>
          <div className="text-2xl font-bold mt-1">{summary?.total_orders ?? 0}</div>
        </div>
        <div className="bg-white p-5 rounded-xl border border-brand-border">
          <div className="text-xs text-brand-text-secondary">Low Stock Products</div>
          <div className="text-2xl font-bold mt-1">{summary?.low_stock_products ?? 0}</div>
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white p-5 rounded-xl border border-brand-border">
          <h2 className="text-base font-semibold mb-4">Daily Revenue</h2>
          {summary?.daily_sales?.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={summary.daily_sales}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E7E1" />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="revenue" stroke="#287D57" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-sm text-brand-text-secondary">
              No daily sales data yet.
            </div>
          )}
        </div>

        <div className="bg-white p-5 rounded-xl border border-brand-border">
          <h2 className="text-base font-semibold mb-4">Orders by Status</h2>
          {statusData.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={statusData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E7E1" />
                  <XAxis dataKey="status" tick={{ fontSize: 12 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#287D57" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-sm text-brand-text-secondary">
              No orders yet.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
