// Coletor da AUVP Analítica: cole o conteúdo inteiro no javascript_tool do Claude in Chrome,
// numa aba já aberta (e logada) em https://analitica.auvp.com.br, e depois chame:
//   await window.__auvp.historico(['BBAS3','WEGE3','AAPL','BTLG11'])   // PREFERIDO: /api/balance, JSON anual
//   await window.__auvp.taxas()                                       // Selic, CDI, IPCA, IGP-M
//   await window.__auvp.buscar('BTLG11')                              // href, exchange, cotação, selo
//   await window.__auvp.proventos('BBAS3')                            // dividendos/JCP (data-com, pagamento)
//   await window.__auvp.porSelo('blue', 'fii', 2)                     // universo de candidatos por selo (JSON)
//   await window.__auvp.coletar([...])                                // fallback via RSC (~5 MB por ativo)
// Validado em 08/12/2026: historico de 4 ativos (ação BR, stock, FII) em ~10 s; taxas e porSelo em < 1 s.
// O javascript_tool trunca retornos longos (~1.000 caracteres): guarde em window.__x e leia em fatias,
// ex.: window.__x = await window.__auvp.historico([...]); JSON.stringify(window.__x).slice(0, 900)
// Usa a sessão do próprio navegador (credentials: 'include'), sem token manual e sem trocar a URL da aba.
//
// Como funciona (mapeado em 26/11/2026):
// - GET /api/search/unified?limit=5&q=<TICKER>: código, href da página, cotação {value,date,change},
//   rating (selo: blue=AZULIM, green=VIÁVEL, yellow=atenção; red provavelmente = inviável, ainda não confirmado).
// - GET <href> com o header RSC: 1 devolve o payload React Server Components (texto, ~5 MB), com o histórico de
//   todos os indicadores: {value, start_date, end_date, indicator:{key}}. Os cards da página são
//   calculados no cliente a partir disso; não existe um endpoint JSON só de indicadores.
// - Outros endpoints vistos: /api/quotes/<T>?period=1m (série de preços), /api/fii-summary/<T>
//   (resumo IA do relatório gerencial), /api/dividends?code&period&aggregate, /api/dres?asset&period&aggregate&dre&is_fund,
//   /api/index/IBOV/companies, /api/rentability/<T>?period=1y.

window.__auvp = window.__auvp || {};
window.__auvp.f = (window.__origFetch || window.fetch).bind(window); // bind: sem isso o fetch dá 'Illegal invocation'

window.__auvp.rsc = async function (path) {
  const t = await (await window.__auvp.f(path, { headers: { RSC: '1' }, credentials: 'include' })).text();
  const rows = {};
  for (const line of t.split('\n')) {
    const m = line.match(/^([0-9a-f]+):(.*)$/);
    if (!m || !/^[\[{"]/.test(m[2])) continue;
    try { rows[m[1]] = JSON.parse(m[2]); } catch (e) {}
  }
  const deref = (v) => (typeof v === 'string' && /^\$[0-9a-f]+$/.test(v) && rows[v.slice(1)] !== undefined) ? rows[v.slice(1)] : v;
  const recs = []; const seen = new Set();
  const walk = (o, d) => {
    if (!o || typeof o !== 'object' || d > 60 || seen.has(o)) return; seen.add(o);
    if (Array.isArray(o)) { for (const x of o) walk(deref(x), d + 1); return; }
    if ('value' in o && 'start_date' in o && 'end_date' in o) {
      const ind = deref(o.indicator);
      if (ind && ind.key) recs.push({ k: ind.key, v: o.value, s: o.start_date, e: o.end_date });
    }
    for (const key in o) walk(deref(o[key]), d + 1);
  };
  for (const id in rows) walk(rows[id], 0);
  return recs;
};

const __get = async (url) => (await window.__auvp.f(url, { credentials: 'include' })).json();
const __sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Selo: blue=AZULIM, green=VIÁVEL, yellow=REQUER ATENÇÃO, red=BOMBA, null=sem dados.
window.__auvp.SELO = { blue: 'AZULIM', green: 'VIAVEL', yellow: 'REQUER ATENCAO', red: 'BOMBA' };

window.__auvp.buscar = async function (q, types) {
  const u = '/api/search/unified?limit=10&q=' + encodeURIComponent(q) + (types ? '&types=' + types : '');
  const s = await __get(u);
  const items = (s.items || []).filter((i) => i.resourceType === 'asset' || !i.resourceType);
  const it = items.find((i) => i.code === q.toUpperCase()) || items[0];
  if (!it) return null;
  return { code: it.code, nome: it.name, tipo: it.productType || it.internalType, href: it.href,
    exchange: it.exchangeId, pais: it.countryId, setor: it.sectorName,
    cotacao: it.quote && it.quote.value, data: it.quote && it.quote.date && String(it.quote.date).slice(0, 10),
    var_dia: it.quote && it.quote.change, selo: window.__auvp.SELO[it.rating] || 'SEM DADOS' };
};

window.__auvp.KEYS_ACAO = ['p_l', 'p_vp', 'dividend_yield', 'roe', 'roic', 'divida_liquida_ebitda', 'margem_liquida',
  'cagr_receita_5_anos', 'cagr_lucro_liquido_5_anos', 'payout', 'indice_basileia', 'lpa', 'vpa', 'valor_mercado'];
window.__auvp.KEYS_FII = ['p_vp', 'dividend_yield', 'vpa', 'vacancia_fisica', 'vacancia_financeira',
  'alavancagem_financeira_pl', 'tx_adm', 'ffo_yield', 'valor_mercado'];

// Histórico anual (ano corrente = últimos 12 meses) de vários ativos via /api/balance.
// Retorna { TICKER: { info: <buscar()>, anos: { '2022': {p_l: 4.5, ...}, ... } } }
window.__auvp.historico = async function (tickers, keys, anos) {
  anos = anos || 5;
  const info = {};
  for (const t of tickers) { info[t] = await window.__auvp.buscar(t); await __sleep(300); }
  const ok = tickers.filter((t) => info[t]);
  const fii = (t) => /fii|fiagro|fi_infra/i.test(String(info[t].tipo));
  const out = {};
  for (const grupo of [ok.filter((t) => !fii(t)), ok.filter(fii)]) {
    if (!grupo.length) continue;
    const ks = keys || (fii(grupo[0]) ? window.__auvp.KEYS_FII : window.__auvp.KEYS_ACAO);
    const u = '/api/balance?codes=' + grupo.join(',') + '&exchanges=' + grupo.map((t) => info[t].exchange || 'BVMF').join(',') +
      '&indicators=' + ks.join(',') + '&period=' + anos + '&formatted=false&frequency=yearly';
    const r = await __get(u);
    for (const t of grupo) {
      const anosT = {};
      for (const [ano, vals] of Object.entries(r[t] || {})) {
        anosT[ano] = {};
        for (const [k, v] of Object.entries(vals || {})) anosT[ano][k] = (v === null || v === '---' || v === '') ? null : Number(v);
      }
      out[t] = { info: info[t], anos: anosT };
    }
    await __sleep(400);
  }
  for (const t of tickers) if (!info[t]) out[t] = { erro: 'nao encontrado' };
  return out;
};

window.__auvp.taxas = async () => __get('/api/rate/list-with-last-value');

window.__auvp.proventos = async function (code, exchange) {
  const r = await __get('/api/dividends?code=' + code + '&period=5Y&aggregate=ANUAL' + (exchange ? '&exchange=' + exchange : ''));
  return { porAno: r.data, ultimos: (r.dividends || []).slice(0, 12).map((d) => ({ tipo: d.type, valor: d.value,
    data_com: d.last_date_prior, pagamento: d.payment_date })) };
};

// Universo por selo, ordenado por valor de mercado: cor = blue|green|yellow|red; tipo = stock|fii.
// Atenção: 'stock' mistura ações estrangeiras (ex.: códigos japoneses); filtre BR pelo formato do ticker.
window.__auvp.porSelo = async function (cor, tipo, paginas, porPagina) {
  const out = [];
  for (let p = 1; p <= (paginas || 1); p++) {
    const r = await __get('/api/codes/ranked-by-rating?rating_type=' + cor + '&type=' + (tipo || 'stock') +
      '&limit=' + (porPagina || 50) + '&page=' + p);
    for (const d of r.data || []) out.push({ code: d.code, nome: d.company && d.company.trading_name, valor_mercado: d.max_value });
    if (!r.data || !r.data.length) break;
    await __sleep(300);
  }
  return out;
};

// Backtest oficial (mesma metodologia do Simulador de Rentabilidade).
window.__auvp.rentabilidade = async (t, anos, mensal, reinvestir, exchange) =>
  __get('/api/rentability/' + t + '?period=' + anos + '&monthly_investment=' + (mensal || 0) +
    '&reinvest_dividends=' + !!reinvestir + '&exchange=' + (exchange || 'BVMF'));

// ---- Fallback: payload RSC da página do ativo ----
window.__auvp.KEYS = ['p_l', 'p_vp', 'dividend_yield', 'roe', 'divida_liquida_ebitda', 'margem_liquida',
  'cagr_receita_5_anos', 'cagr_lucro_liquido_5_anos', 'payout', 'indice_basileia', 'graham',
  'vacancia_fisica', 'vacancia_financeira', 'alavancagem_financeira_pl', 'tx_adm'];

window.__auvp.coletar = async function (tickers, keys) {
  keys = keys || window.__auvp.KEYS;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const out = {};
  for (const tk of tickers) {
    try {
      const s = await (await window.__auvp.f('/api/search/unified?limit=5&q=' + encodeURIComponent(tk), { credentials: 'include' })).json();
      const it = (s.items || []).find((i) => i.code === tk && i.resourceType === 'asset') || (s.items || [])[0];
      if (!it) { out[tk] = { erro: 'nao encontrado' }; continue; }
      const recs = await window.__auvp.rsc(it.href);
      const by = {};
      for (const x of recs) if (keys.includes(x.k)) (by[x.k] = by[x.k] || []).push(x);
      const ind = {}; const roeHist = {};
      for (const k in by) {
        const arr = by[k].sort((a, b) => a.e.localeCompare(b.e));
        ind[k] = arr[arr.length - 1].v; // valor mais recente
        if (k === 'roe') for (const x of arr) { const y = x.s.slice(0, 4); if (y === x.e.slice(0, 4) && +y >= 2016) roeHist[y] = x.v; }
      }
      out[tk] = { tipo: it.productType, href: it.href, cotacao: it.quote && it.quote.value,
        data: it.quote && it.quote.date && it.quote.date.slice(0, 10), var_dia: it.quote && it.quote.change,
        selo: it.rating, ind, roeHist };
    } catch (e) { out[tk] = { erro: String(e).slice(0, 120) }; }
    await sleep(400); // gentileza com o servidor
  }
  return out;
};
'coletor AUVP pronto: historico, taxas, buscar, proventos, rentabilidade, coletar (fallback)';
