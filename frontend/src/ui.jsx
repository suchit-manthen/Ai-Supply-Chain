export const fmt = n => Number(n).toLocaleString('en-US')
export const usd = n => '$' + fmt(Math.round(n))
export const short = d => new Date(d + 'T00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
const ICONS = {
  store: <>
    <path d="M4 10v10h16V10" />
    <path d="M3 10l2-6h14l2 6" />
    <path d="M3 10a3 3 0 0 0 6 0 3 3 0 0 0 6 0 3 3 0 0 0 6 0" />
    <path d="M9 20v-6h6v6" />
  </>,
  chart: <>
    <path d="M4 20V10" />
    <path d="M10 20V4" />
    <path d="M16 20v-7" />
    <path d="M22 20H2" />
  </>,
  sliders: <>
    <path d="M4 6h16" />
    <path d="M4 12h16" />
    <path d="M4 18h16" />
    <circle cx="9" cy="6" r="2" />
    <circle cx="15" cy="12" r="2" />
    <circle cx="7" cy="18" r="2" />
  </>,
  arrow: <>
    <path d="M5 12h14" />
    <path d="m13 6 6 6-6 6" />
  </>,
  refresh: <>
    <path d="M20 7v5h-5" />
    <path d="M20 12a8 8 0 1 0-2.3 6.7" />
  </>,
  logout: <>
    <path d="M10 17l5-5-5-5" />
    <path d="M15 12H3" />
    <path d="M15 4h4a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-4" />
  </>,
  database: <>
    <ellipse cx="12" cy="5" rx="8" ry="3" />
    <path d="M4 5v7c0 1.7 3.6 3 8 3s8-1.3 8-3V5" />
    <path d="M4 12v7c0 1.7 3.6 3 8 3s8-1.3 8-3v-7" />
  </>,
  plus: <>
    <path d="M12 5v14" />
    <path d="M5 12h14" />
  </>,
  search: <>
    <circle cx="11" cy="11" r="7" />
    <path d="m20 20-3.5-3.5" />
  </>,
  box: <>
    <path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Z" />
    <path d="m4 7.5 8 4.5 8-4.5" />
    <path d="M12 12v9" />
  </>,
  trendUp: <>
    <path d="m3 17 6-6 4 4 8-8" />
    <path d="M15 7h6v6" />
  </>,
  trendDown: <>
    <path d="m3 7 6 6 4-4 8 8" />
    <path d="M15 17h6v-6" />
  </>,
  alert: <>
    <path d="M12 3 2.5 20h19L12 3Z" />
    <path d="M12 9v5" />
    <path d="M12 17h.01" />
  </>,
  close: <>
    <path d="M6 6l12 12" />
    <path d="M18 6 6 18" />
  </>,
  trash: <>
    <path d="M4 7h16" />
    <path d="M9 7V5h6v2" />
    <path d="M6 7l1 13h10l1-13" />
    <path d="M10 11v5M14 11v5" />
  </>,
  info: <>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 11v5" />
    <path d="M12 8h.01" />
  </>,
  target: <>
    <circle cx="12" cy="12" r="8" />
    <circle cx="12" cy="12" r="4" />
    <circle cx="12" cy="12" r="1" />
  </>,
  package: <>
    <path d="M4 8h16v12H4z" />
    <path d="M3 4h18v4H3z" />
    <path d="M9 12h6" />
  </>,
  money: <>
    <rect x="3" y="6" width="18" height="12" rx="2" />
    <circle cx="12" cy="12" r="3" />
    <path d="M6 9h.01M18 15h.01" />
  </>,
  clock: <>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 7v5l3 2" />
  </>,
  filter: <>
    <path d="M3 5h18" />
    <path d="M6 12h12" />
    <path d="M10 19h4" />
  </>,
  upload: <>
    <path d="M12 15V4" />
    <path d="m7 9 5-5 5 5" />
    <path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" />
  </>,
  download: <>
    <path d="M12 4v11" />
    <path d="m7 11 5 5 5-5" />
    <path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" />
  </>,
  check: <>
    <path d="m5 12 5 5L20 7" />
  </>,
}

export function Icon({ name, size = 18, className = '' }) {
  return <svg className={className} width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{ICONS[name] || ICONS.chart}</svg>
}

export function BrandMark({ size = 38 }) {
  return <span className="brand-mark" style={{ width: size, height: size }} aria-hidden="true">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M5 19v-6M10 19V9M15 19v-4M20 19V5" />
      <path d="M3 19h18" />
    </svg>
  </span>
}
