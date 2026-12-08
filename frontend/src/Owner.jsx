import { useEffect, useMemo, useState } from 'react'
import {
  Area, Bar, BarChart, CartesianGrid, ComposedChart, Line,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { fmt, short, usd, Icon } from './ui.jsx'

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const STATUS_ORDER = { Critical: 0, Reorder: 1, Overstock: 2, Healthy: 3 }
const PROMO_SCOPES = [
  { id: 'all', label: 'All 28 days' },
  { id: 'week1', label: 'Next 7 days' },
  { id: 'weekdays', label: 'Weekdays only' },
  { id: 'weekends', label: 'Weekends only' },
]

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
      <YAxis tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} width={44} />
      <Tooltip content={<ChartTip />} />
      <Area dataKey="band" stroke="none" fill="#2563eb" fillOpacity={0.12} isAnimationActive={false} />
      <Line type="monotone" dataKey="actual" name="Actual sales" stroke="#111827" strokeWidth={2} dot={false} connectNulls />
      <Line type="monotone" dataKey="pred" name="Forecast" stroke="#2563eb" strokeWidth={2.4} strokeDasharray="5 4" dot={false} connectNulls />
    </ComposedChart>
  </ResponsiveContainer>
}

function WeekdayChart({ item }) {
  const data = DAYS.map((day, index) => ({
    day,
    history: item.weekday_history?.[index] ?? 0,
    forecast: item.weekday_forecast?.[index] ?? 0,
  }))
  return <ResponsiveContainer width="100%" height={170}>
    <BarChart data={data} margin={{ top: 6, right: 6, left: -16, bottom: 0 }}>
      <CartesianGrid stroke="#e5e7eb" vertical={false} />
      <XAxis dataKey="day" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} />
      <YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} width={38} />
      <Tooltip formatter={(value, name) => [`${fmt(value)} units`, name]} contentStyle={{ borderRadius: 8, borderColor: '#e5e7eb', fontSize: 11 }} />
      <Bar dataKey="history" name="Last 4 weeks" fill="#d1d5db" radius={[3, 3, 0, 0]} />
      <Bar dataKey="forecast" name="Next 4 weeks" fill="#2563eb" radius={[3, 3, 0, 0]} />
    </BarChart>
  </ResponsiveContainer>
}

function exportCsv(rows) {
  const headers = ['ID', 'Product', 'Category', 'Model', 'Stock', 'OnOrder', 'DaysLeft', 'Forecast28', 'SafetyStock', 'ReorderPoint', 'OrderQty', 'Status']
  const escape = val => `"${String(val ?? '').replaceAll('"', '""')}"`
  const lines = [
    headers.join(','),
    ...rows.map(r => [
      r.id, r.name, r.category, r.model, r.stock, r.on_order,
      r.cover_days, r.forecast_28, r.safety, r.rop, r.order_qty, statusLabel(r),
    ].map(escape).join(',')),
  ]
  const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = 'stocksense_reorder_plan.csv'
  link.click()
  URL.revokeObjectURL(url)
}

export default function Owner({ d }) {
  const items = useMemo(() => d?.items || [], [d])
  const k = d?.kpis || {}
  const [sel, setSel] = useState(items[0]?.id ?? null)
  const [overrides, setOverrides] = useState({})
  const [discounts, setDiscounts] = useState({})
  const [promoScopes, setPromoScopes] = useState({})
  const [discountData, setDiscountData] = useState({})
  const [discountBusy, setDiscountBusy] = useState(false)
  const [savedOverrides, setSavedOverrides] = useState({})
  const [overrideQty, setOverrideQty] = useState('')
  const [overrideReason, setOverrideReason] = useState('')
  const [overrideBusy, setOverrideBusy] = useState(false)
  const [overrideNotice, setOverrideNotice] = useState('')
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('All')
  const [status, setStatus] = useState('All')

  useEffect(() => {
    let alive = true
    fetch('/api/overrides')
      .then(r => r.json())
      .then(payload => {
        if (!alive || !payload?.ok) return
        const latestBySku = {}
        for (const row of payload.overrides || []) {
          if (!latestBySku[row.sku_id]) latestBySku[row.sku_id] = row
        }
        setSavedOverrides(latestBySku)
      })
      .catch(() => {})
    return () => { alive = false }
  }, [d])

  const selected = items.find(item => item.id === sel) || items[0]
  const discountPct = Math.max(0, Math.min(75, Number(discounts[selected?.id] ?? 0) || 0))
  const promoScope = promoScopes[selected?.id] || 'all'
  const cacheKey = selected ? `${selected.id}:${discountPct}:${promoScope}` : ''
  const liveModelResult = cacheKey ? discountData[cacheKey] : null

  useEffect(() => {
    setOverrideQty('')
    setOverrideReason('')
    setOverrideNotice('')
  }, [selected?.id])

  useEffect(() => {
    if (!selected || discountPct === 0 || liveModelResult) {
      setDiscountBusy(false)
      return undefined
    }
    const controller = new AbortController()
    setDiscountBusy(true)
    const timer = window.setTimeout(async () => {
      try {
        const res = await fetch('/api/owner/discount-preview', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ sku: selected.id, discount_pct: discountPct, promo_scope: promoScope }),
          signal: controller.signal,
        })
        const payload = await res.json()
        if (res.ok && payload.ok) {
          setDiscountData(prev => ({ ...prev, [cacheKey]: payload }))
        }
      } catch (err) {
        if (err.name !== 'AbortError') setDiscountBusy(false)
      } finally {
        if (!controller.signal.aborted) setDiscountBusy(false)
      }
    }, 180)
    return () => {
      window.clearTimeout(timer)
      controller.abort()
    }
  }, [selected, discountPct, promoScope, cacheKey, liveModelResult])

  const adjustedSelected = useMemo(() => {
    if (!selected) return null
    if (discountPct === 0 || !liveModelResult) return selected
    return {
      ...selected,
      series: liveModelResult.series,
      avg_daily: liveModelResult.avg_daily,
      forecast_28: liveModelResult.forecast_28,
      trend_pct: liveModelResult.trend_pct,
      weekday_forecast: liveModelResult.weekday_forecast,
    }
  }, [selected, discountPct, liveModelResult])

  const detail = useMemo(() => {
    if (!adjustedSelected) return null
    const override = overrides[adjustedSelected.id] || {}
    const stock = Math.max(0, Number(override.stock ?? adjustedSelected.stock) || 0)
    const onOrder = Math.max(0, Number(override.on_order ?? adjustedSelected.on_order) || 0)
    const lead = Math.max(1, Number(override.lead ?? adjustedSelected.lead) || 1)
    const service = Number(override.service_level ?? adjustedSelected.service_level ?? d.service_level) || d.service_level || 0.95
    const unitCost = Math.max(0, Number(override.cost ?? adjustedSelected.cost) || 0)
    const forecast = (adjustedSelected.series || []).filter(row => row.pred !== undefined)
    const z = service >= 0.99 ? 2.326 : service >= 0.95 ? 1.645 : 1.282
    const safety = Math.ceil(z * Math.sqrt(((adjustedSelected.safety ** 2) / (1.645 ** 2)) * (lead / Math.max(1, adjustedSelected.lead))))
    const leadDemand = forecast.slice(0, lead).reduce((sum, row) => sum + row.pred, 0)
    const upperDemand = forecast.slice(0, lead).reduce((sum, row) => sum + (row.hi ?? row.pred), 0)
    const rop = Math.round(leadDemand + safety)
    const orderQty = Math.max(0, Math.ceil((forecast.slice(0, lead + 7).reduce((sum, row) => sum + row.pred, 0) + safety - stock - onOrder) / 10) * 10)
    let cover = adjustedSelected.cover_days
    let remaining = stock
    for (let index = 0; index < forecast.length; index += 1) {
      if (remaining < forecast[index].pred) { cover = index; break }
      remaining -= forecast[index].pred
    }
    const nextStatus = stock < leadDemand ? 'Critical' : stock + onOrder < leadDemand + safety ? 'Reorder' : cover > 14 ? 'Overstock' : 'Healthy'
    const risk = stock < leadDemand ? 'High' : stock < upperDemand ? 'Elevated' : 'Low'
    const finalOrderQty = nextStatus === 'Healthy' || nextStatus === 'Overstock' ? 0 : orderQty
    return { stock, onOrder, lead, service, unitCost, safety, leadDemand, rop, orderQty: finalOrderQty, cover, status: nextStatus, risk, daily: forecast[0]?.pred || 0 }
  }, [adjustedSelected, overrides, d])

  // Keep table & KPIs synchronized with any live discount or planning assumption edits
  const liveItems = useMemo(() => {
    if (!adjustedSelected || !detail) return items
    return items.map(item => item.id !== adjustedSelected.id ? item : {
      ...adjustedSelected,
      stock: detail.stock,
      on_order: detail.onOrder,
      cover_days: detail.cover,
      safety: detail.safety,
      rop: detail.rop,
      order_qty: detail.orderQty,
      status: detail.status,
      stockout_risk: detail.risk,
      stock_value: Math.round(detail.stock * detail.unitCost * 100) / 100,
    })
  }, [items, adjustedSelected, detail])

  const categories = useMemo(() => [...new Set(liveItems.map(item => item.category))].sort(), [liveItems])

  const filtered = useMemo(() => {
    const term = query.trim().toLowerCase()
    return liveItems.filter(item => {
      const matchesTerm = !term || `${item.name} ${item.id} ${item.category}`.toLowerCase().includes(term)
      const matchesCategory = category === 'All' || item.category === category
      const matchesStatus = status === 'All' || statusLabel(item) === status
      return matchesTerm && matchesCategory && matchesStatus
    }).sort((a, b) => (STATUS_ORDER[a.status] ?? 9) - (STATUS_ORDER[b.status] ?? 9) || String(a.name).localeCompare(String(b.name)))
  }, [liveItems, query, category, status])

  const attention = useMemo(() => [...liveItems]
    .filter(item => (STATUS_ORDER[item.status] ?? 9) < 3 || item.stockout_risk === 'High' || item.stockout_risk === 'Elevated')
    .sort((a, b) => (STATUS_ORDER[a.status] ?? 9) - (STATUS_ORDER[b.status] ?? 9) || (Number(a.cover_days) || 0) - (Number(b.cover_days) || 0))
    .slice(0, 5), [liveItems])

  const liveKpis = useMemo(() => {
    const reorderCount = liveItems.filter(i => i.status === 'Critical' || i.status === 'Reorder').length
    const lowCount = liveItems.filter(i => i.status === 'Critical' || i.stockout_risk === 'High').length
    const overCount = liveItems.filter(i => i.status === 'Overstock').length
    const invVal = liveItems.reduce((s, i) => s + (Number(i.stock_value) || 0), 0)
    const units28 = liveItems.reduce((s, i) => s + (Number(i.forecast_28) || 0), 0)
    const rev28 = liveItems.reduce((s, i) => s + (Number(i.forecast_28) || 0) * (Number(i.price) || 0), 0)
    return { reorderCount, lowCount, overCount, invVal, units28, rev28 }
  }, [liveItems])

  const setDiscount = value => {
    if (!selected) return
    const clamped = Math.max(0, Math.min(75, Number(value) || 0))
    setDiscounts(prev => ({ ...prev, [selected.id]: clamped }))
  }

  const updateOverride = (key, value) => {
    if (!selected) return
    setOverrides(prev => ({ ...prev, [selected.id]: { ...prev[selected.id], [key]: value } }))
  }

  const submitDecision = async (decision, qtyOverride = null) => {
    if (!selected || !detail) return
    setOverrideBusy(true); setOverrideNotice('')
    const revised = qtyOverride != null ? qtyOverride : (overrideQty !== '' ? Number(overrideQty) : detail.orderQty)
    try {
      const res = await fetch('/api/overrides', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sku_id: selected.id,
          original_qty: detail.orderQty,
          revised_qty: Math.max(0, Number(revised) || 0),
          decision,
          reason: overrideReason || (decision === 'approve' ? 'Approved system recommendation' : 'Adjusted by store owner'),
          user_role: 'owner',
        }),
      })
      const payload = await res.json()
      if (!res.ok || !payload.ok) throw new Error(payload.error || 'Could not save decision.')
      setSavedOverrides(prev => ({ ...prev, [selected.id]: payload.override }))
      setOverrideNotice(decision === 'approve' ? 'Order approved and logged.' : 'Override saved to audit log.')
    } catch (err) {
      setOverrideNotice(err.message)
    } finally {
      setOverrideBusy(false)
    }
  }

  const inspect = item => {
    setSel(item.id)
    window.setTimeout(() => document.getElementById('ow-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 0)
  }

  if (!d || !Array.isArray(d.items)) return <div className="ow-empty">Store data could not be loaded. Please refresh and try again.</div>
  if (!items.length) return <div className="ow-empty">No products are available yet.</div>

  const detailItem = detail ? { ...adjustedSelected, status: detail.status, stockout_risk: detail.risk } : adjustedSelected
  const savedForSelected = selected ? savedOverrides[selected.id] : null
  const summaryCards = [
    { label: 'Products', value: fmt(liveItems.length), note: `${categories.length} categories`, tone: 'plain' },
    { label: 'Needs reorder', value: fmt(liveKpis.reorderCount), note: 'Review today', tone: liveKpis.reorderCount ? 'warn' : 'ok' },
    { label: 'Low stock', value: fmt(liveKpis.lowCount), note: 'At risk of running out', tone: liveKpis.lowCount ? 'warn' : 'ok' },
    { label: 'Overstock', value: fmt(liveKpis.overCount), note: 'Above target cover', tone: 'info' },
    { label: 'Inventory value', value: usd(liveKpis.invVal || k.inventory_value || 0), note: 'At purchase cost', tone: 'plain' },
    { label: '28-day demand', value: `${fmt(liveKpis.units28)} units`, note: `≈ ${usd(liveKpis.rev28)} in sales`, tone: 'ok' },
  ]

  return <div className="ow-page">
    <header className="ow-page-head">
      <div>
        <h1>Store overview</h1>
        <p>Inventory, demand and reorder recommendations.</p>
      </div>
    </header>

    <section className="ow-kpis" aria-label="Store summary">
      {summaryCards.map(card => <article key={card.label} className={`ow-kpi ow-kpi-${card.tone}`}>
        <div><span>{card.label}</span><strong>{card.value}</strong><small>{card.note}</small></div>
      </article>)}
    </section>

    <div className="ow-main-grid">
      <section className="ow-card" aria-labelledby="ow-outlook-title">
        <div className="ow-card-head">
          <div><h2 id="ow-outlook-title">Demand forecast</h2><p>Recent sales and the next 28 days.</p></div>
          <div className="ow-head-controls">
            <label className="ow-discount-ctrl" htmlFor="ow-discount-input">
              <span>Discount</span>
              <input type="range" min="0" max="50" step="1" value={discountPct} onChange={event => setDiscount(event.target.value)} aria-label="Planned discount percentage slider" />
              <span className="ow-discount-num">
                <input id="ow-discount-input" type="number" min="0" max="75" step="1" value={discountPct} onChange={event => setDiscount(event.target.value)} />
                <em>%</em>
              </span>
              {discountPct > 0 && <button type="button" className="ow-discount-reset" onClick={() => setDiscount(0)}>Reset</button>}
            </label>
            {discountPct > 0 && (
              <select
                className="ow-select"
                aria-label="Promotion schedule"
                value={promoScope}
                onChange={event => setPromoScopes(prev => ({ ...prev, [selected.id]: event.target.value }))}
              >
                {PROMO_SCOPES.map(s => <option key={s.id} value={s.id}>{s.label}</option>)}
              </select>
            )}
            <select className="ow-select" value={selected?.id || ''} onChange={event => setSel(event.target.value)} aria-label="Choose a product">
              {items.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
          </div>
        </div>
        {adjustedSelected && <>
          <div className="ow-outlook-stats">
            <div><span>Avg. daily forecast</span><b>{fmt(adjustedSelected.avg_daily ?? 0)} units</b></div>
            <div><span>Next 28 days</span><b>{fmt(adjustedSelected.forecast_28 ?? 0)} units</b></div>
            <div><span>Trend vs last 28 days</span><b className={(adjustedSelected.trend_pct ?? 0) >= 0 ? 'up' : 'down'}>{signed(adjustedSelected.trend_pct ?? 0)}</b></div>
            <div><span>Forecast model</span><b>{adjustedSelected.model}</b></div>
            <div><span>Backtest accuracy</span><b>{adjustedSelected.confidence ?? 0}%</b></div>
          </div>
          <DemandChart item={adjustedSelected} />
          <div className="ow-chart-legend"><span><i className="actual" /> Actual sales</span><span><i className="forecast" /> Forecast{discountPct > 0 ? ` (${discountPct}% · ${PROMO_SCOPES.find(s => s.id === promoScope)?.label})` : ''}</span><span><i className="band" /> Confidence range</span>{discountBusy && <span>Recalculating with {adjustedSelected.model}…</span>}</div>
          <p className="ow-explain"><Icon name="info" size={15} /> {discountPct > 0 && liveModelResult
            ? `Re-run of ${adjustedSelected.model} with a ${discountPct}% discount (${PROMO_SCOPES.find(s => s.id === promoScope)?.label}): ${fmt(adjustedSelected.avg_daily)} units/day vs. ${fmt(selected.avg_daily)} baseline (${fmt(adjustedSelected.forecast_28)} units over 28 days).`
            : `${adjustedSelected.model} had the lowest validation error for ${adjustedSelected.name}: ${adjustedSelected.mape}% average error versus ${adjustedSelected.baseline_mape ?? '—'}% for a same-day-last-week baseline. The shaded band shows the expected range as the forecast goes further out.`}</p>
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
        <div><h2 id="ow-catalog-title">Products</h2><p>{fmt(liveItems.length)} products in the catalog. Select a row to inspect details and approve orders.</p></div>
        <button type="button" className="ow-btn ow-btn-ghost" onClick={() => exportCsv(filtered)}>
          <Icon name="download" size={14} /> Export CSV
        </button>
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

    {adjustedSelected && detail && <section className="ow-card ow-detail" id="ow-detail" aria-labelledby="ow-detail-title">
      <div className="ow-card-head">
        <div><h2 id="ow-detail-title">{adjustedSelected.name}</h2>
          <p>{adjustedSelected.category} · {fmt(adjustedSelected.history_days ?? 0)} days of history · {adjustedSelected.model} forecast{discountPct > 0 ? ` · ${discountPct}% discount (${PROMO_SCOPES.find(s => s.id === promoScope)?.label})` : ''}</p></div>
        <div className="ow-detail-head-right">
          <StatusBadge item={detailItem} />
        </div>
      </div>

      <div className="ow-detail-grid">
        <div className="ow-detail-main">
          <div className={`ow-reco ow-reco-${detail.status.toLowerCase()}`}>
            <span>Recommended action</span>
            <b>{detail.orderQty > 0 ? `Order ${fmt(detail.orderQty)} units` : 'No order needed'}</b>
            <p>{selected.message}</p>
            {detail.orderQty > 0 && <div className="ow-reco-cost"><span>Estimated purchase cost</span><strong>{usd(detail.orderQty * detail.unitCost)}</strong></div>}
          </div>
          <div className="ow-mini-stats" style={{ marginTop: 12 }}>
            <div><span>Current stock</span><b>{fmt(detail.stock)}</b></div>
            <div><span>On order</span><b>{fmt(detail.onOrder)}</b></div>
            <div><span>Days of cover</span><b>{daysText(detail.cover)}</b></div>
            <div><span>Supplier lead time</span><b>{detail.lead} days</b></div>
            <div><span>Safety stock</span><b>{fmt(detail.safety)}</b></div>
            <div><span>Reorder point</span><b>{fmt(detail.rop)}</b></div>
          </div>
          <p className="ow-explain"><Icon name="info" size={15} /> Forecast demand over the lead time is {fmt(detail.leadDemand)} units. Safety stock ({fmt(detail.safety)}) covers demand variability at a {Math.round(detail.service * 100)}% service level, so the reorder point is {fmt(detail.rop)} units.</p>
        </div>

        <aside className="ow-detail-side">
          <div className="ow-override-box">
            <h3>Approve or override order</h3>
            <p>Decisions are saved to SQLite with a timestamp for auditability.</p>
            {savedForSelected && (
              <div className="ow-override-saved">
                <Icon name="check" size={14} />
                <span>
                  Last saved: <b>{savedForSelected.decision}</b> ({fmt(savedForSelected.revised_qty)} units)
                  {savedForSelected.reason ? ` — ${savedForSelected.reason}` : ''}
                </span>
              </div>
            )}
            <div className="ow-input-grid" style={{ marginTop: 8 }}>
              <label>Order quantity (units)
                <input type="number" min="0" placeholder={String(detail.orderQty)} value={overrideQty} onChange={e => setOverrideQty(e.target.value)} />
              </label>
              <label>Reason / note
                <input type="text" placeholder="e.g. Confirmed with supplier" value={overrideReason} onChange={e => setOverrideReason(e.target.value)} />
              </label>
            </div>
            <div className="ow-override-actions">
              <button type="button" className="ow-btn ow-btn-primary" disabled={overrideBusy} onClick={() => submitDecision('approve', detail.orderQty)}>
                <Icon name="check" size={14} /> Approve ({fmt(detail.orderQty)})
              </button>
              <button type="button" className="ow-btn ow-btn-ghost" disabled={overrideBusy} onClick={() => submitDecision('override')}>
                Save override
              </button>
            </div>
            {overrideNotice && <p className="ow-override-note">{overrideNotice}</p>}
          </div>
        </aside>
      </div>

      <div className="ow-detail-lower">
        <div className="ow-weekday">
          <h3>Typical week</h3>
          <p>Average units sold by weekday — the forecast keeps the weekly rhythm your customers already show.</p>
          <WeekdayChart item={adjustedSelected} />
        </div>
        <details className="ow-assumptions">
          <summary>Adjust planning assumptions</summary>
          <p>Updates live stock and policy values for this product across the dashboard.</p>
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
  </div>
}
