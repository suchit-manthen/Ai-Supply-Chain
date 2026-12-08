import { useEffect, useMemo, useRef, useState } from 'react'
import {
  Area, Bar, BarChart, CartesianGrid, ComposedChart, Line,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { fmt, short, usd, Icon } from './ui.jsx'

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const STATUS_ORDER = { Critical: 0, Reorder: 1, Overstock: 2, Healthy: 3 }

const statusLabel = item => item.status === 'Critical' ? 'Running low'
  : item.status === 'Reorder' ? 'Reorder now'
    : item.status === 'Overstock' ? 'Overstocked' : 'Healthy'

const statusKey = item => (item.status || 'Healthy').toLowerCase()
const daysText = value => value == null || !Number.isFinite(Number(value)) ? '—' : `${fmt(value)} days`
const signed = value => `${value > 0 ? '+' : ''}${Number(value || 0).toFixed(1)}%`

function StatusBadge({ item }) {
  return <span className={`ow-badge ow-badge-${statusKey(item)}`}>{statusLabel(item)}</span>
}

function ChartTip({ active, payload, label }) {
  if (!active || !payload || !payload.length) return null
  const get = key => payload.find(row => row.dataKey === key)
  const actual = get('actual')
  const pred = get('pred')
  const band = get('band')
  return <div className="ow-tip">
    <b>{short(label)}</b>
    {actual && <span>Actual <em>{fmt(actual.value)} units</em></span>}
    {pred && <span>Forecast <em>{fmt(pred.value)} units</em></span>}
    {Array.isArray(band?.value) && <span>Range <em>{fmt(band.value[0])}–{fmt(band.value[1])}</em></span>}
  </div>
}

function demandRows(item) {
  const rows = []
  for (const point of item.series || []) {
    if (point.actual != null) rows.push({ date: point.date, actual: point.actual })
    else if (point.pred != null) rows.push({ date: point.date, pred: point.pred, band: [point.lo ?? point.pred, point.hi ?? point.pred] })
  }
  const lastActual = [...rows].reverse().find(row => row.actual != null)
  if (lastActual) lastActual.pred = lastActual.actual
  return rows
}

function DemandChart({ item, height = 290 }) {
  const rows = demandRows(item)
  if (!rows.length) return <div className="ow-empty">No sales history is available for this product yet.</div>
  return <ResponsiveContainer width="100%" height={height}>
    <ComposedChart data={rows} margin={{ top: 10, right: 14, left: -10, bottom: 0 }}>
      <CartesianGrid stroke="#e5e7eb" vertical={false} />
      <XAxis dataKey="date" tickFormatter={short} tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} minTickGap={28} />
      <YAxis tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} width={40} />
      <Tooltip content={<ChartTip />} />
      <Area dataKey="band" stroke="none" fill="#175cd3" fillOpacity={0.12} isAnimationActive={false} />
      <Line type="monotone" dataKey="actual" name="Actual sales" stroke="#101828" strokeWidth={2} dot={false} connectNulls />
      <Line type="monotone" dataKey="pred" name="Forecast" stroke="#175cd3" strokeWidth={2.4} strokeDasharray="5 4" dot={false} connectNulls />
    </ComposedChart>
  </ResponsiveContainer>
}

function WeekdayChart({ item }) {
  const data = DAYS.map((day, index) => ({
    day,
    history: item.weekday_history?.[index] ?? 0,
    forecast: item.weekday_forecast?.[index] ?? 0,
  }))
  return <ResponsiveContainer width="100%" height={160}>
    <BarChart data={data} margin={{ top: 6, right: 6, left: -20, bottom: 0 }}>
      <CartesianGrid stroke="#e5e7eb" vertical={false} />
      <XAxis dataKey="day" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} />
      <YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} width={34} />
      <Tooltip formatter={(value, name) => [`${fmt(value)} units`, name]} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} />
      <Bar dataKey="history" name="Last 4 weeks" fill="#dbe7ff" radius={[3, 3, 0, 0]} />
      <Bar dataKey="forecast" name="Next 4 weeks" fill="#175cd3" radius={[3, 3, 0, 0]} />
    </BarChart>
  </ResponsiveContainer>
}

function AddProductModal({ onClose, onSubmit, busy, error }) {
  const dialogRef = useRef(null)
  const pressedOutsideRef = useRef(false)
  const [form, setForm] = useState({
    name: '', category: 'General', price: '', cost: '', lead: 3,
    stock: '', on_order: 0, daily_demand: '', shelf: 30,
  })
  const set = (key, value) => setForm(current => ({ ...current, [key]: value }))

  useEffect(() => {
    const dialog = dialogRef.current
    if (dialog && !dialog.open) dialog.showModal()
  }, [])

  const isOutside = (event, dialog) => {
    const rect = dialog.getBoundingClientRect()
    return event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom
  }

  return <dialog
    ref={dialogRef}
    className="ow-modal"
    aria-labelledby="ow-add-title"
    closedby="any"
    onClose={onClose}
    onPointerDown={event => {
      if (dialogRef.current) pressedOutsideRef.current = isOutside(event, dialogRef.current)
    }}
    onPointerUp={event => {
      if (dialogRef.current && pressedOutsideRef.current && isOutside(event, dialogRef.current)) onClose()
      pressedOutsideRef.current = false
    }}
  >
    <div className="ow-modal-head">
      <div><h1 id="ow-add-title">Add product</h1>
        <p>Add a product to the catalog. The models will retrain to include it.</p></div>
      <button type="button" className="ow-icon-btn" onClick={onClose} aria-label="Close"><Icon name="close" size={18} /></button>
    </div>
    <form className="ow-form" onSubmit={event => { event.preventDefault(); onSubmit(form) }}>
      <label className="ow-span2">Product name<input autoFocus value={form.name} onChange={e => set('name', e.target.value)} placeholder="e.g. Organic Orange Juice 1L" required /></label>
      <label>Category<input value={form.category} onChange={e => set('category', e.target.value)} placeholder="Beverages" /></label>
      <label>Average daily demand (units)<input type="number" min="1" step="1" value={form.daily_demand} onChange={e => set('daily_demand', e.target.value)} placeholder="80" required /></label>
      <label>Unit selling price ($)<input type="number" min="0.01" step="0.01" value={form.price} onChange={e => set('price', e.target.value)} placeholder="3.50" required /></label>
      <label>Unit cost ($)<input type="number" min="0" step="0.01" value={form.cost} onChange={e => set('cost', e.target.value)} placeholder="2.20" required /></label>
      <label>Supplier lead time (days)<input type="number" min="1" max="60" step="1" value={form.lead} onChange={e => set('lead', e.target.value)} required /></label>
      <label>Current stock (units)<input type="number" min="0" step="1" value={form.stock} onChange={e => set('stock', e.target.value)} placeholder="150" required /></label>
      <label>Stock on order (units)<input type="number" min="0" step="1" value={form.on_order} onChange={e => set('on_order', e.target.value)} /></label>
      <label>Shelf life (days)<input type="number" min="1" step="1" value={form.shelf} onChange={e => set('shelf', e.target.value)} /></label>
      {error && <div className="ow-form-error ow-span2" role="alert">{error}</div>}
      <div className="ow-modal-actions ow-span2">
        <span className="ow-form-note"><Icon name="info" size={14} /> Adding a product retrains the full catalog. This takes a few minutes.</span>
        <button type="button" className="ow-btn ow-btn-ghost" onClick={onClose} disabled={busy}>Cancel</button>
        <button type="submit" className="ow-btn ow-btn-primary" disabled={busy}>{busy ? 'Adding product…' : 'Add product'}</button>
      </div>
    </form>
  </dialog>
}

export default function Owner({ d, onRetrain }) {
  const items = useMemo(() => d?.items || [], [d])
  const k = d?.kpis || {}
  const [sel, setSel] = useState(items[0]?.id ?? null)
  const [overrides, setOverrides] = useState({})
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('All')
  const [status, setStatus] = useState('All')
  const [showAdd, setShowAdd] = useState(false)
  const [busy, setBusy] = useState(false)
  const [addError, setAddError] = useState('')
  const [catalog, setCatalog] = useState([])

  useEffect(() => {
    let alive = true
    fetch('/api/products').then(r => r.json()).then(payload => { if (alive) setCatalog(payload.products || []) }).catch(() => {})
    return () => { alive = false }
  }, [])

  const selected = items.find(item => item.id === sel) || items[0]
  const categories = useMemo(() => [...new Set(items.map(item => item.category))].sort(), [items])

  const filtered = useMemo(() => {
    const term = query.trim().toLowerCase()
    return items.filter(item => {
      const matchesTerm = !term || `${item.name} ${item.id} ${item.category}`.toLowerCase().includes(term)
      const matchesCategory = category === 'All' || item.category === category
      const matchesStatus = status === 'All' || statusLabel(item) === status
      return matchesTerm && matchesCategory && matchesStatus
    }).sort((a, b) => (STATUS_ORDER[a.status] ?? 9) - (STATUS_ORDER[b.status] ?? 9) || String(a.name).localeCompare(String(b.name)))
  }, [items, query, category, status])

  const attention = useMemo(() => [...items]
    .filter(item => (STATUS_ORDER[item.status] ?? 9) < 3 || item.stockout_risk === 'High' || item.stockout_risk === 'Elevated')
    .sort((a, b) => (STATUS_ORDER[a.status] ?? 9) - (STATUS_ORDER[b.status] ?? 9) || (Number(a.cover_days) || 0) - (Number(b.cover_days) || 0))
    .slice(0, 5), [items])

  const detail = useMemo(() => {
    if (!selected) return null
    const override = overrides[selected.id] || {}
    const stock = Math.max(0, Number(override.stock ?? selected.stock) || 0)
    const onOrder = Math.max(0, Number(override.on_order ?? selected.on_order) || 0)
    const lead = Math.max(1, Number(override.lead ?? selected.lead) || 1)
    const service = Number(override.service_level ?? selected.service_level ?? d.service_level) || d.service_level || 0.95
    const unitCost = Math.max(0, Number(override.cost ?? selected.cost) || 0)
    const forecast = (selected.series || []).filter(row => row.pred !== undefined)
    const z = service >= 0.99 ? 2.326 : service >= 0.95 ? 1.645 : 1.282
    const safety = Math.ceil(z * Math.sqrt(((selected.safety ** 2) / (1.645 ** 2)) * (lead / Math.max(1, selected.lead))))
    const leadDemand = forecast.slice(0, lead).reduce((sum, row) => sum + row.pred, 0)
    const upperDemand = forecast.slice(0, lead).reduce((sum, row) => sum + (row.hi ?? row.pred), 0)
    const orderQty = Math.max(0, Math.ceil((forecast.slice(0, lead + 7).reduce((sum, row) => sum + row.pred, 0) + safety - stock - onOrder) / 10) * 10)
    let cover = selected.cover_days
    let remaining = stock
    for (let index = 0; index < forecast.length; index += 1) {
      if (remaining < forecast[index].pred) { cover = index; break }
      remaining -= forecast[index].pred
    }
    const nextStatus = stock < leadDemand ? 'Critical' : stock + onOrder < leadDemand + safety ? 'Reorder' : cover > 14 ? 'Overstock' : 'Healthy'
    const risk = stock < leadDemand ? 'High' : stock < upperDemand ? 'Elevated' : 'Low'
    return { stock, onOrder, lead, service, unitCost, safety, leadDemand, orderQty, cover, status: nextStatus, risk, daily: forecast[0]?.pred || 0 }
  }, [selected, overrides, d])

  const updateOverride = (key, value) => {
    if (!selected) return
    setOverrides(prev => ({ ...prev, [selected.id]: { ...prev[selected.id], [key]: value } }))
  }

  const inspect = item => {
    setSel(item.id)
    window.setTimeout(() => document.getElementById('ow-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0)
  }

  const submitProduct = async form => {
    setBusy(true); setAddError('')
    try {
      const response = await fetch('/api/products', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form),
      })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok || !payload.ok) throw new Error(payload.error || 'Could not add the product.')
      setShowAdd(false)
      onRetrain?.()
    } catch (error) {
      setAddError(error.message)
    } finally {
      setBusy(false)
    }
  }

  const removeProduct = async () => {
    if (!selected || !window.confirm(`Remove ${selected.name} from the catalog? The dashboard will retrain without it.`)) return
    try {
      const response = await fetch(`/api/products/${encodeURIComponent(selected.id)}`, { method: 'DELETE' })
      const payload = await response.json().catch(() => ({}))
      if (!response.ok || !payload.ok) throw new Error(payload.error || 'Could not remove the product.')
      onRetrain?.()
    } catch (error) {
      window.alert(error.message)
    }
  }

  if (!d || !Array.isArray(d.items)) return <div className="ow-empty">Store data could not be loaded. Please refresh and try again.</div>
  if (!items.length) return <div className="ow-empty">No products are available yet.</div>

  const isCustom = catalog.find(product => product.id === selected?.id)?.custom
  const detailItem = detail ? { ...selected, status: detail.status, stockout_risk: detail.risk } : selected
  const summaryCards = [
    { label: 'Products', value: fmt(items.length), note: `${categories.length} categories`, icon: 'package', tone: 'plain' },
    { label: 'Needs reorder', value: fmt((k.critical || 0) + (k.reorder || 0)), note: 'Review today', icon: 'alert', tone: ((k.critical || 0) + (k.reorder || 0)) ? 'warn' : 'ok' },
    { label: 'Low stock', value: fmt(k.low_risk ?? 0), note: 'At risk of running out', icon: 'trendDown', tone: (k.low_risk ?? 0) ? 'warn' : 'ok' },
    { label: 'Overstock', value: fmt(k.overstock ?? 0), note: 'Above target cover', icon: 'box', tone: 'info' },
    { label: 'Inventory value', value: usd(k.inventory_value ?? 0), note: 'At purchase cost', icon: 'money', tone: 'plain' },
    { label: '28-day demand', value: `${fmt(k.units_28 ?? 0)} units`, note: `≈ ${usd(k.revenue_28 ?? 0)} in sales`, icon: 'trendUp', tone: 'ok' },
  ]

  return <div className="ow-page">
    <header className="ow-page-head">
      <div>
        <h1>Store overview</h1>
        <p>Inventory, demand and reorder recommendations for the demo supermarket.</p>
      </div>
      <div className="ow-head-actions">
        <button type="button" className="ow-btn ow-btn-primary" onClick={() => { setAddError(''); setShowAdd(true) }}><Icon name="plus" size={16} /> Add product</button>
      </div>
    </header>

    <section className="ow-kpis" aria-label="Store summary">
      {summaryCards.map(card => <article key={card.label} className={`ow-kpi ow-kpi-${card.tone}`}>
        <span className="ow-kpi-icon"><Icon name={card.icon} size={17} /></span>
        <div><span>{card.label}</span><strong>{card.value}</strong><small>{card.note}</small></div>
      </article>)}
    </section>

    <div className="ow-main-grid">
      <section className="ow-card" aria-labelledby="ow-outlook-title">
        <div className="ow-card-head">
          <div><h2 id="ow-outlook-title">Demand forecast</h2><p>Recent sales and the next 28 days.</p></div>
          <select className="ow-select" value={selected?.id || ''} onChange={event => setSel(event.target.value)} aria-label="Choose a product">
            {items.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}
          </select>
        </div>
        {selected && <>
          <div className="ow-outlook-stats">
            <div><span>Avg. daily forecast</span><b>{fmt(selected.avg_daily ?? 0)} units</b></div>
            <div><span>Next 28 days</span><b>{fmt(selected.forecast_28 ?? 0)} units</b></div>
            <div><span>Trend vs last 28 days</span><b className={(selected.trend_pct ?? 0) >= 0 ? 'up' : 'down'}>{signed(selected.trend_pct ?? 0)}</b></div>
            <div><span>Forecast model</span><b>{selected.model}</b></div>
            <div><span>Backtest accuracy</span><b>{selected.confidence ?? 0}%</b></div>
          </div>
          <DemandChart item={selected} />
          <div className="ow-chart-legend"><span><i className="actual" /> Actual sales</span><span><i className="forecast" /> Forecast</span><span><i className="band" /> Confidence range</span></div>
          <p className="ow-explain"><Icon name="info" size={15} /> {selected.model} had the lowest validation error for {selected.name}: {selected.mape}% average error versus {selected.baseline_mape ?? '—'}% for a same-day-last-week baseline. The shaded band shows the expected range as the forecast goes further out.</p>
        </>}
      </section>

      <section className="ow-card" aria-labelledby="ow-attention-title">
        <div className="ow-card-head">
          <div><h2 id="ow-attention-title">Priority actions</h2><p>Products that need a decision.</p></div>
          <span className="ow-count">{attention.length} items</span>
        </div>
        {attention.length ? <div className="ow-attention-list">
          {attention.map(item => <button type="button" key={item.id} className="ow-attention-row" onClick={() => inspect(item)}>
            <span className="ow-attention-dot" data-status={statusKey(item)} />
            <span className="ow-attention-body">
              <b>{item.name}</b>
              <small>{item.message}</small>
            </span>
            <span className="ow-attention-meta"><StatusBadge item={item} /><em>{daysText(item.cover_days)}</em></span>
            <Icon name="arrow" size={16} />
          </button>)}
        </div> : <div className="ow-empty">Everything looks healthy — there are no urgent actions right now.</div>}
      </section>
    </div>

    <section className="ow-card" aria-labelledby="ow-catalog-title">
      <div className="ow-card-head">
        <div><h2 id="ow-catalog-title">Products</h2><p>{fmt(items.length)} products in the demo catalog. Select a row to see details.</p></div>
      </div>
      <div className="ow-toolbar">
        <label className="ow-search"><Icon name="search" size={15} /><input value={query} onChange={event => setQuery(event.target.value)} placeholder="Search products or categories" /></label>
        <label className="ow-filter"><Icon name="filter" size={14} /><select value={category} onChange={event => setCategory(event.target.value)}>{['All', ...categories].map(value => <option key={value} value={value}>{value === 'All' ? 'All categories' : value}</option>)}</select></label>
        <label className="ow-filter"><Icon name="target" size={14} /><select value={status} onChange={event => setStatus(event.target.value)}>{['All', 'Running low', 'Reorder now', 'Overstocked', 'Healthy'].map(value => <option key={value} value={value}>{value === 'All' ? 'All statuses' : value}</option>)}</select></label>
        <span className="ow-toolbar-count">{filtered.length} shown</span>
      </div>
      <div className="ow-table-wrap" tabIndex={0} role="region" aria-label="Products catalog">
        <table className="ow-table">
          <thead><tr><th>Product</th><th>Stock</th><th>Days left</th><th>Next 28 days</th><th>Status</th><th>Order</th><th>Value</th></tr></thead>
          <tbody>
            {filtered.map(item => <tr key={item.id} className={sel === item.id ? 'selected' : ''} onClick={() => setSel(item.id)}>
              <td className="ow-product-cell"><b>{item.name}</b><small>{item.category}</small></td>
              <td>{fmt(item.stock)} <small>+{fmt(item.on_order)} on order</small></td>
              <td>{daysText(item.cover_days)}</td>
              <td>{fmt(item.forecast_28)} <small>@ {item.avg_daily}/day</small></td>
              <td><StatusBadge item={item} /></td>
              <td>{item.order_qty > 0 ? <b>{fmt(item.order_qty)}</b> : '—'}</td>
              <td>{usd(item.stock_value)}</td>
            </tr>)}
            {!filtered.length && <tr><td colSpan={7}><div className="ow-empty">No products match those filters.</div></td></tr>}
          </tbody>
        </table>
      </div>
    </section>

    {selected && detail && <section className="ow-card ow-detail" id="ow-detail" aria-labelledby="ow-detail-title">
      <div className="ow-card-head">
        <div><h2 id="ow-detail-title">{selected.name}</h2>
          <p>{selected.category} · {fmt(selected.history_days ?? 0)} days of history · {selected.model} forecast</p></div>
        <div className="ow-detail-head-right">
          <StatusBadge item={detailItem} />
          {isCustom && <button type="button" className="ow-btn ow-btn-danger" onClick={removeProduct}><Icon name="trash" size={14} /> Remove</button>}
        </div>
      </div>

      <div className="ow-detail-grid">
        <div className="ow-detail-main">
          <DemandChart item={selected} height={300} />
          <div className="ow-chart-legend"><span><i className="actual" /> Actual sales</span><span><i className="forecast" /> Forecast</span><span><i className="band" /> Confidence range</span></div>
        </div>
        <aside className="ow-detail-side">
          <div className={`ow-reco ow-reco-${detail.status.toLowerCase()}`}>
            <span>Recommended action</span>
            <b>{detail.orderQty > 0 ? `Order ${fmt(detail.orderQty)} units` : 'No order needed'}</b>
            <p>{selected.message}</p>
            {detail.orderQty > 0 && <div className="ow-reco-cost"><span>Estimated purchase cost</span><strong>{usd(detail.orderQty * detail.unitCost)}</strong></div>}
          </div>
          <div className="ow-mini-stats">
            <div><span>Current stock</span><b>{fmt(detail.stock)}</b></div>
            <div><span>On order</span><b>{fmt(detail.onOrder)}</b></div>
            <div><span>Days of cover</span><b>{daysText(detail.cover)}</b></div>
            <div><span>Supplier lead time</span><b>{detail.lead} days</b></div>
            <div><span>Safety stock</span><b>{fmt(detail.safety)}</b></div>
            <div><span>Reorder point</span><b>{fmt(selected.rop)}</b></div>
          </div>
          <p className="ow-explain"><Icon name="info" size={15} /> Forecast demand over the lead time is {fmt(detail.leadDemand)} units. Safety stock ({fmt(detail.safety)}) covers demand variability at a {Math.round(detail.service * 100)}% service level, so the reorder point is {fmt(selected.rop)} units.</p>
        </aside>
      </div>

      <div className="ow-detail-lower">
        <div className="ow-weekday">
          <h3>Typical week</h3>
          <p>Average units sold by weekday — the forecast keeps the weekly rhythm your customers already show.</p>
          <WeekdayChart item={selected} />
        </div>
        <details className="ow-assumptions">
          <summary>Adjust planning assumptions</summary>
          <p>These values only update the estimate on this screen; they do not change saved inventory.</p>
          <div className="ow-input-grid">
            <label>Stock available<input type="number" min="0" value={detail.stock} onChange={event => updateOverride('stock', Number(event.target.value))} /></label>
            <label>Stock on order<input type="number" min="0" value={detail.onOrder} onChange={event => updateOverride('on_order', Number(event.target.value))} /></label>
            <label>Lead time (days)<input type="number" min="1" value={detail.lead} onChange={event => updateOverride('lead', Number(event.target.value))} /></label>
            <label>Service level (%)<input type="number" min="50" max="99.9" step="0.1" value={detail.service <= 1 ? Number((detail.service * 100).toFixed(1)) : detail.service} onChange={event => updateOverride('service_level', Number(event.target.value) / 100)} /></label>
            <label>Unit cost ($)<input type="number" min="0" step="0.01" value={detail.unitCost} onChange={event => updateOverride('cost', Number(event.target.value))} /></label>
          </div>
        </details>
      </div>
    </section>}

    {showAdd && <AddProductModal onClose={() => setShowAdd(false)} onSubmit={submitProduct} busy={busy} error={addError} />}
  </div>
}
