const copy = {
  en: {
    code: 'Source code', label: 'Fictional booking data',
    intro: 'Of the quotes we sent, how many turned into paid bookings?',
    period: 'Quote period', all: 'February–April 2025', feb: 'February 2025',
    mar: 'March 2025', apr: 'April 2025', cutoff: 'Observed through',
    stages: 'Booking stages', quoted: 'Quotes sent', booked: 'Bookings confirmed',
    paid: 'Bookings paid', conversion: 'Quote-to-payment conversion',
    denominator: 'Paid bookings as a share of quotes sent in the selected period.',
    channels: 'Performance by channel', channel: 'Channel', shortRate: 'Conversion',
    direct: 'Direct', partner: 'Partner', search: 'Search',
    method: 'The period groups quotes by the date they were sent. Confirmations and payments count through the cutoff, with one count per quote at each stage.',
    sql: 'Read the SQL query', loading: 'Loading results…', empty: 'No quotes in this period.',
    error: 'Could not load results. Reload the page or choose a different period.',
  },
  es: {
    code: 'Código fuente', label: 'Datos de reservas ficticios',
    intro: 'De las cotizaciones que enviamos, ¿cuántas terminaron en reservas pagadas?',
    period: 'Período de cotización', all: 'Febrero–abril de 2025', feb: 'Febrero de 2025',
    mar: 'Marzo de 2025', apr: 'Abril de 2025', cutoff: 'Seguimiento hasta el',
    stages: 'Etapas de reserva', quoted: 'Cotizaciones enviadas', booked: 'Reservas confirmadas',
    paid: 'Reservas pagadas', conversion: 'Conversión de cotización a pago',
    denominator: 'Reservas pagadas como proporción de las cotizaciones enviadas en el período.',
    channels: 'Resultados por canal', channel: 'Canal', shortRate: 'Conversión',
    direct: 'Directo', partner: 'Aliados', search: 'Búsqueda',
    method: 'El período agrupa las cotizaciones por fecha de envío. Se cuentan las confirmaciones y los pagos hasta la fecha de corte, una vez por cotización en cada etapa.',
    sql: 'Leer la consulta SQL', loading: 'Cargando resultados…', empty: 'No hay cotizaciones en este período.',
    error: 'No se pudieron cargar los resultados. Recarga la página o elige otro período.',
  },
};

const byId = (id) => document.getElementById(id);
const selector = byId('period');
const button = byId('language');
const status = byId('status');
const results = byId('results');
const stages = ['quoted', 'booked', 'paid'];
let language = new URLSearchParams(location.search).get('lang') === 'es' ? 'es' : 'en';
let report;
let state = 'loading';
let currentRequest;

function render() {
  const labels = copy[language];
  document.documentElement.lang = language;
  button.lang = language === 'en' ? 'es' : 'en';
  button.textContent = language === 'en' ? 'Español' : 'English';
  for (const element of document.querySelectorAll('[data-copy]')) {
    element.textContent = labels[element.dataset.copy];
  }
  results.hidden = !report;
  status.hidden = state === 'ready';
  status.textContent = labels[state] ?? '';
  byId('cutoff').textContent = '';
  if (!report) return;

  const locale = language === 'es' ? 'es-CO' : 'en-US';
  const count = new Intl.NumberFormat(locale);
  const percentage = new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 1 });
  const date = new Intl.DateTimeFormat(locale, { dateStyle: 'medium', timeZone: 'UTC' });
  const rate = (value) => value === null ? '—' : percentage.format(value / 100);
  const { totals, channels, as_of: cutoff } = report;
  byId('cutoff').textContent = `${labels.cutoff} ${date.format(new Date(`${cutoff}T00:00:00Z`))}`;
  byId('rate').textContent = rate(totals.conversion_pct);
  for (const stage of stages) {
    byId(`${stage}-count`).textContent = count.format(totals[stage]);
    byId(`${stage}-bar`).style.width = `${totals.quoted ? totals[stage] * 100 / totals.quoted : 0}%`;
  }

  const body = byId('channels-body');
  body.replaceChildren();
  for (const channel of channels) {
    const row = body.insertRow();
    const heading = document.createElement('th');
    heading.scope = 'row';
    heading.textContent = labels[channel.channel] ?? channel.channel;
    row.append(heading);
    for (const stage of stages) row.insertCell().textContent = count.format(channel[stage]);
    row.insertCell().textContent = rate(channel.conversion_pct);
  }
}

async function loadPeriod() {
  currentRequest?.abort();
  const request = new AbortController();
  currentRequest = request;
  report = undefined;
  state = 'loading';
  render();
  try {
    const response = await fetch(`./data/${selector.value}.json`, { signal: request.signal });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (request.signal.aborted) return;
    report = data;
    state = report.totals.quoted ? 'ready' : 'empty';
  } catch (error) {
    if (request.signal.aborted) return;
    state = 'error';
  }
  render();
}

selector.addEventListener('change', loadPeriod);
button.addEventListener('click', () => {
  language = language === 'en' ? 'es' : 'en';
  const url = new URL(location.href);
  if (language === 'es') url.searchParams.set('lang', 'es');
  else url.searchParams.delete('lang');
  history.replaceState(null, '', url);
  render();
});

loadPeriod();
