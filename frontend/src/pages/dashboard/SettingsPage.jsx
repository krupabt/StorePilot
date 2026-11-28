import { useAuth } from '../../hooks/useAuth'

export default function SettingsPage() {
  const { user } = useAuth()

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-semibold text-brand-text-primary">Settings</h1>
        <p className="text-sm text-brand-text-secondary mt-0.5">
          Your merchant profile and account information.
        </p>
      </div>

      <div className="bg-white p-6 rounded-xl border border-brand-border shadow-sm space-y-4">
        <div>
          <label className="block text-xs font-medium text-brand-text-secondary mb-1">Full Name</label>
          <input
            type="text"
            readOnly
            value={user?.name || ''}
            className="w-full px-3.5 py-2 rounded-lg border border-brand-border bg-brand-bg text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-brand-text-secondary mb-1">Email Address</label>
          <input
            type="email"
            readOnly
            value={user?.email || ''}
            className="w-full px-3.5 py-2 rounded-lg border border-brand-border bg-brand-bg text-sm"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-brand-text-secondary mb-1">Account ID</label>
          <input
            type="text"
            readOnly
            value={user?.id || ''}
            className="w-full px-3.5 py-2 rounded-lg border border-brand-border bg-brand-bg text-xs font-mono text-brand-text-secondary"
          />
        </div>
      </div>
    </div>
  )
}
