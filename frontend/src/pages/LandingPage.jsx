import { Link } from 'react-router-dom'
import {
  Store,
  Plug,
  Package,
  ShoppingBag,
  BarChart3,
  ShieldCheck,
  ArrowRight,
  Check,
  Terminal,
  Globe,
} from 'lucide-react'

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-brand-bg text-brand-text-primary">
      {/* Navigation */}
      <header className="bg-white/90 backdrop-blur border-b border-brand-border sticky top-0 z-30">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-brand-primary flex items-center justify-center text-white">
              <Store className="w-4 h-4" />
            </div>
            <span className="font-bold text-lg tracking-tight text-brand-text-primary">StorePilot</span>
          </Link>

          <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-brand-text-secondary">
            <a href="#home" className="hover:text-brand-text-primary transition-colors">Home</a>
            <a href="#features" className="hover:text-brand-text-primary transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-brand-text-primary transition-colors">How It Works</a>
            <a href="#pricing" className="hover:text-brand-text-primary transition-colors">Pricing</a>
          </nav>

          <div className="flex items-center gap-3">
            <Link
              to="/login"
              className="text-sm font-medium text-brand-text-primary hover:text-brand-primary px-3 py-2"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="text-sm font-medium bg-brand-primary text-white px-4 py-2 rounded-lg hover:bg-brand-primary/90 transition-colors"
            >
              Create Your Store
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section id="home" className="pt-16 pb-20 px-4 sm:px-6">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white border border-brand-border text-xs font-medium text-brand-text-secondary mb-6">
            <Plug className="w-3.5 h-3.5 text-brand-primary" />
            <span>Your store. Your business. Managed with Claude.</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-bold text-brand-text-primary tracking-tight leading-tight">
            Build your store. Manage it with Claude.
          </h1>
          <p className="mt-5 text-base sm:text-lg text-brand-text-secondary max-w-2xl mx-auto leading-relaxed">
            Create a storefront, manage inventory and track orders from a single conversation.
          </p>

          <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-3.5">
            <Link
              to="/register"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-lg bg-brand-primary text-white text-sm font-medium hover:bg-brand-primary/90 transition-colors"
            >
              <span>Create Your Store</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/store/urban-essentials"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-lg bg-white border border-brand-border text-brand-text-primary text-sm font-medium hover:bg-brand-bg transition-colors"
            >
              <Globe className="w-4 h-4 text-brand-primary" />
              <span>Explore Demo Store</span>
            </Link>
          </div>
        </div>

        {/* Realistic Dashboard Preview */}
        <div className="max-w-5xl mx-auto mt-14">
          <div className="bg-white rounded-xl border border-brand-border shadow-sm overflow-hidden">
            <div className="bg-brand-sidebar text-white px-5 py-3 flex items-center justify-between text-xs">
              <div className="flex items-center gap-2">
                <span className="font-semibold">StorePilot Console</span>
                <span className="text-white/50">|</span>
                <span className="text-white/75">Urban Essentials</span>
              </div>
              <span className="px-2 py-0.5 rounded bg-brand-primary/30 text-emerald-200 font-medium">
                MCP Connected
              </span>
            </div>
            <div className="p-6 grid grid-cols-2 lg:grid-cols-4 gap-4 bg-brand-bg/50">
              {[
                { label: 'Total Revenue', value: '₹42,850' },
                { label: 'Total Orders', value: '38' },
                { label: 'Active Products', value: '24' },
                { label: 'Low Stock Alerts', value: '2' },
              ].map((stat) => (
                <div key={stat.label} className="bg-white p-4 rounded-lg border border-brand-border">
                  <div className="text-xs text-brand-text-secondary">{stat.label}</div>
                  <div className="text-xl font-semibold text-brand-text-primary mt-1">{stat.value}</div>
                </div>
              ))}
            </div>
            <div className="px-6 py-4 bg-white border-t border-brand-border flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs text-brand-text-secondary">
              <div className="flex items-center gap-2">
                <Terminal className="w-4 h-4 text-brand-primary" />
                <span>Latest MCP Tool Call: <code className="text-brand-text-primary font-mono">add_product("Black Cotton T-Shirt", price=499, stock=50)</code></span>
              </div>
              <span className="text-brand-primary font-medium">Synced to /store/urban-essentials</span>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-16 px-4 sm:px-6 bg-white border-y border-brand-border">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl sm:text-3xl font-semibold text-brand-text-primary">How it works</h2>
            <p className="mt-2 text-sm text-brand-text-secondary">
              Launch an independent online store in minutes and operate it via Claude MCP.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                step: '01',
                title: 'Create your account.',
                desc: 'Register as a merchant and set up your store profile, branding, and public storefront slug.',
              },
              {
                step: '02',
                title: 'Connect Claude.',
                desc: 'Copy your StorePilot MCP server URL and Bearer token from Connect Claude into your Claude client.',
              },
              {
                step: '03',
                title: 'Launch and manage your store.',
                desc: 'Add products, publish your storefront, accept cash-on-delivery orders, and track sales from Claude or the dashboard.',
              },
            ].map((item) => (
              <div key={item.step} className="p-6 rounded-xl bg-brand-bg border border-brand-border">
                <div className="text-xs font-semibold text-brand-primary tracking-wider mb-2">
                  STEP {item.step}
                </div>
                <h3 className="text-lg font-semibold text-brand-text-primary mb-2">{item.title}</h3>
                <p className="text-sm text-brand-text-secondary leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-16 px-4 sm:px-6">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl sm:text-3xl font-semibold text-brand-text-primary">
              Built for real commerce operations
            </h2>
            <p className="mt-2 text-sm text-brand-text-secondary">
              Zero embedded AI costs. Your storefront stays live 24/7 even when Claude is disconnected.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              {
                icon: Plug,
                title: 'Remote MCP Server',
                desc: 'Official Streamable HTTP MCP endpoint with 10 authenticated tools for stores, products, inventory, and orders.',
              },
              {
                icon: Globe,
                title: 'Independent Storefront',
                desc: 'Customers browse, search, add to cart, and place cash-on-delivery orders without needing AI.',
              },
              {
                icon: Package,
                title: 'Inventory & SKU Control',
                desc: 'Atomic stock deduction at checkout prevents overselling and keeps dashboard and MCP in sync.',
              },
              {
                icon: ShoppingBag,
                title: 'Order Lifecycle & Tracking',
                desc: 'Validated status transitions from Pending to Delivered plus customer order tracking tokens.',
              },
              {
                icon: BarChart3,
                title: 'Real-Time Analytics',
                desc: 'Revenue, pending order value, low-stock alerts, and daily sales trends computed from your database.',
              },
              {
                icon: ShieldCheck,
                title: 'Tenant Isolation & Audit Log',
                desc: 'Strict merchant-level authorization and full audit logging across Dashboard and MCP actions.',
              },
            ].map((feat) => {
              const Icon = feat.icon
              return (
                <div key={feat.title} className="p-6 rounded-xl bg-white border border-brand-border">
                  <div className="w-10 h-10 rounded-lg bg-brand-bg flex items-center justify-center text-brand-primary mb-4">
                    <Icon className="w-5 h-5" />
                  </div>
                  <h3 className="text-base font-semibold text-brand-text-primary mb-1.5">{feat.title}</h3>
                  <p className="text-sm text-brand-text-secondary leading-relaxed">{feat.desc}</p>
                </div>
              )
            })}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-16 px-4 sm:px-6 bg-white border-t border-brand-border">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-2xl sm:text-3xl font-semibold text-brand-text-primary">Simple pricing</h2>
            <p className="mt-2 text-sm text-brand-text-secondary">
              Proposed plans for growing merchants. Start free with full MCP access.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                name: 'Free',
                price: '₹0',
                period: '/month',
                desc: 'Up to 10 products',
                features: ['1 online storefront', 'Up to 10 active products', 'Claude MCP integration', 'Cash on delivery checkout'],
                highlighted: false,
              },
              {
                name: 'Starter',
                price: '₹299',
                period: '/month',
                desc: 'For growing small businesses',
                features: ['Up to 100 products', 'Custom store branding', 'Order tracking & analytics', 'Priority MCP audit logs'],
                highlighted: true,
              },
              {
                name: 'Growth',
                price: '₹799',
                period: '/month',
                desc: 'For high-volume merchants',
                features: ['Unlimited products', 'Multiple storefronts', 'Advanced sales reporting', 'Dedicated support'],
                highlighted: false,
              },
            ].map((plan) => (
              <div
                key={plan.name}
                className={`p-6 rounded-xl border flex flex-col ${
                  plan.highlighted
                    ? 'border-brand-primary bg-brand-bg/40 shadow-sm'
                    : 'border-brand-border bg-white'
                }`}
              >
                <div className="text-sm font-semibold text-brand-text-primary">{plan.name}</div>
                <div className="mt-3 flex items-baseline gap-1">
                  <span className="text-3xl font-bold text-brand-text-primary">{plan.price}</span>
                  <span className="text-sm text-brand-text-secondary">{plan.period}</span>
                </div>
                <div className="mt-1 text-xs text-brand-text-secondary">{plan.desc}</div>

                <ul className="mt-6 space-y-2.5 flex-1">
                  {plan.features.map((f) => (
                    <li key={f} className="flex items-center gap-2 text-sm text-brand-text-secondary">
                      <Check className="w-4 h-4 text-brand-primary shrink-0" />
                      <span>{f}</span>
                    </li>
                  ))}
                </ul>

                <Link
                  to="/register"
                  className={`mt-6 block text-center py-2.5 px-4 rounded-lg text-sm font-medium transition-colors ${
                    plan.highlighted
                      ? 'bg-brand-primary text-white hover:bg-brand-primary/90'
                      : 'bg-brand-bg text-brand-text-primary border border-brand-border hover:bg-white'
                  }`}
                >
                  Get Started
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 sm:px-6 border-t border-brand-border bg-brand-bg">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-brand-text-secondary">
          <div className="flex items-center gap-2">
            <Store className="w-4 h-4 text-brand-primary" />
            <span className="font-semibold text-brand-text-primary">StorePilot</span>
            <span>— Your store. Your business. Managed with Claude.</span>
          </div>
          <div>MCP-Native Commerce Platform</div>
        </div>
      </footer>
    </div>
  )
}
