import { useEffect, useMemo, useState } from 'react'
import {
  Area, Bar, BarChart, CartesianGrid, Cell, ComposedChart, Legend, Line, LineChart,
  ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { fmt, short } from './ui.jsx'

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const sign = value => `${value > 0 ? '+' : ''}${value}`
const Card = ({ title, note, children, className = '' }) => <section className={`card ${className}`}><h3>{title}</h3>{note && <p className="sub">{note}</p>}{children}</section>
const Chart = ({ children, height = 250 }) => <ResponsiveContainer width="100%" height={height}>{children}</ResponsiveContainer>

function Kpi({ label, value, note, tone = '' }) {
  return <article className={`an-kpi ${tone}`}><span>{label}</span><b>{value}</b>{note && <small>{note}</small>}</article>
}

function MethodStrip({ method, folds, horizon }) {
  return <Card title="Method" note={method?.text || 'Each product is evaluated with the same rolling-origin windows.'}>
    <div className="an-method-bar">
      <div><b>4</b><span>candidate models</span></div>
      <div><b>{folds}</b><span>walk-forward folds</span></div>
      <div><b>{horizon}</b><span>day test window</span></div>
      <div><b>MAPE</b><span>selection metric</span></div>
    </div>
  </Card>
}

function Leaderboard({ d }) {
  const rows = d.leaderboard || []
  return <Card title="Model leaderboard" note={`Average validation error across all ${d.dataset.skus} products. Lower MAPE is better; "wins" counts the products where the model was selected.`}>
    <Chart height={230}>
      <BarChart data={rows.map(row => ({ name: row.name, model: row.avg_mape, baseline: row.avg_naive }))} margin={{ left: -12 }}>
        <CartesianGrid vertical={false} stroke="#e5e7eb" />
        <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} />
        <YAxis unit="%" tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} />
        <Tooltip formatter={value => `${value}%`} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 12 }} />
        <ReferenceLine y={rows[0]?.avg_naive} stroke="#b7c4b5" strokeDasharray="4 4" />
        <Bar dataKey="baseline" name="Naive baseline" fill="#cdd8c9" radius={[4, 4, 0, 0]} />
        <Bar dataKey="model" name="Validation MAPE" radius={[4, 4, 0, 0]}>
          {rows.map(row => <Cell key={row.name} fill={row.color} />)}
        </Bar>
      </BarChart>
    </Chart>
    <div className="an-rank-list">
      {rows.map(row => <div className="an-rank" key={row.name}>
        <div className="an-rank-top"><span className="chip" style={{ background: row.color }}>{row.name}</span><b>{row.avg_mape}%</b></div>
        <p>{row.aspect}</p>
        <div className="an-rank-meta"><span>{row.wins} product win{row.wins === 1 ? '' : 's'}</span><span>RMSE {row.avg_rmse}</span><span>Naive {row.avg_naive}%</span></div>
      </div>)}
    </div>
  </Card>
}

function ProductTable({ d, onFocus }) {
  return <Card title="Selected model per product" note="Select a product to inspect its validation and forecast.">
    <div className="scroll"><table className="tbl">
      <thead><tr><th>Product</th><th>Category</th><th>Selected model</th><th className="num">MAPE</th><th className="num">Naive</th><th className="num">Improvement</th><th className="num">Accuracy</th><th className="num">RMSE</th></tr></thead>
      <tbody>{d.skus.map(sku => (
        <tr key={sku.id} className="row" onClick={() => onFocus(sku.id)}>
          <td><b>{sku.name}</b></td>
          <td>{sku.category}</td>
          <td><span className="chip" style={{ background: sku.selected_color }}>{sku.selected_model}</span></td>
          <td className="num">{sku.selection_score}</td>
          <td className="num">{sku.baseline_score}</td>
          <td className="num" style={{ color: sku.improvement > 0 ? '#067647' : '#b42318' }}>{sign(sku.improvement)}</td>
          <td className="num">{Math.max(0, 100 - sku.selection_score).toFixed(1)}%</td>
          <td className="num">{sku.comparison.find(row => row.selected)?.rmse}</td>
        </tr>))}
      </tbody>
    </table></div>
  </Card>
}

function Overview({ d, onFocus }) {
  const skus = d.skus || []
  const summary = d.summary || {}
  const avg = key => skus.length ? Number((skus.reduce((sum, row) => sum + (row[key] || 0), 0) / skus.length).toFixed(2)) : 0
  const selectedAvg = summary.selected_avg_mape ?? avg('selection_score')
  const naiveAvg = summary.naive_avg_mape ?? avg('baseline_score')
  const improvement = summary.improvement ?? Number((naiveAvg - selectedAvg).toFixed(2))
  const improvementPct = summary.improvement_pct ?? (naiveAvg ? Number(((naiveAvg - selectedAvg) / naiveAvg * 100).toFixed(1)) : 0)
  const bestModel = summary.best_model || (d.leaderboard?.[0]?.name ?? '—')
  const bestWins = summary.best_model_wins ?? d.leaderboard?.[0]?.wins ?? 0

  return <>
    <div className="an-kpis">
      <Kpi label="Selected models · avg MAPE" value={`${selectedAvg}%`} note="Lower is better" tone="good" />
      <Kpi label="Naive baseline · avg MAPE" value={`${naiveAvg}%`} note="Same day last week" />
      <Kpi label="Improvement over baseline" value={`${sign(improvement)} pts`} note={`${improvementPct}% lower error`} tone={improvement > 0 ? 'good' : 'bad'} />
      <Kpi label="Most selected model" value={bestModel} note={`${bestWins} of ${d.dataset.skus} products`} />
      <Kpi label="Validation setup" value={`${d.selection.n_folds} folds`} note={`${d.horizon}-day test window`} />
    </div>

    <MethodStrip method={d.method} folds={d.selection.n_folds} horizon={d.horizon} />
    <div className="an-grid2"><Leaderboard d={d} />
      <Card title="Metrics" note="Definitions used on this page.">
        <div className="an-notes">
          <div><b>MAPE</b><p>Average percentage error. Useful for comparing products of different sizes, but unstable when demand is near zero — the pipeline then ranks on RMSE instead.</p></div>
          <div><b>RMSE</b><p>Typical error in units per day, sensitive to large misses. Lower means fewer expensive surprises.</p></div>
          <div><b>Naive baseline</b><p>“Sell the same as this weekday last week.” A useful model must beat this simple rule, otherwise the added complexity is not justified.</p></div>
          <div><b>Walk-forward</b><p>Training only uses data available before each test window, so the score reflects genuine future prediction rather than fitting the past.</p></div>
        </div>
      </Card>
    </div>

    <ProductTable d={d} onFocus={onFocus} />

    <div className="an-grid2">
      <Card title="Dataset used for training" note={`${fmt(d.dataset.rows)} daily records · ${d.dataset.skus} products · ${d.dataset.start} to ${d.dataset.end} (${fmt(d.dataset.date_span_days)} days).`}>
        <Chart height={200}><BarChart data={d.dataset.monthly} margin={{ left: -12 }}><CartesianGrid vertical={false} stroke="#e5e7eb" /><XAxis dataKey="month" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} minTickGap={24} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><Tooltip formatter={value => [`${fmt(value)} units`, 'Units sold']} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Bar dataKey="units" fill="#175cd3" radius={[3, 3, 0, 0]} /></BarChart></Chart>
        <p className="sub" style={{ marginTop: 10 }}>Model inputs: {d.dataset.features.join(', ')}. Only drivers that are present and vary are used; missing or constant columns are dropped rather than fed as zeros.</p>
      </Card>
      <Card title="Products by category" note="Share of historical units sold in the synthetic store.">
        <div className="an-category-list">
          {(d.dataset.categories || []).map(category => <div key={category.category} className="an-category">
            <span>{category.category}</span>
            <div className="an-category-bar"><i style={{ width: `${Math.max(4, category.units / Math.max(...d.dataset.categories.map(row => row.units)) * 100)}%` }} /></div>
            <b>{fmt(category.units)}</b>
          </div>)}
        </div>
      </Card>
    </div>
  </>
}

function ComparisonTable({ sku }) {
  const baseline = sku.comparison.find(row => row.baseline)
  return <div className="scroll"><table className="tbl">
    <thead><tr><th>Model</th><th className="num">MAPE</th><th className="num">RMSE</th><th className="num">MAE</th><th className="num">R²</th><th className="num">Δ vs naive</th></tr></thead>
    <tbody>{sku.comparison.map(row => {
      const delta = row.baseline ? null : Math.round((row.mape - (baseline?.mape || 0)) * 100) / 100
      return <tr key={row.model} style={row.selected ? { background: '#f5f8ff' } : undefined}>
        <td><span className="chip" style={{ background: row.color }}>{row.model}</span>{row.selected && <b> · selected</b>}</td>
        <td className="num">{row.mape}%</td><td className="num">{row.rmse}</td><td className="num">{row.mae}</td><td className="num">{row.r2}</td>
        <td className="num" style={{ color: delta == null ? undefined : delta < 0 ? '#067647' : '#b42318' }}>{delta == null ? '—' : sign(delta)}</td>
      </tr>
    })}</tbody>
  </table></div>
}

function Importance({ data, color }) {
  return <Chart height={260}><BarChart data={data} layout="vertical" margin={{ left: 44 }}><CartesianGrid horizontal={false} stroke="#e5e7eb" /><XAxis type="number" unit="%" tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} /><YAxis type="category" dataKey="feature" tick={{ fontSize: 11, fill: '#6b7280' }} axisLine={false} tickLine={false} width={92} /><Tooltip formatter={value => `${value}%`} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Bar dataKey="value" fill={color} radius={[0, 4, 4, 0]} /></BarChart></Chart>
}

function Diagnostics({ name, extras: x, color, residuals }) {
  if (name === 'ARIMA') return <div className="an-grid2">
    <Card title="Model specification" note="SARIMAX with planned discounts as an external input.">
      <div className="kv"><span>Order (p,d,q)</span><b>{x.order}</b><span>Seasonal (P,D,Q)[s]</span><b>{x.seasonal_order}</b><span>AIC</span><b>{x.aic}</b><span>BIC</span><b>{x.bic}</b><span>Residual std</span><b>{x.resid_std}</b></div>
    </Card>
    <Card title="Autocorrelation (ACF)" note="Residual bars near zero mean the model captured the weekly pattern.">
      <Chart height={240}><BarChart data={x.acf.map((value, index) => ({ lag: index, sales: value, residuals: x.resid_acf[index] }))} margin={{ left: -12 }}><CartesianGrid vertical={false} stroke="#e5e7eb" /><XAxis dataKey="lag" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><Tooltip contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Legend /><ReferenceLine y={0} stroke="#98a2b3" /><Bar dataKey="sales" fill="#c7d7fe" name="differenced sales" /><Bar dataKey="residuals" fill={color} name="residuals" /></BarChart></Chart>
    </Card>
  </div>
  if (name === 'Prophet') return <>
    <Card title="Trend component" note={`${x.changepoints} changepoints · ${x.mode} seasonality.`}>
      <Chart height={240}><LineChart data={x.trend} margin={{ left: -12 }}><CartesianGrid vertical={false} stroke="#e5e7eb" /><XAxis dataKey="date" tickFormatter={short} tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} minTickGap={30} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} domain={['auto', 'auto']} /><Tooltip labelFormatter={short} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Line dataKey="v" stroke={color} strokeWidth={2.5} dot={false} name="trend (units/day)" /></LineChart></Chart>
    </Card>
    <div className="an-grid2">
      <Card title="Weekly seasonality" note="% effect on demand by weekday.">
        <Chart height={210}><BarChart data={x.weekly.map((value, index) => ({ day: DAYS[index], value }))}><XAxis dataKey="day" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><Tooltip formatter={value => `${value}%`} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Bar dataKey="value" fill={color} radius={[3, 3, 0, 0]} /></BarChart></Chart>
      </Card>
      <Card title="Yearly seasonality" note={`Holiday windows add up to ±${x.holiday_effect}%.`}>
        <Chart height={210}><BarChart data={x.yearly.map((value, index) => ({ month: MONTHS[index], value }))}><XAxis dataKey="month" tick={{ fontSize: 9, fill: '#6b7280' }} axisLine={false} tickLine={false} interval={1} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><Tooltip formatter={value => `${value}%`} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Bar dataKey="value" fill="#dc6803" radius={[3, 3, 0, 0]} /></BarChart></Chart>
      </Card>
    </div>
  </>
  return <div className="an-grid2">
    <Card title="Feature importance" note="Which inputs drive this product's prediction."><Importance data={x.importance} color={color} /></Card>
    <Card title="Hyperparameters & residuals" note={name === 'Random Forest' ? `Average disagreement between trees: ±${x.tree_spread} units/day.` : 'Boosted trees fitted sequentially, each correcting the previous errors.'}>
      <div className="kv">{Object.entries(x.params).map(([key, value]) => <span key={key} className="an-kv"><span>{key}</span><b>{value}</b></span>)}</div>
      <Chart height={170}><BarChart data={residuals.map((value, index) => ({ index, value }))} margin={{ left: -12 }}><XAxis dataKey="index" hide /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><Tooltip contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><ReferenceLine y={0} stroke="#98a2b3" /><Bar dataKey="value" fill={color} name="actual − predicted" /></BarChart></Chart>
    </Card>
  </div>
}

function SkuDetail({ sku, d, onBack }) {
  const result = sku.result
  const metrics = result.metrics
  const extras = result.extras
  const uncertainty = result.uncertainty
  const color = sku.selected_color
  const line = [
    ...result.history.slice(-45).map(row => ({ date: row.date, actual: row.actual })),
    ...result.forecast.map(row => ({ date: row.date, pred: row.pred, band: [row.lo, row.hi] })),
  ]
  const backtest = result.backtest
  const coverage = result.interval_coverage
  const beatsBaseline = sku.improvement > 0

  return <>
    <div className="an-detail-head">
      <button type="button" className="ow-btn ow-btn-ghost" onClick={onBack}>← All products</button>
      <div><h2>{sku.name}</h2><p>{sku.category} · selected model <b>{sku.selected_model}</b></p></div>
      <span className="chip" style={{ background: color }}>{sku.selected_model}</span>
    </div>

    <Card title="Model selection" note="The lowest validation error wins for each product.">
      <div className="why"><b>{sku.selected_model}:</b> {sku.reason}{beatsBaseline
        ? ` It lowers validation error by ${sku.improvement} ${sku.metric_used.toUpperCase()} points versus the naive baseline.`
        : ` It does not beat the naive baseline on ${sku.metric_used.toUpperCase()}; treat this product's forecast with caution.`}</div>
      <div className="an-metric-row">
        <div><b>{metrics.mape}%</b><span>MAPE</span></div>
        <div><b>{metrics.mae}</b><span>MAE (units/day)</span></div>
        <div><b>{metrics.rmse}</b><span>RMSE</span></div>
        <div><b>{metrics.r2}</b><span>R²</span></div>
        <div><b>{metrics.accuracy}%</b><span>Accuracy</span></div>
        <div><b>{coverage ? `${coverage.pct}%` : '—'}</b><span>Interval coverage</span></div>
      </div>
    </Card>

    <div className="an-grid2">
      <Card title="All models vs the naive baseline" note={`Walk-forward mean ${sku.metric_used.toUpperCase()} over ${d.selection.n_folds} rolling folds. The selected row is highlighted.`}>
        <ComparisonTable sku={sku} />
      </Card>
      <Card title="Validation folds" note="Each fold trains on the past and tests on the next 28 days. Every model and the baseline use identical windows.">
        <div className="scroll"><table className="tbl">
          <thead><tr><th>Model</th>{sku.folds[sku.selected_model].map(fold => <th key={fold.fold} className="num">Fold {fold.fold}</th>)}</tr></thead>
          <tbody>{sku.comparison.filter(row => !row.baseline).map(row => <tr key={row.model} style={row.selected ? { background: '#f5f8ff' } : undefined}>
            <td><span className="chip" style={{ background: row.color }}>{row.model}</span></td>
            {sku.folds[row.model].map(fold => <td key={fold.fold} className="num">{fold.mape}%</td>)}
          </tr>)}
            <tr><td><small>test window</small></td>{sku.folds[sku.selected_model].map(fold => <td key={fold.fold} className="num"><small>{short(fold.test_start)} → {short(fold.test_end)}</small></td>)}</tr>
          </tbody>
        </table></div>
      </Card>
    </div>

    <div className="an-grid2">
      <Card title="Backtest: predicted vs actual" note={`The selected model was trained without the last ${backtest.length} days, then asked to predict them.`}>
        <Chart height={260}><LineChart data={backtest} margin={{ left: -12 }}><CartesianGrid vertical={false} stroke="#e5e7eb" /><XAxis dataKey="date" tickFormatter={short} tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} minTickGap={24} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} domain={['auto', 'auto']} /><Tooltip labelFormatter={short} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Legend /><Line dataKey="actual" name="Actual" stroke="#101828" strokeWidth={2} dot={false} /><Line dataKey="pred" name="Predicted" stroke={color} strokeWidth={2.4} dot={false} strokeDasharray="5 3" /></LineChart></Chart>
      </Card>
      <Card title="28-day forecast with confidence range" note={`Refit on all history. The band is the ${Math.round(uncertainty.level * 100)}% prediction interval estimated from backtest errors.`}>
        <Chart height={260}><ComposedChart data={line} margin={{ left: -12 }}><CartesianGrid vertical={false} stroke="#e5e7eb" /><XAxis dataKey="date" tickFormatter={short} tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} minTickGap={24} /><YAxis tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} domain={['auto', 'auto']} /><Tooltip labelFormatter={short} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Legend /><Area dataKey="band" name="Range" stroke="none" fill={color} fillOpacity={0.16} /><Line dataKey="actual" name="Actual" stroke="#101828" strokeWidth={2} dot={false} /><Line dataKey="pred" name="Forecast" stroke={color} strokeWidth={2.4} dot={false} /></ComposedChart></Chart>
        <div className="an-band-stats">
          <span>Day 1 <b>±{Math.round(uncertainty.z * uncertainty.error_scale[0])}</b></span>
          <span>Day 7 <b>±{Math.round(uncertainty.z * uncertainty.error_scale[6])}</b></span>
          <span>Day 14 <b>±{Math.round(uncertainty.z * uncertainty.error_scale[13])}</b></span>
          <span>Day 28 <b>±{Math.round(uncertainty.z * uncertainty.error_scale[27])}</b></span>
        </div>
      </Card>
    </div>

    <Diagnostics name={sku.selected_model} extras={extras} color={color} residuals={result.residuals} />
  </>
}

function RunsView({ d, run }) {
  const [runs, setRuns] = useState(null)
  const [monitoring, setMonitoring] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let alive = true
    Promise.all([fetch('/api/runs').then(response => response.json()), fetch('/api/monitoring').then(response => response.json())])
      .then(([runList, monitor]) => { if (alive) { setRuns(runList); setMonitoring(monitor) } })
      .catch(() => { if (alive) setError('Could not load run history.') })
    return () => { alive = false }
  }, [])

  if (error) return <Card title="Model runs"><p className="sub">{error}</p></Card>
  if (!runs || !monitoring) return <Card title="Model runs"><p className="sub">Loading run history…</p></Card>
  if (!runs.runs || runs.runs.length === 0) return <Card title="Model runs"><div className="empty">No training runs found yet. Use “Retrain models” to create one.</div></Card>

  const list = runs.runs
  const latest = list[0]
  const chrono = [...list].reverse()
  const flags = monitoring.deteriorated || []

  return <>
    <Card title="Current run" note="Training is separated from serving: the pipeline produces and saves a run; the API simply loads the latest one.">
      <div className="kv">
        <span>Run ID</span><b>{run?.run_id || latest.run_id}</b>
        <span>Trained at</span><b>{run?.trained_at ? new Date(run.trained_at).toLocaleString() : new Date(latest.created_at).toLocaleString()}</b>
        <span>Duration</span><b>{latest.duration_s != null ? `${latest.duration_s}s` : '—'}</b>
        <span>Dataset</span><b>{fmt(d.dataset.rows)} daily records · {d.dataset.skus} products · {d.dataset.start} → {d.dataset.end}</b>
        <span>Forecast horizon</span><b>{d.horizon} days</b>
        <span>Validation</span><b>{d.selection.n_folds} rolling-origin folds</b>
      </div>
    </Card>

    <div className="an-grid2">
      <Card title="Validation vs naive baseline" note="Selected model per product, averaged. Lower MAPE is better.">
        <div className="an-metric-row">
          <div><b>{monitoring.overall.avg_mape}%</b><span>mean validation MAPE</span></div>
          <div><b>{monitoring.overall.avg_naive}%</b><span>naive baseline</span></div>
          <div><b>{sign(monitoring.overall.improvement)}</b><span>points better than naive</span></div>
        </div>
      </Card>
      <Card title="Drift check" note={`Compares the latest run with the previous one. A product is flagged if MAPE rises by ≥${Math.round(monitoring.thresholds.rel * 100)}% or ≥${monitoring.thresholds.abs_points} points.`}>
        {monitoring.has_history
          ? (flags.length ? <p className="sub" style={{ color: '#b42318' }}><b>{flags.length} product(s) deteriorated:</b> {flags.join(', ')}</p>
            : <p className="sub" style={{ color: '#067647' }}>No significant deterioration versus the previous run.</p>)
          : <p className="sub">Only one run so far — retrain later to build history.</p>}
      </Card>
    </div>

    <Card title="Per-product monitoring" note="Latest validation error, previous run and the change.">
      <div className="scroll"><table className="tbl">
        <thead><tr><th>Product</th><th>Model</th><th className="num">MAPE</th><th className="num">RMSE</th><th className="num">MAE</th><th className="num">Naive</th><th className="num">Previous</th><th className="num">Δ MAPE</th><th>Status</th></tr></thead>
        <tbody>{monitoring.skus.map(row => <tr key={row.sku_id}>
          <td><b>{row.sku_id}</b></td><td>{row.model}</td>
          <td className="num">{row.mape}%</td><td className="num">{row.rmse}</td><td className="num">{row.mae}</td>
          <td className="num">{row.naive_mape}%</td><td className="num">{row.prev_mape != null ? `${row.prev_mape}%` : '—'}</td>
          <td className="num" style={{ color: row.delta_mape == null ? undefined : row.delta_mape > 0 ? '#b42318' : '#067647' }}>{row.delta_mape == null ? '—' : sign(row.delta_mape)}</td>
          <td>{row.deteriorated ? <span className="pill Critical">Deteriorated</span> : row.model_changed ? <span className="pill Reorder">Model changed</span> : <span className="pill Healthy">Stable</span>}</td>
        </tr>)}</tbody>
      </table></div>
    </Card>

    <Card title="Training history" note={`${list.length} saved run(s). Each retrain appends a new run.`}>
      {chrono.length >= 2 && <Chart height={210}><LineChart data={chrono.map(row => ({ when: new Date(row.created_at).toLocaleDateString(), mape: row.avg_mape, naive: row.avg_naive }))} margin={{ left: -12 }}><CartesianGrid vertical={false} stroke="#e5e7eb" /><XAxis dataKey="when" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><YAxis unit="%" tick={{ fontSize: 10, fill: '#6b7280' }} axisLine={false} tickLine={false} /><Tooltip formatter={value => `${value}%`} contentStyle={{ borderRadius: 10, borderColor: '#e4e7ec', fontSize: 11 }} /><Legend /><Line dataKey="naive" name="Naive" stroke="#d0d5dd" strokeWidth={2} dot /><Line dataKey="mape" name="Selected models" stroke="#175cd3" strokeWidth={2.5} dot /></LineChart></Chart>}
      <div className="scroll" style={{ marginTop: 8 }}><table className="tbl">
        <thead><tr><th>Run ID</th><th>When</th><th className="num">Duration</th><th className="num">Avg MAPE</th><th className="num">Naive</th><th className="num">Products</th><th className="num">Horizon</th></tr></thead>
        <tbody>{list.map(row => <tr key={row.run_id}>
          <td><small>{row.run_id}</small></td><td>{new Date(row.created_at).toLocaleString()}</td>
          <td className="num">{row.duration_s != null ? `${row.duration_s}s` : '—'}</td>
          <td className="num">{row.avg_mape}%</td><td className="num">{row.avg_naive}%</td>
          <td className="num">{row.n_skus}</td><td className="num">{row.horizon}</td>
        </tr>)}</tbody>
      </table></div>
    </Card>
  </>
}

export default function Analyst({ d, run }) {
  const [tab, setTab] = useState('overview')
  const [focus, setFocus] = useState(null)
  const focused = useMemo(() => d.skus?.find(row => row.id === focus), [d, focus])

  const openProduct = id => {
    setTab('overview')
    setFocus(id)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  return <div className="an-page">
    <header className="an-head">
      <div>
        <h1>Model workbench</h1>
        <p>Compare models and inspect validation for each product.</p>
      </div>
      <div className="an-run-meta">
        <span><b>{d.dataset.skus}</b> products</span>
        <span><b>{d.dataset.rows.toLocaleString()}</b> daily records</span>
        <span><b>{d.selection.n_folds}</b> validation folds</span>
        {run?.run_id && <span className="an-run-id">run {run.run_id}</span>}
      </div>
    </header>

    <div className="an-tabbar">
      <button className={tab === 'overview' ? 'on' : ''} onClick={() => { setTab('overview'); setFocus(null) }}>Model overview</button>
      <button className={tab === 'runs' ? 'on' : ''} onClick={() => setTab('runs')}>Runs &amp; monitoring</button>
    </div>

    {tab === 'overview'
      ? (focused ? <SkuDetail sku={focused} d={d} onBack={() => setFocus(null)} /> : <Overview d={d} onFocus={openProduct} />)
      : <RunsView d={d} run={run} />}
  </div>
}
