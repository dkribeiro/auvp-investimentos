# AUVP Analítica — mapeamento completo

> Mapeado em 08/12/2026 via Claude in Chrome, usuário logado (plano com acesso completo), somente leitura.
> Base: https://analitica.auvp.com.br/ — app Next.js (App Router, RSC), i18n PT / EN (`/en`) / 简体中文 (`/zh-CN`).

## Sumário

- 1. Visão geral
  - 1.1 Cabeçalho (todas as páginas)
  - 1.2 Padrões de rota por tipo de ativo
  - 1.3 Home (`/`)
  - 1.4 Busca global (lupa do cabeçalho ou campo da home)
- 2. Página de ação brasileira (`/acoes/<TICKER>`) — exemplos BBAS3 (banco) e WEGE3 (industrial)
  - 2.1 Seção "Ativo" (resumo)
  - 2.2 Cotação
  - 2.3 Indicadores
  - 2.4 Preço Justo — Fórmula de Graham (seção Indicadores)
  - 2.5 Viabilidade — "Classificação de Viabilidade" (metodologia do Selo)
  - 2.6 Contábil
  - 2.7 Dividendos
  - 2.8 Sobre ("Tudo sobre <T>")
  - 2.9 Vídeo e Comunidade
  - 2.10 Visão simplificada (`/acoes/<T>/simplificada`)
- 3. Página de stock EUA (`/stocks/<T>?exchange=NAS|NYS`) — exemplos AAPL (NASDAQ) e KO (NYSE)
- 4. Renda Fixa
  - 4.1 Lista (`/renda-fixa`) — menu Outros → Renda Fixa
  - 4.2 Título (`/renda-fixa/<id>`) — ex. Tesouro IPCA+ com Juros Semestrais (NTN-B) 2060 (`/renda-fixa/117`)
- 5. FIIs
  - 5.1 Lista "Todos os Fundos Imobiliários" (`/fiis`) — menu FIIs → Todos os FIIs
  - 5.2 Página do FII (`/fiis/<T>`) — ex. BTLG11
- 6. FIAGROs (`/fiiagros`, `/fiiagros/<T>`) — ex. BTAG11
- 7. REITs (`/reits`, `/reits/<T>`) — ex. O (Realty Income)
- 8. ETFs (`/etfs/<T>`) — ex. IVVB11, BOVA11 (B3) e VOO (EUA)
- 9. Índices e taxas
  - 9.1 Lista (`/indices`) — menu Outros → Índices
  - 9.2 Página de índice (`/indices/<CODIGO>`) — ex. IBOV
- 10. Rankings
  - 10.1 Hub (`/rankings` → redireciona para `/rankings/acoes`)
  - 10.2 Página de ranking (`/rankings/<tipo>/<slug>`) — ex. Maiores dividend yield (ações)
  - 10.3 Ranking de viabilidade (`/rankings/viabilidade?classification=<cor>&type=stock|fii`)
- 11. Busca Avançada (screener) — `/busca-avancada?type=stock|fii`
- 12. Comparador de ativos (`/acoes/comparar`, `/stocks/comparar`, `/fiis/comparar`, `/etfs/comparar`)
- 13. Simulador de Rentabilidade (`/simulador-de-rentabilidade`)
- 14. Chat IA (`/chat-ia`) — feature flag `chat-ai`
- 15. Notícias (`/noticias`)
- 16. Área do usuário (menu do avatar)
  - 16.1 Favoritos (`/favoritos`) — watchlist
  - 16.2 Alertas (`/alertas`)
  - 16.3 Meu perfil (`/perfil`)
  - 16.4 Assinaturas (`/assinaturas` — "Meu acesso")
  - 16.5 Suporte (`/suporte`)
- 17. Listas por tipo, dividendos, resultados e conteúdo
- 18. Ferramentas de ETF e páginas analíticas
- 19. Calculadoras (`/calculadoras/*`)
  - 19.1 (complemento da seção 16) Criar alerta (sino no cabeçalho do ativo) — não executado
  - 19.2 (complemento da seção 16) Favoritar (coração no cabeçalho do ativo)
- 20. Endpoints / API observados (todos GET, sessão por cookie, `credentials:'include'`)
- 21. Pegadinhas de automação
- 22. Ideias para a skill
- 23. Lacunas

## 1. Visão geral

**Propósito**: plataforma de análise fundamentalista da AUVP (Raul Sena). Cobre ações BR (B3), stocks EUA, ações internacionais de outros 16 países, FIIs, FIAGROs, REITs, ETFs (BR e EUA), Renda Fixa (CDB/LCI/LCA/CRI/CRA/debêntures, Tesouro), índices; mais rankings, screener ("Busca Avançada"), comparadores, simulador de rentabilidade, calculadoras financeiras, agendas (dividendos, resultados), previsão de dividendos, notícias, vídeos/análises de resultados, carteiras recomendadas e um chat com IA. O diferencial "AUVP" é o **Selo/Classificação de Viabilidade** (AZULIM / VIÁVEL / atenção etc.).

**Como se chega**: minha.auvp.com.br → card/atalho "AUVP Analítica" (também no "Menu de aplicativos" do topo de qualquer app AUVP) → abre analitica.auvp.com.br já logado (SSO por cookie). Sessão: logout em `/api/auth/signout?redirect=...` (NextAuth).

### 1.1 Cabeçalho (todas as páginas)

Da esquerda para a direita: logo (→ `/`), menus dropdown **Ações**, **FIIs**, **Internacional**, **Ferramentas**, link **Chat IA** (`/chat-ia`), link **Notícias** (`/noticias`), dropdown **Outros**, botão **Pesquisar** (lupa, abre busca global), sino (notificações/alertas), **PT** (idioma: PT/English/简体中文), **Alternar tema** (claro/escuro), **Menu de aplicativos** (grade; links para outros apps AUVP), avatar (**Menu de perfil**). Em telas estreitas aparece "Abrir menu" (hambúrguer). Botão flutuante de chat no canto inferior direito.

Os dropdowns são componentes Radix: abrem por clique (toggle). Clicar no mesmo botão fecha; clicar em outro com um aberto às vezes apenas fecha o atual. Seletor útil: `header button` com texto exato; conteúdo aberto em `[data-state=open]` (DIV). Via JS, disparar `pointerdown`+`click` funciona.

**Menu Ações**
- EXPLORAR AÇÕES: Todas as Ações (`/acoes`) · Empresas sem Prejuízo (`/rankings/acoes/sem_prejuizo`) · Rankings (`/rankings/acoes`) · Small Caps (`/small-caps`)
- FERRAMENTAS: Comparador "Compare até 5 ativos" (`/acoes/comparar`) · Simulador (`/simulador-de-rentabilidade`) · Busca Avançada (`/busca-avancada?type=stock`)
- DIVIDENDOS: Previsão de Dividendos (`/acoes/previsao-de-dividendos`) · Agenda de Dividendos (`/acoes/agenda-de-dividendos`)

**Menu FIIs**
- Todos os FIIs (`/fiis`) · Todos os FIAGROs (`/fiiagros`) · Rankings "Top FIIs por critério" (`/rankings/fiis`) · Comparador (`/fiis/comparar`) · Simulador (`/simulador-de-rentabilidade`) · Busca Avançada (`/busca-avancada`, tipo FII) · Agenda de Dividendos (`/fiis/agenda-de-dividendos`)

**Menu Internacional**
- Países (ações locais): Alemanha, Argentina, Bélgica, Canadá, Chile, China, Colômbia, França, Hong Kong, Irlanda, Japão, México, Noruega, Países Baixos (`/internacional/holanda`), Portugal, Reino Unido → `/internacional/<pais-slug>`
- EUA: Todas as Ações "Stocks do mercado americano" (`/stocks`) · REITs (`/reits`) · ETFs (`/etfs`) · Small Caps (`/small-caps`) · Empresas sem Prejuízo (`/rankings/stocks/sem_prejuizo`) · Rankings (`/rankings/stocks`)
- Ferramentas: Comparador (`/stocks/comparar`) · Comparador de ETFs Internacionais (`/etfs/comparar`) · Simulador · Busca Avançada · Agenda de Dividendos (`/stocks/agenda-de-dividendos`) · Localizador de ETFs (`/etfs/by-asset`) · Sobreposição de ETFs (`/sobreposicao-de-etfs`)

**Menu Ferramentas**
- Busca Avançada (`/busca-avancada`) · Simulador (`/simulador-de-rentabilidade`) · Comparador (`/stocks/comparar`) · Rankings (`/rankings`) · Agenda de Resultados (`/agenda-de-resultados`) · Localizador de ETFs (`/etfs/by-asset`) · Sobreposição de ETFs (`/sobreposicao-de-etfs`)
- Calculadoras: Juros Simples (`/calculadoras/juros-simples`) · Juros Compostos (`/calculadoras/juros-compostos`) · Reserva de Emergência (`/calculadoras/reserva-emergencia`) · Aposentadoria (`/calculadoras/simulador-aposentadoria`) · Simulador de Poupança (`/calculadoras/simulador-poupanca-selic`) · Alugar vs Financiar (`/calculadoras/alugar-vs-financiar`) · Primeiro Milhão (`/calculadoras/primeiro-milhao`) · Comparador de Renda Fixa (`/calculadoras/comparador-de-renda-fixa`) · Calculadora de Preço Justo (`/calculadoras/calculadora-de-preco-justo`). Índice geral: `/calculadoras`.

**Menu Outros**
- Vídeos (`/videos`) · Carteiras Recomendadas (`/carteiras-recomendadas`) · ETFs (`/etfs`) · Localizador de ETFs · Sobreposição de ETFs · Rankings de ETFs (`/rankings/etfs`) · Renda Fixa "CDBs, LCIs, CRIs, etc" (`/renda-fixa`) · Comparador de Renda Fixa · Histórico de Taxas do Tesouro (`/historico-taxas-tesouro`) · Índices (`/indices`) · Histórico P/L Bovespa (`/acoes/historico-pl-bovespa`) · Participação dos Bancos no PIB: Brasil vs EUA (`/acoes/bancos-participacao-pib`) · Histórico P/L S&P 500 (`/stocks/historico-pl-snp`) · Índices de Basileia e Imobilização (`/acoes/indice-basileia-e-imobilizacao`)
- Destaques: ETFs da casa AREA11, AUVP11, AUPO11 (`/etfs/<T>`)

**Menu de perfil** (avatar): MEU PERFIL (`/perfil`) · FAVORITOS (`/favoritos`) · TRANSPARÊNCIA (https://transparencia-analitica.auvp.com.br, site externo) · ALERTAS (`/alertas`) · ASSINATURAS (`/assinaturas`) · SUPORTE (`/suporte`) · SAIR.

**Rodapé**: Todas as ações, Todos os FIIs, Rankings, CDI, Ibovespa, Planos (`/assinar`), Suporte, Transparência, links AUVP Capital / AUVP Escola, Termos de uso e Política de privacidade (PDFs em cdn.asupernova.com.br), Fale conosco (sard.ink), Compliance, idiomas `/en` e `/zh-CN`, "Preferências de cookies".

### 1.2 Padrões de rota por tipo de ativo

| Tipo | Rota da página | Observação |
|---|---|---|
| Ação BR | `/acoes/<TICKER>` | rankings usam também `/ativos/<TICKER>` (redireciona) |
| Stock EUA | `/stocks/<TICKER>` (`?exchange=NAS|NYS`) | |
| Ação internacional | `/ativos/<CODIGO>` (ex.: `/ativos/8306` Mitsubishi UFJ) | lista por país em `/internacional/<pais>` |
| FII | `/fiis/<TICKER>` | |
| FIAGRO | `/fiiagros/<TICKER>` | lista `/fiiagros` |
| REIT | `/reits/<TICKER>` | |
| ETF | `/etfs/<TICKER>` | BR e EUA |
| Renda fixa | `/renda-fixa/<id numérico>` | ex.: `/renda-fixa/19284192` |
| Índice | `/indices/<CODIGO>` | `IBOV`, `cdi`, `ifix`... lista `/indices` |
| Setor/segmento | `/stocks/setores/<setor>/sub-setores/<sub>/segmentos/<seg>` | também para BR |

### 1.3 Home (`/`)

Seções, de cima para baixo:
- **Hero** "Explore todas as ferramentas da plataforma" com 4 atalhos: Simular ativos (`/simulador-de-rentabilidade`), Rankings (`/rankings/acoes`), Busca Avançada (`/busca-avancada`), Comparar Ativos (`/acoes/comparar`).
- **Campo "Pesquisar ativo"** (abre o mesmo diálogo de busca global do cabeçalho), chips de **Últimos acessos** (histórico do usuário, vem de `/api/views`) e link "Busca avançada".
- **Ações mais procuradas** (carrossel de 8 logos com link `/acoes/<T>`).
- **Rankings** (mini-ranking): seletor *Ranking* = Dividend Yield | Valor de Mercado | Receita Líquida | Margem Líquida | Sem Prejuízo; seletor *Tipo de ativo* = Ações | Stocks | FIIs | ETFs. Mostra top 3 (posição, ticker, nome, valor do critério, cotação). Links "Ver todos os rankings" (`/rankings`) e "Ver ranking completo" (`/rankings/acoes/dividend_yield`).
- **Principais ferramentas**: Simulador, Comparador de ativos, Rankings, Busca avançada, Calculadoras, Agenda de dividendos, Previsão de dividendos, Agenda de resultados.
- **Últimas análises** (vídeos "ANÁLISE DE RESULTADOS 3T26 - <EMPRESA>", duração, data) → "Ver todos" (`/videos`).
- **Mercado americano**: Stocks mais acessadas (NVDA, AAPL, JPM...) e REITs mais acessados (PLD, O, AAT, AMT...), com cotação em US$.
- **Card de índice** (ex.: NASDAQ 100 em R$ e variação 12m) → "Ver todos os índices" (`/indices`).
- **Segmentos em destaque** → páginas de segmento.
- **Fundos imobiliários mais acessados** (carrossel).
- **Classificação de viabilidade** (abas Ações | FIIs, com tooltip) — lista ativos com selo → "Ver todas" (`/rankings/viabilidade`).
- **Agenda de dividendos da semana** (DOM–SAB, abas *Data Com* / *Pagamento*; por dia mostra 2 eventos (ticker, tipo DIVIDENDO/JCP, valor por cota) + "+N eventos") → "Ver próximas semanas".
- **Renda fixa** (cards de títulos: emissor, tipo DEBÊNTURES, "ISENTO DE IR", investimento mínimo, taxa ex. "IPCA+ 6.81%", vencimento, liquidez, perfil do investidor) → "Ver todos os ativos" (`/renda-fixa`).
- **Índices** (CDI 12.28%, IBOVESPA pontos, IFIX pontos; abas IBOV/CDI/IPCA/IFIX com gráfico).

### 1.4 Busca global (lupa do cabeçalho ou campo da home)

Diálogo "Comandos" (cmdk). Campo de texto com busca incremental (debounce) → `GET /api/search/unified?limit=10&q=<texto>`. Painel "Filtrar resultados" com dois multi-selects:
- **Tipos**: ETFs, FIAGROs, FIIs, FI-Infra, Índices, Páginas, Taxas, REITs, Ações (cada um com campo "Buscar...").
- **Países**: Argentina, Belgium, Brazil, Canada, Chile, China, Colombia, France, Germany, Hong Kong, Ireland, Japan, Mexico, Netherlands, Norway, Portugal, United Kingdom, USA...
Cada resultado: logo, "TICKER - NOME", bandeira do país, badge do selo de viabilidade (classificação) e badge do tipo (Ação/ETF/FII...). Botão "Ver todos os resultados" e "Fechar". **Enter não abre o 1º resultado** — é preciso clicar no item.

## 2. Página de ação brasileira (`/acoes/<TICKER>`) — exemplos BBAS3 (banco) e WEGE3 (industrial)

Página única e longa (não há rotas por aba). A **barra de abas** (fica fixa no topo ao rolar) apenas rola até a seção: **Ativo · Cotação · Indicadores · Viabilidade · Contábil · Dividendos · Sobre · Vídeo · Comunidade**. Botão **Personalizar** (engrenagem) abre o diálogo "Personalizar Navegação": lista as 9 seções com toggle on/off e alça de arrastar para reordenar (Ativo e Comunidade fixos/cadeado); botões Restaurar Padrão / Cancelar / Salvar (não salvo — preferência gravada no servidor).

**Cabeçalho do ativo**: logo, país (BRASIL), ticker, setor (link), cotação e seta de variação, botões **Comparar** (leva ao comparador com o ativo) e **Simular** (simulador com o ativo), **coração** (favoritar → escolher lista de favoritos; não executado) e **sino** (criar alerta; não executado). Breadcrumb Início > Ações > TICKER. Link **Visão simplificada** (ver 2.10).

### 2.1 Seção "Ativo" (resumo)
Três cards, cada um com "Ver mais" (rola até a seção completa):
- **Dados da Empresa**: CNPJ, Valor de Mercado, Quantidade de Ações (ⓘ mostra total e total por tipo ON/PN), Segmento de Listagem (NOVO MERCADO, N1, N2...), Data de IPO.
- **Indicadores Chave**: P/L, P/VP, DY, Tag Along, Free float (ⓘ = % negociado livremente, por classe).
- **Selo de Viabilidade**: nome do selo (ex.: AZULIM) + frase ("Empresa considerada confiável: Todos os critérios são viáveis.") + ícone.

**Resumo do Último Resultado** (feature flag `stock-summary-ai`): seletor de período (combobox, ex. "3T 2026", 24 períodos para WEGE3), botão **Release** (abre o documento na CVM/RAD), texto gerado por IA com seções Visão geral do período, Receita e desempenho operacional, Custos e eficiência, Lucro e margens, Estrutura de capital, Fluxo de caixa, Pontos positivos, Pontos de atenção, Resumo. Aviso "Esse texto foi gerado com o auxílio de inteligência artificial." Botão "Ver Mais" expande. Fonte: `GET /api/summaries/<T>`.

### 2.2 Cotação
Cotação atual, variação R$ e % do período, gráfico de linha com abas de período **7D · 1M · 6M · 1A · 5A · 10A · 15A · Máx** (`role=tab`, aria-label "Período de 7D" etc.). Botão "Histórico de cotação de <T>". Fonte: `GET /api/quotes/<T>?period=1m|...`.

### 2.3 Indicadores
Dois modos (botões no topo da seção): **INDICADORES** (cards atuais) e **HISTÓRICO DE INDICADORES** (tabela por ano). "Recolher tudo"/"Expandir tudo". Cada indicador tem um ⓘ ("Abrir descrição") com definição e fórmula.

Grupos e indicadores (empresa não-financeira, ex. WEGE3):
- **Valuation**: Dividend Yield, P/L, P/VP, LPA, VPA, EV/EBITDA, EV/EBIT, P/EBITDA, P/EBIT, P/Receita (PSR), P/FCO, P/FCL, EV/Receita Líquida, EV/FCO, EV/FCL, Earnings Yield, Enterprise Value, Valor de Mercado.
- **Endividamento**: Dív. Líq./EBITDA, Dív. Líquida/PL, Dívida Líquida, Liq. Corrente, PL/Ativos, Passivos/Ativos, Liq. Seca, Liq. Imediata (os quatro últimos com o ano de referência, ex. "0.41(2025)").
- **Eficiência**: Margem Bruta, Margem EBITDA, Margem EBIT, Margem Líquida.
- **Rentabilidade**: ROE, ROIC, ROA, Payout, Giro do Ativo.
- **Crescimento**: CAGR Receita (5A), CAGR EBITDA (5A), CAGR EBIT (5A), CAGR Lucro Lq. (5A).

Banco (ex. BBAS3) mostra conjunto reduzido: DY, P/L, P/VP, LPA, VPA, PSR, Earnings Yield, Valor de Mercado; **Índice de Basileia**, Liq. Corrente; Margem Líquida; ROE, ROA, Payout; CAGR Receita e Lucro (5A). E um bloco extra **Índices de Basileia e Imobilização** (dois gauges 0–100 com faixa e texto explicativo; fonte Banco Central):
- Basileia: **Bom >14% · Atenção 11–14% · Péssimo <11%** (mínimo BC 11%).
- Imobilização: **Bom <30% · Atenção 30–50% · Péssimo >50%** (máximo BC 50%).

**Definições (texto dos ⓘ, resumido; todas "últimos 12 meses" quando aplicável)**
| Indicador | Fórmula exibida |
|---|---|
| Dividend Yield | (dividendos por ação 12m / preço atual) × 100 |
| P/L | preço / LPA 12m ("anos para recuperar via lucro") |
| P/VP | preço / VPA |
| LPA | lucro líquido / nº ações |
| VPA | patrimônio líquido / nº ações |
| P/Receita (PSR) | valor de mercado / receita líquida 12m |
| Earnings Yield | (LPA / preço) × 100 — inverso do P/L |
| Valor de Mercado | preço × nº total de ações |
| Enterprise Value | valor de mercado + dívida total − caixa |
| EV/EBITDA, EV/EBIT, EV/Receita, EV/FCO, EV/FCL | (valor de mercado + dívida líquida) / métrica 12m |
| P/EBITDA, P/EBIT, P/FCO, P/FCL | preço / métrica por ação 12m |
| Dívida Líquida | dívida total − caixa e equivalentes |
| Dív. Líq./EBITDA | (dívida total − caixa) / EBITDA 12m ("anos para quitar") |
| Dív. Líq./PL | (dívida total − caixa) / PL (>1 = deve mais do que o PL) |
| PL/Ativos | (PL / ativo total) × 100 |
| Passivos/Ativos | (passivo total / ativo total) × 100 |
| Liquidez Corrente | ativo circulante / passivo circulante |
| Liquidez Seca | (AC − estoques) / PC |
| Liquidez Imediata | disponibilidades / PC |
| Margens Bruta/EBITDA/EBIT/Líquida | (métrica / receita líquida) × 100 |
| ROE | (lucro líquido / PL) × 100 |
| ROA | (lucro líquido / ativo total médio) × 100 |
| ROIC | (NOPLAT / capital investido) × 100 |
| Payout | (dividendos totais / lucro líquido) × 100 |
| Giro do Ativo | receita líquida / ativo total médio |
| Índice de Basileia | (patrimônio de referência / ativos ponderados pelo risco) × 100 |
| Liq. Média Diária | volume médio diário dos últimos 30 dias |

### 2.4 Preço Justo — Fórmula de Graham (seção Indicadores)
Régua de 5 faixas **Muito Caro · Caro · Próximo · Justo · Muito Barato** + frase ("A ação está muito barata em relação ao preço justo pela fórmula de Graham."), **Preço Atual**, **Preço Justo**, **Upside Graham** (%). Acordeões "O que é a Fórmula de Graham?" e "Como funciona o cálculo?" + link "Ver ranking de Ações mais baratas - Fórmula de Graham" (`/rankings/acoes/upside_graham`). ⓘ: fórmula do livro *O Investidor Inteligente*; adequada para lucros constantes e PL relevante; não indicada para tecnologia/empresas com prejuízos ou baixo fluxo de caixa. Conferido: BBAS3 LPA 2,14 × VPA 32,47 → √(22,5 × LPA × VPA) ≈ R$ 39,5 vs. R$ 40,78 exibido (diferença de arredondamento do LPA/VPA) — ou seja, é o **√(22,5·LPA·VPA)** clássico.
**Empresa "esticada"** (ex. WEGE3, P/L 33, P/VP 10): a página NÃO mostra preço/upside, só "Empresa esticada e acima dos preços indicados por Graham" com ⓘ explicando que múltiplos elevados distorcem o cálculo. (A Visão simplificada ainda mostra o número, ex. WEGE3 Graham 11,95.)

### 2.5 Viabilidade — "Classificação de Viabilidade" (metodologia do Selo)
Card com o selo geral + frase, botão **Entenda os selos** (abre a legenda) e 4 critérios, cada um com ícone de status, ⓘ e botão de gráfico (ex. "Gráfico de Lucros consistentes" abre modal com barras de lucro líquido dos últimos 10 anos, alternável barra/linha, anos com prejuízo destacados; "Gráfico de Dívida líquida / EBITDA" idem para 5 anos).

**Selos (legenda oficial "SELOS DE VIABILIDADE")**
| Selo | Significado | Cor no `rating` da API |
|---|---|---|
| **Azulim** | Empresa considerada confiável — todos os critérios viáveis | `blue` |
| **Viável** | É viável para estudo | `green` |
| **Requer atenção** | Pode ser viável para estudo, com ressalvas | `yellow` |
| **Bomba** | Não é considerada viável para estudo | `red` (a confirmar) |
| **Sem dados** | Sem dados | `null`/cinza |
| **A seu critério** | "A AUVP não considera Fundos de Papel viáveis. Mas os dados estão disponíveis para sua análise." (FIIs de papel) | — |

**Critérios para ações** (texto dos ⓘ):
1. **Lucros consistentes** — Viável: lucro nos últimos 10 anos. Requer atenção: lucro em ≥8 dos últimos 10 anos, *ou* lucro em todos os anos se o IPO foi há 5–9 anos. Bomba: lucros inconsistentes ou IPO recente (<5 anos).
2. **Dívida líquida/EBITDA** — Viável: até 2 nos últimos 5 anos. Requer atenção: até 3 nos últimos 5 anos. Bomba: >3 nos últimos 5 anos ou IPO há <5 anos. (Para bancos este critério não aparece / não se aplica.)
3. **Tag Along** — Viável: 100% (e 80% — "Em bancos tradicionais, o Tag Along de 80% é considerado viável"). Bomba: <80%.
4. **Segmento** — classificação qualitativa do segmento: **Perene** (Viável) vs. não perene; mostra o nome do segmento (ex. "Bancos", "Motores, Compressores e Outros") e um ⓘ com justificativa textual específica do segmento (ex. bancos: barreiras regulatórias, poder de preço, receitas diversificadas...; WEG: barreiras tecnológicas, propriedade intelectual, receitas recorrentes de peças...).
Regra observada: **Azulim = todos os critérios "Viável"**. Um critério "Requer atenção" rebaixa para Viável/Requer atenção; um "Bomba" torna o ativo Bomba (inferido pelos textos; ver ranking de viabilidade na seção 10 para exemplos).

### 2.6 Contábil
- **Gráfico de ativos e passivos** (5 anos | 10 anos | Máx): Ativo/Passivo total, Patr. Líq. Cons., Ativo Circ., Ativo Não Circ., Passivo Circ., Passivo Não Circ. (legenda clicável liga/desliga séries).
- **Dados Balanço Patrimonial** (link "Entenda nossos dados" → transparencia-analitica.auvp.com.br): 5/10/Máx, combobox **Formato dos valores** = *Valores simples* | *Valores detalhados*, Expandir tudo | Recolher tudo; linhas Ativo total, Ativo circulante (expansível: caixa, aplicações, contas a receber, estoque...), Ativo não circulante, Passivo total, Passivo circulante, Passivo não circulante, Patrimônio líquido consolidado; colunas por ano.
- **Histórico de Lucro e Receita** (combobox Anual | Trimestral; 5/10/Máx): barras Receita Líquida × Lucro Líquido.
- **Dados Demonstrativos de Resultados** (DRE): colunas ÚLT. 12M + anos; linhas Receita líquida, Custos, Lucro bruto, Despesas/Receitas operacionais, EBITDA, Depreciação/Amortização, EBIT, Impostos, Lucro líquido — cada linha com ⓘ "Descrição de X" e botão "Abrir gráfico de X".
- **Fluxo de Caixa**: Caixa líquido atividades operacionais, Caixa gerado nas operações, Caixa líquido investimento, Caixa líquido financiamento, Variação cambial s/ caixa, Aumento/Redução de caixa, Saldo inicial, Saldo final, **Fluxo de Caixa Livre**.
- **Só bancos**: Carteira de Crédito por Indexador (Prefixado, CDI, TR/TBF, Exterior, SELIC, TLP, TJLP, IGPM, IPCA, Libor...), Carteira de Crédito PF x PJ (%), Carteira de Crédito por Região Geográfica (Centro-Oeste, Nordeste, Norte, Sudeste, Sul, Exterior) — Anual/Trimestral, 5/10/Máx; fonte `/api/credit-portfolio?companyId&report=indexador|pf_pj|region&period=5Y&aggregate=ANUAL`.
- **Balanço / Comparativo** (abas): tabela ano a ano do ativo e de pares (Comparativo) com colunas configuráveis. Controles: **Filtrar Indicadores** (diálogo "Editar Indicadores" com abas *Dados de Balanço* — grupos Balanço Patrimonial [Ativo total, Passivo total, PL consolidado, PL de não controladores, Capital social, Dívida bruta, Caixa e equivalentes, AC, PC, PNC, ANC, Realizável LP, Aplicações financeiras, Contas a receber, Estoque, Investimentos, Imobilizado, Intangível, Obrigações por securitização, Direitos reais sobre imóveis], Demonstrativo de Resultado [Receita líquida, Custos, Lucro bruto, Despesas/Receitas operacionais, D&A, EBIT, Impostos, Lucro líquido, Equivalência patrimonial, Taxa de administração paga, Participação de não controladores, EBITDA, Dívida líquida, P/EBITDA], Fluxo de Caixa [operacional, investimento, financiamento, gerado nas operações, variações nos ativos e passivos, juros pagos, aquisição/venda/alienação de imobilizado, variação cambial, aumento/redução, saldos], Indicadores Imobiliários [Área locável total, Área vaga total, Receita de ativos imobiliários, Receita potencial, Receita por área] — e *Indicadores* — valuation, endividamento, eficiência, rentabilidade, crescimento), período (combobox 5 anos...), **Template** (gaveta "Criar Template": abas Meus | Favoritos | Comunidade; "Template Padrão" do Sistema; templates públicos de outros usuários com botão Selecionar e coração; "Criar Template" abre formulário Nome, Descrição, toggle "Deixar público?", colunas escolhidas por Dados de Balanço/Indicadores com busca, botões Salvar/Voltar — não executado), Formato dos valores. Fonte: `/api/balance` e `/api/column-templates?type=balance-stock`.

### 2.7 Dividendos
- **Histórico de dividendos** (Anual/Trimestral; 5/10/Máx; barras R$ por ação + linha DY %; inclui "Últ. 12M").
- **Último Dividendo** (R$) e **DY Últ. Dividendo**; botão "Quero ser avisado dos próximos pagamentos" (cria alerta — não executado).
- Tabela **TIPO · DATA COM · PAGAMENTO · VALOR** (DIVIDENDO, JCP, RENDIMENTO; valor clicável abre detalhe).
- **Previsão de dividendos**: calendário JAN–DEZ com meses prováveis de pagamento → "Ver previsão de dividendos de outras ações".
- **Preço Justo — Fórmula de Bazin**: mesma régua de 5 faixas, Preço Atual, Preço Justo, **Upside Bazin**. Regra: DY mínimo desejado de **6% a.a.**, usando a **média dos dividendos dos últimos 5 anos** (ou todo o período se <5 anos de bolsa): preço teto = média dividendos / 0,06. Link ranking `/rankings/acoes/upside_bazin`.

### 2.8 Sobre ("Tudo sobre <T>")
Setor, Subsetor, Segmento, CNPJ, Liquidez Média Diária, Quantidade de ações, Data IPO, Segmento de listagem, **Reputação no Reclame Aqui** (nota /10 + "Bom" + link "Visualizar página"), **Participação no IBOV** (%), texto "Sobre a empresa". Depois:
- **Receitas / Países** (abas; donut do ano selecionado via combobox + tabela "Receitas e Países" por segmento de negócio e por país, 5/10/Máx, formato simples/detalhado).
- **Quadro de Composição Acionária** (Nome, ON, PN, TOTAL) — `/api/share-holders?ticker=`.
- **Comunicados e Informes** (filtro de intervalo de datas, padrão 12 meses; Data, Título; cada item com Baixar/Visualizar na CVM RAD; paginação "1 de 22") — `/api/documents?code&page&from&to`.
- **Desdobramento/Grupamento** (Evento, Data do anúncio, Data Com, Fator) com ⓘ explicando desdobramento, grupamento e fator.
- **Notícias** (contagem, cards com categoria, título, subtítulo, tempo de leitura, views, data, "Ler agora") → "Ver todas as notícias" — `/api/news?asset&page`.
- **Comparador de Ações** (mini): ativo vs. 2 pares do segmento — P/L, P/VP, D.Y., Valor de mercado, Dív. líq./EBITDA, Margem líquida, Liq. média diária → "Fazer comparação detalhada".
- **Simulador de Rentabilidade** (mini): Período (anos), Aporte inicial, Aporte mensal, toggle Reinvestir dividendos, botão "Simular investimento" (ⓘ com passo a passo).

### 2.9 Vídeo e Comunidade
- **Vídeos**: vídeo da AUVP sobre o ativo (ex. "ANÁLISE DE RESULTADOS 3T26 - BANCO DO BRASIL", player Panda Video), descrição longa, "Ativos relacionados", Tags (ex. "Raio X de empresas - Banco do Brasil") — `/api/videos?asset&page`.
- **Comentários** da comunidade (nome, data, texto, curtidas, "Responder", "Mais"; campo para comentar + Enviar — não usado).
- **Enquete "Você considera <T> viável para estudo?"** com % da comunidade e botões SIM/NÃO (não votado) — `/api/reviews?code=` → `{total, positive(%), userReview}`.
- **Ativos relacionados** (pares do segmento).

### 2.10 Visão simplificada (`/acoes/<T>/simplificada`)
Tabela compacta estilo Fundamentus, ótima para leitura automatizada (tudo num só `innerText`): Papel, Empresa, Setor, Subsetor, Segmento, Data da Últ. Cotação, Min/Max 52 sem., **Preço justo (Graham)**, **Preço justo (Bazin)**, Valor de Mercado, Enterprise Value, Nro. Ações; **Oscilações** (Dia, 30 Dias, Mês, 12 Meses, ano corrente e 5 anos anteriores); **Indicadores fundamentalistas** (todos os da seção 2.3 + P/Ativos, P/Cap. Giro, P/Ativo Circ. Líq., EBIT/Ativo, Dív. Bruta/PL); **Dados Balanço Patrimonial** (Ativo, Disponibilidades, Dívida Bruta, Dívida Líquida, PL); **Demonstrativos** Últimos 12 meses e Últimos 3 meses (Lucro Líq., EBIT, Receita Líq.). Botões Comparar, Simular, **Visão completa**.

## 3. Página de stock EUA (`/stocks/<T>?exchange=NAS|NYS`) — exemplos AAPL (NASDAQ) e KO (NYSE)

Mesma estrutura e mesmas abas da ação BR (Ativo, Cotação, Indicadores, Viabilidade, Contábil, Dividendos, Sobre, Vídeo, Comunidade), Visão simplificada também disponível. Diferenças:
- Valores em **US$**; card Cotação tem botão **"Ver em BRL"** (converte usando `/api/currency-quote?currency=USD`).
- Dados da Empresa: **Nº Identificação** (CIK da SEC, ex. AAPL 320193) no lugar de CNPJ; **Listagem** (NASDAQ/NYSE); Data de IPO.
- Indicadores Chave: P/L, P/VP, DY, **ROE**, **Payout** (sem Tag Along/Free float).
- Indicadores: mesmo conjunto completo de empresa não financeira (EV/EBITDA, ROIC, CAGRs etc.).
- "Tudo sobre": Setor, Subsetor, Segmento, Nº Identificação, **Volume médio (3M)**, Liquidez média diária, Quantidade de ações, Data IPO, texto longo sobre a empresa. Sem Reclame Aqui / participação no IBOV. Comunicados (SEC), Receitas e Países, Desdobramentos.
- **Viabilidade para stocks tem só 3 critérios**: Lucros consistentes, Dívida líquida/EBITDA, Segmento (**sem Tag Along**).
- Graham: além de "esticada" (KO), há o estado **"Empresa sem indicadores viáveis para Graham"** — "possui indicadores P/L e/ou P/VP negativos, o que impossibilita o cálculo" (AAPL tem PL muito pequeno por recompras; P/VP 44).

**Evidência da regra do selo** (combina com a legenda):
| Ativo | Lucros consistentes | DL/EBITDA | Tag Along | Segmento | Selo |
|---|---|---|---|---|---|
| BBAS3 | Viável (10 anos) | n/a (banco) | Viável 100% | Perene (Bancos) | **AZULIM** |
| WEGE3 | Viável | Viável (≤2) | Viável 100% | Perene | **AZULIM** |
| AAPL | Viável | Viável (≤2) | — | **Intermediário** ("Requer atenção": competição intensa, ciclos rápidos de inovação) | **VIÁVEL** |
| KO | Viável | **Até 3** (Requer atenção) | — | Perene (Bebidas não alcoólicas) | **VIÁVEL** |
Conclusão: **AZULIM = todos os critérios Viável; 1+ "Requer atenção" (sem Bomba) → VIÁVEL** (provavelmente vários "atenção" → Requer atenção; qualquer "Bomba" → Bomba). Classes de **Segmento**: *Perene* (Viável), *Intermediário* (Requer atenção), e um terceiro nível não perene (Bomba) — cada segmento tem justificativa textual no ⓘ.

## 4. Renda Fixa

### 4.1 Lista (`/renda-fixa`) — menu Outros → Renda Fixa
Texto: "Títulos de Renda Fixa são investimentos com prazo e rentabilidade definidos." Grade de cards (10 por página, paginação 1..5+), cada card: NOME + taxa (ex. "TAESA IPCA + 7,13%"), badge da categoria (DEBÊNTURES, TÍTULOS PÚBLICOS...), badge "ISENTO DE IR" quando aplicável, **Investimento mínimo**, **Taxa** (ex. "IPCA+ 6.81%"), **Vencimento**, **Liquidez** ("No vencimento"/diária), **Perfil do Investidor** (ícone de risco ▲ + Conservador/Moderado/Sofisticado), **Emissor**.
**Painel Filtros**:
- Toggles: **Cobertura FGC**, **Liquidez Diária**, **Isento de IR**.
- **Ordenar por**: Aplicação mínima | Perfil do Investidor | Vencimento | Taxa; **Ordem**: Crescente | Decrescente.
- **Categoria**: CRI, CRA, LCA, LCI, LF, DEBÊNTURES, TÍTULOS PÚBLICOS, CDB, CDCA.
- **Tipo**: PREFIXADO, PÓS-FIXADO, PRÉ-FIXADO COM ÍNDICE.
- **Indexador**: IPCA, CDI, SELIC.
- **Perfil do Investidor**: CONSERVADOR, MODERADO, SOFISTICADO.
- **Emissor** (lista/busca), **Prazo de resgate**: ATÉ 1 DIA, ATÉ 1 ANO, ATÉ 2 ANOS, ATÉ 5 ANOS, MAIS DE 5 ANOS.
- Botões **Filtrar** / **Limpar**. Os filtros vão para a query string: ex. `/renda-fixa?orderBy=application_deadline&order=desc&categories=GOVERNMENT_BOND` (paginação `?page=N`). Dados vêm via RSC (não há endpoint JSON próprio observado).

### 4.2 Título (`/renda-fixa/<id>`) — ex. Tesouro IPCA+ com Juros Semestrais (NTN-B) 2060 (`/renda-fixa/117`)
Cabeçalho: nome, categoria, botão/link **"Investir com a AUVP Capital"** (externo — nunca clicar para investir). Aviso quando indisponível: "Este título não está mais disponível para investimento — O emissor e corretora deste título indisponibilizaram este título e seu lastro." + "Ver outros títulos".
Campos: Investimento mínimo, Taxa, Isento de IR?, Emissor, **Dias até o vencimento**, Vencimento, Risco (CONSERVADOR/MODERADO/SOFISTICADO), Liquidez, **Preço unitário**, Tem FGC?, Frequência de pagamentos, Tipo de amortização.
**Simulador de investimento** (cálculo local, pode rodar): *Valor a investir* (R$, máscara monetária; vem pré-preenchido com R$ 10.000,00 — selecione tudo antes de digitar, senão concatena), *Resgatar em* (meses), botão **Simular** → **Resultado**: Total Bruto, Taxas e encargos (IR), Total líquido; gráfico "Comparação de desempenho (em meses)" com 3 séries **Seu investimento × CDI × IPCA** e valores finais de cada uma.
**Perguntas frequentes** (acordeões): Como investir em <título>; É isento de imposto?; É coberto pelo FGC (até R$ 250 mil)?; Diferença entre emissor e distribuidor; Liquidez diária × no vencimento.

## 5. FIIs

### 5.1 Lista "Todos os Fundos Imobiliários" (`/fiis`) — menu FIIs → Todos os FIIs
Texto introdutório, campo "Pesquisar fundo" (abre a busca global), últimos acessos, link Busca avançada. Tabela: **#, Ativo, Selo (ícone), Cotação, Dividend yield, P/VP**; cabeçalhos ordenáveis (botões "Ordenar por ativo/Dividend yield/P/VP"). Botão **Indicadores** (diálogo "Selecionar Indicadores", com "Marcar todos": Valuation — Dividend yield, P/VP, VPA, Patrimônio líquido, FFO Yield, Imóveis/PL, Valor de mercado; Endividamento — Alavancagem financeira/PL; Rentabilidade — Vacância física, Vacância financeira, FFO; Custos — Taxa de administração; botão Salvar = só muda colunas da tabela). Paginação + combobox "Ativos por página" (20...).
**Filtros** (lateral): toggle *Apenas FIIs favoritos*; **Selos de Viabilidade** (Bomba, Requer atenção, Viável, Azulim, A seu critério); **Segmentos** (Residencial, Títulos e Val. Mob., Logística, Lajes Corporativas, Híbrido, Shoppings, ... cada um com ícone do selo do segmento); **Estados** ("Selecione os estados"); botões Filtrar / Limpar Filtros.

### 5.2 Página do FII (`/fiis/<T>`) — ex. BTLG11
Abas: **Ativo · Cotação · Sobre · Indicadores · Viabilidade · Dividendos · Rentabilidade · Comunidade** (sem Contábil/Vídeo). Cabeçalho igual (Comparar, Simular, favoritar, alerta). Não há Visão simplificada.
- **Ativo**: Dados da Empresa (CNPJ, Valor patrimonial, Cotas emitidas, Segmento); Indicadores Chave (VPA, P/VP, DY (12M), Liq. média diária); Selo de Viabilidade.
- **Resumo do Último Resultado**: baseado no **Relatório Gerencial** (seletor do mês, ex. "08/2026"; botão Release → fnet.bmfbovespa); texto IA em seções (Receita e Resultado Operacional; Resultado Distribuível e Dividend Yield; Patrimônio Líquido e VP por Cota; Portfólio e Vacância; ...). Fonte `GET /api/fii-summary/<T>` → `{items:[{documentId,label,deliveryDate,urlView,...}]}`.
- **Cotação**: igual às ações.
- **Sobre ("Tudo sobre")**: Segmento, **Tipo** (Tijolo/Papel/Híbrido...), Razão social, CNPJ, **Taxa de adm**, **Tipo de gestão** (Ativa/Passiva), Valor patrimonial, Cotas emitidas, Val. patr. por cota, **Vacância**, **Quantidade de imóveis**; abas **Lista de imóveis** / **Mapa de localização** (N ativos, N estados, filtro Estado; cada imóvel: nome, UF, área m², vacância, "Mostrar mais"; botão "Ver no mapa"). Comunicados e Informes (fnet), Notícias.
- **Indicadores** (com ⓘ):
  | Indicador | Definição exibida |
  |---|---|
  | Dividend Yield | soma dos rendimentos 12m / preço da cota × 100 |
  | P/VP | preço da cota / VP por cota |
  | VPA (VP por cota) | PL / nº de cotas (informe mensal CVM) |
  | Patrimônio Líquido | ativos − obrigações |
  | FFO Yield | FFO / valor de mercado × 100 |
  | Imóveis/PL | direitos sobre imóveis / PL × 100 |
  | Valor de Mercado | preço × nº cotas |
  | Alavancagem financeira/PL | operações financeiras (aquisições a prazo, securitização) / PL × 100 |
  | Vacância física | área vaga / área locável × 100 |
  | Vacância financeira | aluguel não recebido / receita potencial × 100 |
  | FFO | resultado do fundo − lucros com venda de imóveis |
  | Taxa de administração | despesa de adm / PL médio × 100 |
  Gráfico **Patrimônio Líquido** por ano (5 anos).
- **Viabilidade de FII — 4 critérios** (texto dos ⓘ):
  1. **Vacância** — Viável ≤5% · Requer atenção >5% e ≤10% · Bomba >10%.
  2. **Quantidade de ativos** — Viável ≥10 imóveis · Requer atenção 5–9 · Bomba <5.
  3. **Alavancagem financeira** — Viável ≤15% · Requer atenção >15% e ≤25% · Bomba >25%.
  4. **Segmento** — classificação qualitativa (ex. Multicategoria = "Requer atenção": diversificação exige gestão disciplinada; Logística costuma ser Viável).
  FIIs de papel (Títulos e Val. Mob.) recebem **"A seu critério"** ("A AUVP não considera Fundos de Papel viáveis..."). BTLG11: 3 critérios Viável + segmento Requer atenção → **VIÁVEL** (mesma regra das ações).
- **Dividendos**: histórico (Anual/Trimestral, 5/10/Máx), Último dividendo, DY últ. dividendo, tabela RENDIMENTO · Data Com · Pagamento · Valor, alerta "Quero ser avisado".
- **Simulador "Efeito Bola de Neve"** (abas *Calculadora* | *Planejador*): "número de cotas necessárias para que os dividendos recebidos sejam suficientes para comprar pelo menos uma nova cota por mês". Valores atuais (valor da cota, dividendo mensal por cota) → Resultado: **Cotas necessárias** (= preço / dividendo mensal, ex. 96,68/0,81 ≈ 119), **Investimento total**, **Renda mensal**. Acordeões "Como funciona?" e "Por que é importante".
- **Rentabilidade**: "Gráfico de rentabilidade para o fundo <T>" — períodos 1A | 5A | Filtrar (intervalo customizado; ano mínimo em `/api/rentability/config/<T>` → `{min_year}`), séries **<T> × CDI × IPCA × IFIX** (%). Fonte `GET /api/rentability/<T>?period=1y` → `{evolution:[{date,balance (base 1000),rentability}] ...}`.
- **Comparador de FIIs** (mini, vs. 2 pares): VPA, P/VP, D.Y., Valor de mercado, Vacância física, Liq. média diária → "Fazer comparação detalhada". Mini **Simulador de Rentabilidade**. **Comentários** e enquete "Você considera <T> viável para estudo?".

## 6. FIAGROs (`/fiiagros`, `/fiiagros/<T>`) — ex. BTAG11

- **Lista**: texto explicando Fiagro; "Pesquisar fundo"; tabela TODOS OS FIAGROS (#, Ativo, Cotação, Dividend yield, P/VP); botão **Indicadores** (colunas) e **Filtrar setor** (diálogo "SETORES": Todos..., Filtrar/Limpar/Fechar). Sem coluna de selo.
- **Página**: mesmo layout do FII, abas **Ativo · Cotação · Sobre · Indicadores · Dividendos · Rentabilidade · Comunidade** — **sem Viabilidade** (Fiagro não recebe selo). Muitos campos vêm vazios ("--": Segmento, Tipo, Taxa de adm, Tipo de gestão; Valor de mercado 0; FFO Yield, vacância "---"). Útil sobretudo para DY, P/VP, VPA, PL, histórico de rendimentos e rentabilidade vs. CDI/IPCA/IFIX. Breadcrumb "FIAGROs - FII".

## 7. REITs (`/reits`, `/reits/<T>`) — ex. O (Realty Income)

- **Lista**: "Pesquisar REIT"; tabela TODOS OS REITS (#, Ativo, Cotação US$, Dividend yield, **P/L**, P/VP, **ROE**); botão Indicadores; **Filtrar subsetor** (diálogo SUBSETORES); paginação 20/página.
- **Página**: tratada como **empresa** (não como fundo): abas **Ativo · Cotação · Indicadores · Contábil · Dividendos · Comunidade**. Dados da Empresa (Nº Identificação CIK, Valor de mercado, Quantidade de ações, Listagem NYSE); Indicadores Chave P/L, P/VP, DY, ROE; Cotação com "Ver em BRL"; conjunto completo de indicadores de empresa (EV/EBITDA, Dív. Líq./EBITDA, margens, ROIC, CAGRs...), alguns com ano de referência ("LPA 1.17(2025)"); Contábil completo (balanço, DRE, fluxo de caixa, Balanço/Comparativo). **Não há**: Viabilidade/selo, Graham, Bazin, FFO/AFFO, vacância, lista de imóveis. Para REIT, o DY e P/VP vêm daqui; FFO/AFFO não estão disponíveis.

## 8. ETFs (`/etfs/<T>`) — ex. IVVB11, BOVA11 (B3) e VOO (EUA)

Abas: **Cotação · Sobre · Composição · (Dividendos — só ETFs que pagam, ex. VOO) · Ferramentas · Comunidade · (Vídeo)**. Sem selo de viabilidade e sem indicadores fundamentalistas.
- **Cotação** (7D…Máx; ETFs dos EUA com "Ver em BRL").
- **Tudo sobre**: Nome do fundo, **Administrador**, **Taxa de admin.** (ex. IVVB11 0.23%, BOVA11 0.10%, VOO 0.03%), Lançamento, **Região** (Brasil/Internacional), **Índice** de referência, Liq. média diária, Patrimônio líquido, **Retorno 12 meses**, **Dividend yield**. Texto: Objetivo de Investimento, Setor/Região de Atuação, Estratégia de Investimento, Informações Adicionais. Notícias.
- **Composição da carteira**: campo Buscar; tabela "Portfólio do ETF" (Ticker, Ativo, Valor total, Peso %), paginada (BOVA11: 80 ativos, 8 páginas; IVVB11: 2 linhas — "ISHARES CORE SP500" 99,87% + Outros, pois é ETF de ETF). Fonte `/api/etfs/portfolio?issuer_id=<id>&page=1&limit=10`.
- **Exposição** (abas Setores | Países): % por setor (ex. BOVA11 Financeiro 28,21%...) ou por tipo de ativo (IVVB11: Investimento no exterior 99,87%, Disponibilidades...). Fonte `/api/etfs/portfolio/sectors` e `/countries?issuer_id=`.
- **Comparação com índices** (aba Ferramentas): 1A | 5A | Filtrar; séries ETF × CDI × IPCA × IFIX — `/api/rentability/<T>?period=1y`.
- Enquete de viabilidade da comunidade.
- Ferramentas relacionadas: **Comparador de ETFs** (`/etfs/comparar`), **Localizador de ETFs** (`/etfs/by-asset`, "em quais ETFs uma ação está") e **Sobreposição de ETFs** (`/sobreposicao-de-etfs`) — ver seção 14.

## 9. Índices e taxas

### 9.1 Lista (`/indices`) — menu Outros → Índices
"TODOS OS ÍNDICES": cards com código, valor e nome. Inclui **taxas** (SELIC 13.75%, CDI 13.65%, IPCA 4.63%, IGPM 1.24% — valores anuais/12m) e índices: IAFD (Índice Teva Ações Fundamentos), IBOV, IFIX, SPX (S&P 500), BDRX, DJA (Dow Jones), IBXX (IBrX 100), IBXL (IBrX 50), ICO2, ICON, IDIV, IEEX, IFNC, IGCT, IGCX, IGNM, IMAT, IMOB, INDX, ISEE, ITAG, ITBR IPCA Rendimento (Teva Tesouro IPCA), IVBX, ... Fontes: `GET /api/index/list-with-last-quote` → `[{id, code, name, country_id, last_quote, variation}]`; `GET /api/rate/list-with-last-value` → `{"cdi":13.65,"selic":13.75,"ipca":4.63,"igpm":1.24}` (**melhor fonte rápida de macro**).
Obs.: o card "ÍNDICES" da home mostra CDI 12.28% (provavelmente acumulado 12m), enquanto `/indices` mostra a taxa vigente 13.65% — atenção ao usar.

### 9.2 Página de índice (`/indices/<CODIGO>`) — ex. IBOV
Abas: **Pontos · Composição · Comparação · Sobre**.
- Topo: Valor atual (pontos), **Variação (12M)**, **Variação (60M)**.
- **Pontos do IBOV**: tabela ANO/MÊS × JAN..DEZ (pontos de fechamento mensal) + coluna "ACUMULADO" (parece somar pontos — valor sem sentido, ignorar).
- **Composição do índice**: Ticker, Ativo, Qtd. Teórica, Peso (%); paginada (96 ativos, 10/página). Fonte `GET /api/index/IBOV/companies` → `[{part (peso %), theoretical_quantity, company_code:{code,type,company:{name,...}}}]`.
- **Comparação de rentabilidade com outros índices** (5 anos; séries IBOV × CDI) — `GET /api/index/IBOV/compare-rentabilities?from=YYYY-MM-DD&to=YYYY-MM-DD` → `{IBOVRentability:[{balance,rentability(%),date}], ...}`.
- **Sobre**: texto (O que é, Importância, Metodologia e Composição, Critérios de Inclusão, Ponderação, Principais Setores, Como investir).
Taxas (SELIC, CDI, IPCA, IFIX...) também têm página `/indices/<code>` (ex. `/indices/cdi`, `/indices/SELIC`). Histórico de taxas do Tesouro em `/historico-taxas-tesouro`.

## 10. Rankings

### 10.1 Hub (`/rankings` → redireciona para `/rankings/acoes`)
Abas **Ações | Stocks | FIIs | ETFs** (`/rankings/acoes|stocks|fiis|etfs`). Cada aba mostra cards "top 5" por ranking (logo, ticker, nome, valor) com botão **Ver todas** → `/rankings/<tipo>/<slug>`.

| Tipo | Slugs (= rankings disponíveis) |
|---|---|
| Ações e Stocks | `dividend_yield` (Maiores dividend yield), `upside_graham` (Ações mais baratas - Fórmula de Graham), `upside_bazin` (mais baratas - Bazin), `valor_mercado`, `receita_liquida` (Maiores receitas), `lucro_liquido` (Maiores lucros), `caixa` (Maiores caixas), `roe`, `margem_liquida`, `p_l` (Menores P/L), `cagr_receita_5_anos`, `cagr_lucro_liquido_5_anos`, `altas_30_dias`, `altas_12_meses`, `roic`, `sem_prejuizo` (Empresas que nunca tiveram prejuízo), `divida_liquida_ebitda` (Maiores alavancagem financeira), `earning_yield` |
| FIIs | `dividend_yield`, `altas_30_dias`, `altas_12_meses`, `liquidez`, `maior_p_vp`, `menor_p_vp` |
| ETFs | `dividend_yield`, `liquidez`, `patrimonio_liquido`, `retorno_12_meses`, `tx_adm` |

### 10.2 Página de ranking (`/rankings/<tipo>/<slug>`) — ex. Maiores dividend yield (ações)
Título + definição ("Indica o retorno obtido por meio dos proventos pagos pela empresa nos últimos 12 meses."), breadcrumb com menu "Mais" (atalho para os outros rankings), abas de tipo. Tabela: **posição (1º...), ativo, COTAÇÃO, VIABILIDADE (ícone do selo), DIVIDEND YIELD, P/L, P/VP, VALOR DE MERCADO, ROE, ROA, MÉDIA HIST. SETOR, MÉDIA ATUAL SETOR** (as duas últimas = média do critério do ranking no setor, histórica e atual; cada coluna tem ⓘ). Rodapé: "Linhas por página" (10...) e paginação (27 páginas no DY).
**Filtrar** (gaveta "Filtros"): **Ranking** (dropdown com todos os rankings do tipo), **Selos de Viabilidade** (Bomba, Requer atenção, Viável, Azulim — múltipla escolha), **Favoritos** (toggle "Apenas ações favoritas"), **Setor** (Todos, Bens Industriais, Comunicações, Consumo Cíclico, Consumo não Cíclico, Financeiro, Materiais Básicos, Não Classificados, Outros, Petróleo Gás e Biocombustíveis, Saúde, Tecnologia da Informação, Utilidade Pública), **Colunas** (chips com todos os indicadores de valuation, endividamento, eficiência, rentabilidade, crescimento + "Média setorial": Média histórica / Média atual do setor). Botão **Salvar filtro** (persiste no perfil — não executado; para só ver, feche a gaveta após escolher? os chips aplicam ao salvar).
Atenção: o ranking DY bruto traz muitos casos de DY extraordinário (SCAR3 61%, RIAA3 58%) e P/L negativo — sempre cruzar com selo/P/L.
Dados por RSC; não há endpoint JSON de ranking (só `/api/onboard?scope=rankings`).

### 10.3 Ranking de viabilidade (`/rankings/viabilidade?classification=<cor>&type=stock|fii`)
"Consulte os rankings de ativos pelo selo de viabilidade". Abas Ações | FIIs, botão **Filtrar selo** (AZULIM, VIÁVEL, REQUER ATENÇÃO, BOMBA, SEM DADOS → Filtrar). Mapeamento confirmado na URL: **blue = Azulim, green = Viável, yellow = Requer atenção, red = Bomba** (sem dados = cinza/null). Lista paginada (logo, código, nome, ícone do selo) — inclui ações internacionais (Japão, Chile, Colômbia...) misturadas às BR, sem filtro de país.

## 11. Busca Avançada (screener) — `/busca-avancada?type=stock|fii`

Menu Ferramentas → Busca Avançada (ou Ações → Busca Avançada, que abre com `type=stock`). Texto: "Pesquise e filtre ativos com base em seus indicadores financeiros, setores e no Selo de Viabilidade AUVP".
- Abas (`role=tab`): **Ações · Stocks · FIIs** (FAQ: só ações BR, stocks e FIIs).
- **Filtros salvos**: combobox ("Nenhum filtro") para carregar buscas salvas.
- **Busca avançada**:
  - Ações/Stocks: **Setores** (Todos, Petróleo Gás e Biocombustíveis, Consumo não Cíclico, Bens Industriais, Financeiro, Outros, Consumo Cíclico, Materiais Básicos, Utilidade Pública, Saúde, Tecnologia da Informação, Comunicações, Não Classificados), **Subsetores**, **Segmentos** (cascata).
  - FIIs: **Segmentos**.
  - **Selo de Viabilidade** (chips múltiplos: Bomba, Requer atenção, Viável, Azulim; FIIs também "A seu critério") — "exclusivo para assinantes".
  - **Indicadores**: cada indicador escolhido vira um card com **slider de faixa + dois inputs numéricos (mín/máx)** e ⓘ. Padrão: P/VP 0–40, P/L 0–20, Dividend Yield 0–10, ROE 0–100. **Cuidado**: os padrões já filtram (ex. DY > 10% e P/L > 20 ficam de fora) — ajuste/remova antes de buscar.
  - **Filtrar indicadores** (gaveta "INDICADORES", "Marcar todos"): Ações/Stocks = todos os de valuation (DY, P/L, P/VP, LPA, VPA, EV/EBITDA, EV/EBIT, P/EBITDA, P/EBIT, PSR, P/FCO, P/FCL, EV/Receita, EV/FCO, EV/FCL, Earnings Yield, EV, Valor de mercado), endividamento (Dív. líq./EBITDA, Dív. líq./PL, **Índice de Basileia**, Dívida líquida, Liq. corrente, PL/Ativos, Passivos/Ativos, Liq. seca, Liq. imediata), eficiência (margens bruta/EBITDA/EBIT/líquida), rentabilidade (ROE, ROIC, ROA, Payout, Giro do ativo), crescimento (CAGR receita/EBITDA/EBIT/lucro 5A). FIIs = DY, P/VP, VPA, PL, FFO Yield, Imóveis/PL, Valor de mercado, **Liquidez média diária**, Alavancagem/PL, Vacância física, Vacância financeira, FFO, Taxa de administração. Botão "Salvar filtro" da gaveta só confirma a seleção de indicadores.
  - Botões: **LIMPAR FILTROS**, **SALVAR FILTROS** (pede nome, grava no perfil — não executado), **APLICAR FILTROS** (executa a busca).
- **Resultados da busca**: tabela com TICKER (logo, link), uma coluna por indicador filtrado, **VIABILIDADE** (ícone); cabeçalhos ordenáveis; botão **Filtrar colunas**; ícone de "fixar"; "Linhas por página" (10...), paginação, "Mostrando 1-10 de N". Estado vazio: "Nenhum resultado encontrado".
- **Estado na URL** (dá para reconstruir buscas): `?indicator_from[<key>]=<min>&indicator_to[<key>]=<max>&...&type=stock|fii&ratings=<n>` — chaves = as mesmas do `/api/balance` (`p_vp`, `p_l`, `dividend_yield`, `roe`, ...). `ratings=4` = Azulim (escala numérica provável: 1 Bomba, 2 Requer atenção, 3 Viável, 4 Azulim). Ex.: Azulim + P/L 0–20 + DY 0–10 → 17 ações (BBAS3, BGIP4, BMEB3, BPAC11, BRSR3, CXSE3...).
- Resultados vêm por RSC (sem API JSON). Abaixo, FAQ e texto explicativo (Filtros de Classificação, Filtros por Indicadores Financeiros, Gerenciamento de Filtros (Assinantes)).

## 12. Comparador de ativos (`/acoes/comparar`, `/stocks/comparar`, `/fiis/comparar`, `/etfs/comparar`)

"Compare até cinco ativos e seus indicadores financeiros de forma prática." Abas **Ações · Stocks · FIIs · ETFs Internacionais** (um tipo por vez). Exclusivo para assinantes (usa `/api/credits` para limitar não assinantes: `{"tools":{"comparator":2,...}}`).
- **Ativos selecionados** + botão **Adicionar** → diálogo "INSIRA ATÉ 5 ATIVOS" (ⓘ): campo "Pesquisar ativo" (lupa), abas de tipo, lista "Mais procurados" (de `/api/views/most-viewed?companyType=BRA:stock&limit=5`) e resultados de busca (`/api/search/unified?q&types=stock&limit=50&market=national`), cada um com botão **Comparar +** (adiciona chip; X remove). Botão **Comparar Ações** aplica. A seleção fica só na URL: **`/acoes/comparar?tickers=ITUB4,BBAS3`** (é seleção local, não grava nada).
- **Comparar indicadores** (Filtrar indicadores, Expandir/Recolher tudo): tabela por grupo (Valuation, Endividamento, Eficiência, Rentabilidade, Crescimento) com uma coluna por ativo; "não aplicável" para bancos em EV/EBITDA etc.
- **Comparação de lucratividade** (2/5/10 anos): barras de lucro líquido por ano (`/api/codes/dres?from&to&key=lucro_liquido&codes=A,B`).
- **Comparação de rentabilidade** (2/5/10 anos): linha de R$ 1.000 investidos + frase "Se você tivesse investido R$ 1.000,00 em cada ativo selecionado, hoje você teria: ITUB4 R$ 2.421,69 · BBAS3 R$ 1.464,90" (*considera valorização + proventos, sem reinvestimento*) — `/api/rentability/<T>?period=5&monthly_investment=0&reinvest_dividends=false&exchange=BVMF`.
- **Comparação de receita** (2/5/10 anos) — `/api/codes/dres?...&key=receita_liquida`.
- FAQ (quantos ativos, tipos misturados, frequência de atualização, N/A, se o gráfico considera dividendos) e texto institucional.
- Variante na página do ativo: mini "Comparador de Ações/FIIs" com 2 pares + "Fazer comparação detalhada".

## 13. Simulador de Rentabilidade (`/simulador-de-rentabilidade`)

"Simule a rentabilidade de qualquer ativo ao longo de um período específico e descubra o valor obtido ao final." (backtest histórico; puramente de cálculo — **pode ser executado**).
**Formulário "Criar simulação de investimento"** (ⓘ): seletor de ativo ("Selecione um ativo (ex: PETR4, HGLG11, AAPL)" — busca `/api/search/unified?types=stock,etf,fii,fiagro,fi_infra,reit`; lista com logo, selo, bandeira e cotação), **Período (anos)** (padrão 1), **Aporte inicial** (padrão R$ 1.000,00), **Aporte mensal** (padrão R$ 0,00), toggle **Reinvestir dividendos**, botão **Simular investimento** (sem ativo: "Selecione um ativo!").
**Estado na URL**: `?ticker=BBAS3&period=5&initialInvestment=1000&monthlyInvestment=100&reinvestDividends=true` — dá para abrir já simulado.
**Resultados da simulação** (ex. BBAS3, 5 anos, R$ 1.000 + R$ 100/mês, reinvestindo): **Patrimônio Total** (em <data>) com % do período (R$ 6.252,46, −10,68%) e decomposição *Posição em cotas* / *Proventos em caixa* / *Sobra de aportes*; **Total Aportado** (R$ 7.000); **Rentabilidade (R$)**; **Rentabilidade Média Mensal** (taxa composta equivalente); **Ganho com Dividendos** (bruto; JCP líquido de 15%); **Unidades Compradas** (cotas inteiras). Gráficos **Evolução Patrimonial** (R$) e **Comparador de Rentabilidade** (% — ativo × CDI × IPCA × IBOV × IFIX; só valorização da cota). **Histórico da simulação** (botão Colunas; Data, Ação [Aporte inicial, Aporte mensal, Dividendos recebidos, Reinvestimento de dividendos, eventos], Valor Investido, Dividendos Recebidos, Valor Total; paginado).
**Metodologia (seção "Como calculamos a rentabilidade", texto da própria ferramenta)**:
- Por dia útil: (1) aplica aportes (inicial no 1º dia; mensal no começo de cada mês); (2) processa eventos (split, grupamento, bonificação ajustam quantidade); (3) credita proventos na **data de pagamento** (não na data-com) — reinveste no mesmo dia ou fica em caixa; (4) marca patrimônio = cotas × fechamento + caixa.
- Usa **preço nominal de fechamento** (nunca ajustado), só **cotas inteiras** (sobra fica em caixa até completar uma cota).
- 4 cenários (aporte mensal sim/não × reinvestir sim/não).
- Eventos: Dividendo (isento, entra no caixa), **JCP (entra 85% — IR 15% retido)**, Split, Grupamento, Bonificação, Subscrição (exerce se houver caixa).
- **Não considera**: IR sobre ganho de capital, corretagem/taxas, frações, mudança de ticker (histórico pode faltar), taxas de adm embutidas (já no preço).
- Fontes: cotações de fechamento (B3 e bolsas internacionais), proventos, eventos; IBOV/IFIX da B3, CDI da CETIP/B3, IPCA do IBGE.
- Endpoint equivalente para automação: `GET /api/rentability/<T>?period=<anos>&monthly_investment=<R$>&reinvest_dividends=true|false&exchange=BVMF` (usado pelo comparador).
Versões mini do simulador existem na página de cada ativo (mesmos campos).

## 14. Chat IA (`/chat-ia`) — feature flag `chat-ai`

Layout tipo ChatGPT: coluna esquerda com **Nova conversa**, botão "Recolher menu", **HISTÓRICO** (lista de conversas com título = 1ª pergunta e data/hora; vazio: "Nenhuma conversa ainda"), e no rodapé a cota de uso ("0% utilizado · Renova em 01/01/2027"). Centro: "Como posso ajudar? — Tire suas dúvidas sobre ações, FIIs, ETFs e outros ativos financeiros." com 4 sugestões (Análise de ações: principais indicadores; Fundos Imobiliários: como avaliar preço justo de FII; Diversificação: montar carteira diversificada; Indicadores: diferença entre P/L e P/VP). Campo "Pergunte sobre investimentos..." (Enter envia) e aviso "A IA pode cometer erros. Verifique informações importantes."
Cada conversa vira `?session=<id>` na URL.
**Teste (1 pergunta genérica)**: "O que é P/VP?" → resposta em ~15 s: *"Não consegui obter evidência suficiente para responder com segurança nesta execução."* — a IA parece ser ancorada em dados/fontes (RAG) e recusa quando não encontra evidência; não serve como dicionário genérico confiável. Cota consumida continuou "0%".
APIs: `GET /api/chat-ia/sessions?limit=N` (lista), `GET /api/chat-ia/credits-status` (cota), `POST /api/chat-ia/sessions` (cria — disparado ao enviar), `POST /api/chat-ia/sessions/<id>/messages/stream` (resposta em streaming). Não automatizar (consome cota, respostas fracas).

## 15. Notícias (`/noticias`)
"Mantenha-se atualizado com as últimas notícias do mercado financeiro brasileiro e internacional." Filtro por **categoria** (chips: Todas, Finanças, Mercado, Empresas, Economia, Mercado Financeiro, Política, Tecnologia, Sociedade, Internacional, Commodities, Política Econômica, Política Internacional, Entretenimento..., várias "Esportes e X" — taxonomia gerada automaticamente) e **Período**. Seção **Destaques** e lista de cards (categoria, "Ler agora", título, subtítulo, tempo de leitura, visualizações, data) → artigo em `/noticias/<slug>`. Lateral "Resumo do Mercado" (IBOV, SPX, IAFD...). Notícias por ativo: `GET /api/news?asset=<T>&page=N` → `{data:[{category:{name,color}, title, slug, publishedAt, image, viewsCount, readingTime, subtitle}], total}`. Conteúdo parece gerado/resumido automaticamente (IA) a partir de fontes de mercado.

## 16. Área do usuário (menu do avatar)

### 16.1 Favoritos (`/favoritos`) — watchlist
Carrega com skeleton (~5 s). Cabeçalho "TODOS OS FAVORITOS" com ícone **compartilhar** e menu ⋮ ("Compartilhar link"), botão **Configurar indicadores** (escolhe colunas), botão expandir (tela cheia), **"Alternar para visualização em cards"**. Tabela: Ativo (logo, ticker, ♥ para desfavoritar, ⋮ por linha → "Adicionar a lista" / "Ver detalhes"), colunas padrão **Dividend yield, P/L, P/VP, ROE** (células coloridas). Lateral: **Tipo de ativo** (Todos, FIIs, Ações, Stocks, FII Agro, REIT, ETFs — com contagem) e **Listas personalizadas** (Todos os favoritos + listas criadas pelo usuário com contagem; botão **+ Criar nova lista** — não executado). API: `GET /api/favorites/list` → `[{id, name, userId, public, createdAt, assets:[...]}]`; `GET /api/favorites?symbol=<T>` (estado do ♥ na página do ativo). Favoritar/desfavoritar e criar lista são escrita — não executados.
Uso pelo filtro: rankings, lista de FIIs e busca avançada têm toggle "Apenas favoritos".

### 16.2 Alertas (`/alertas`)
"Configure alertas e seja notificado quando o ativo atingir um valor específico." Lista vazia para este usuário (sem estado vazio explícito). Alertas são criados pelo **sino** no cabeçalho de cada ativo e por "Quero ser avisado dos próximos pagamentos" (dividendos) — não executado. API: `GET /api/alerts?asset=<T>`. O sino do topo do site mostra notificações.

### 16.3 Meu perfil (`/perfil`)
Informações básicas (nome, e-mail, data de registro, **tipo de assinatura**, último login, telefone — dados pessoais, não copiar), bloco **Onboard** (botão "Reiniciar Onboard" — tour guiado; `/api/onboard?scope=...` controla o tour por página), **Alteração de dados** ("gerenciados pelo nosso login único": botões Editar dados cadastrais / Redefinir senha → SSO AUVP). Não há outras configurações (idioma e tema ficam no cabeçalho).

### 16.4 Assinaturas (`/assinaturas` — "Meu acesso")
Cards por produto (ex. "AUVP ANALÍTICA PREMIUM": plano, status Ativo, Início, Renova em/Fim, "Ver detalhes"). `GET /api/auth/is-premium` → `{"isPremium":true}`; `GET /api/credits` → limites do plano gratuito (`{"assets":{"access":10},"tools":{"simulator":2,"comparator":2,"fair-price":2}}` — contadores para não assinantes). Planos públicos em `/assinar`.

### 16.5 Suporte (`/suporte`)
Dúvidas frequentes: *O que é o selo de viabilidade?* ("classificação de viabilidade baseada em indicadores fundamentalistas... verde são os ativos que mais pontuam, vermelhos pontuam mal"); *Como são feitas as classificações?* ("através de 4 indicadores fundamentalistas, informados pela própria empresa e pela B3"); *De onde são os dados?* ("diretamente da CVM; B3 para setores e segmentos"); *Formas de pagamento* (só cartão de crédito). Botão "Falar com o suporte" (externo). Site **Transparência** (https://transparencia-analitica.auvp.com.br) explica fontes/cálculos ("Entenda nossos dados") — externo, não mapeado aqui.

## 17. Listas por tipo, dividendos, resultados e conteúdo

- **Todas as ações** (`/acoes`): "Pesquisar Ação", últimos acessos, tabela TODAS AS EMPRESAS (#, Ativo, **Selo**, Cotação, Dividend yield, P/L, P/VP, ROE), botão Indicadores (colunas), filtros laterais (selos, setores, favoritos), paginação. Equivalentes: `/stocks`, `/fiis`, `/fiiagros`, `/reits`, `/etfs`.
- **Small Caps** (`/small-caps`): "empresas com valor de mercado entre R$ 2 bi e R$ 10 bi"; listas por país (bandeira Brasil; internacionais também) com ticker e nome.
- **Internacional por país** (`/internacional/<pais>`): lista de ações locais do país (ex. Japão 8306 MUFG...), mesmas páginas `/ativos/<codigo>` com indicadores e selo.
- **Agenda de Dividendos** (`/acoes/agenda-de-dividendos`, também `/fiis/...` e `/stocks/...`): abas **Stocks · FIIs · Ações · REITs**; mês (ex. DEZEMBRO 2026) com navegação; modos **Lista** | **Calendário**; cada dia mostra ticker + tipo (JCP, DIVIDENDO, RENDIMENTO) e "+N eventos". FAQ (tipos de ativos, frequência de atualização, meses anteriores, Data Com × Data de pagamento).
- **Previsão de Dividendos** (`/acoes/previsao-de-dividendos`): "Confira a previsão dos meses de pagamento de dividendos" — grade ativo × JAN..DEZ marcando meses prováveis de pagamento (baseado no histórico), botão Filtrar e "Pesquisar ativos".
- **Agenda de Resultados** (`/agenda-de-resultados`): tabela Empresa · Data Esperada · Data de entrega · Tipo (Relatório Anual / ITR) · Status (ATUALIZADO / pendente) — útil para saber se os dados do trimestre já entraram.
- **Vídeos** (`/videos`, "Análises em Vídeo"): filtros Todos os vídeos, Ações, ETFs, FIIs, Lives, Metodologias, REITs, Stocks; cards (ex. "ANÁLISE DE RESULTADOS 3T26 - <EMPRESA>", duração, data). `/api/videos?asset=<T>&page=N` → `{videos:[{id, assets[], title, description, externalVideoId (Panda Video)...}]}`.
- **Carteiras Recomendadas** (`/carteiras-recomendadas`): filtros por carteira (10SIM, Análise Técnica, BDR, **Carteiras AUVP**, Dividendo, várias Empiricus [Alocação Estrutural Global, BDR, Crypto Momentum, Dividendos, IA Cash, Megatendências, Renda Extra, Small Technicals, Top FIIs, Top Picks], ESG, ETF Strategy, FII, Reserva de Valor: Ouro e Bitcoin, Small Caps, Swing Trade, Top Fundos Listados para Renda, TOP Renda); cards mensais (ex. "Dividendos - Janeiro/26", período, **Rentabilidade Anterior / Acumulada**, **Benchmark Anterior / Acumulado**, "Ver detalhes" com os ativos). São carteiras de casas de análise agregadas — usar só como referência.

## 18. Ferramentas de ETF e páginas analíticas

- **Localizador de ETFs por Ativo** (`/etfs/by-asset`): "Procure um ativo e localize em quais ETFs ele está exposto" → contagem ("Alcoa Corp · 102 ETFs") e tabela TICKER · FUNDO · PESO (com Buscar). Útil para checar exposição/sobreposição.
- **Sobreposição de ETFs** (`/sobreposicao-de-etfs`): selecione ETF 1 e ETF 2 → "Analisar Correlação" → Visão geral da correlação (% de sobreposição de peso, nº de empresas em comum), sobreposição por setor e ativos. Só ETFs com composição disponível.
- **Comparador de ETFs** (`/etfs/comparar`): mesmo comparador (aba ETFs Internacionais).
- **Histórico de Taxas do Tesouro** (`/historico-taxas-tesouro`): Período (todo o histórico 2005–2026...), Agrupar por (Diário...), Visualização (OS 3 JUNTOS · SELIC · PREFIXADO · IPCA+), prazos (Selic 2/3 anos; Prefixado 1/2/5 anos; IPCA+ 5/10/15/20 anos); compara o último dia com a média do período — bom para avaliar se a taxa do IPCA+ está alta historicamente.
- **Histórico P/L Bovespa** (`/acoes/historico-pl-bovespa`) e **Histórico P/L S&P 500** (`/stocks/historico-pl-snp`): gráfico do P/L agregado do mercado com filtros Setor e Período (1 ano...) + texto explicativo. Útil para "a bolsa está cara?".
- **Participação dos Bancos no PIB: Brasil vs EUA** (`/acoes/bancos-participacao-pib`): lucro somado dos bancos listados como % do PIB, histórico.
- **Índice de Basileia e Imobilização** (`/acoes/indice-basileia-e-imobilizacao`): lista "TODOS OS BANCOS" com Basileia e Imobilização de cada banco (ex. BMGB4 13,32% / 31,52%).

## 19. Calculadoras (`/calculadoras/*`)

Juros Simples, **Juros Compostos**, Reserva de Emergência, Aposentadoria (`simulador-aposentadoria`), Simulador de Poupança (`simulador-poupanca-selic`), Alugar vs Financiar, Primeiro Milhão, **Comparador de Renda Fixa** (`comparador-de-renda-fixa`) — todas de cálculo local.
**Calculadora de Preço Justo** (`/calculadoras/calculadora-de-preco-justo`, estado `?code=<T>`): "Buscar empresa" → 3 abas de método, com indicadores **pré-preenchidos e editáveis** e botão "Calcular Preço Justo"; resultado: Preço Justo Calculado, Cotação Atual, Análise (sub/sobrevalorizada) e nota de cautela; texto longo sobre cada método + FAQ.
- **Modelo de Gordon** (DDM): campos LPA (R$), Payout (%), Taxa de crescimento g (padrão **5%**), Custo de capital próprio Ke (padrão **13,75% = Selic**). Fórmula exibida: **P₀ = D₁/(Ke − g)**, D₁ = LPA × Payout × (1+g). Conferido WEGE3: 1,49×65,35%×1,05/(0,1375−0,05) = R$ 11,68.
- **Método Bazin**: DPA dos anos 1..5 (editáveis) e DY mínimo desejado (padrão **6%**); preço = média dos 5 DPA / DY. WEGE3: média 1,178/0,06 = R$ 19,63. (Na página do ativo / visão simplificada o Bazin de WEGE3 aparece 11,7 — janela de anos diferente; a calculadora usa "Ano 1" = últimos 12m.)
- **Fórmula de Graham**: para empresas sem critérios mostra "Empresa não é viável para o Método Graham — não atende aos critérios necessários" (WEGE3, esticada).

### 19.1 (complemento da seção 16) Criar alerta (sino no cabeçalho do ativo) — não executado
Gaveta "Alertas para <T>": "Configure alertas personalizados e seja notificado quando o ativo atingir valores específicos"; "Meus Alertas · N ativos • N no total"; botão **+ Novo Alerta** / "Criar alerta" → formulário "Criar novo Alerta": **Indicador** (combobox com busca; lista de indicadores com tag Balanço/Indicador — Ativo total, Passivo total, Receita líquida, Custos, Lucro bruto, P/VP, P/L...; **não há "Cotação"**), **Condição** (Igual a · Acima ou igual a · Abaixo ou igual a), valor; "Como funciona? Você receberá uma notificação assim que o indicador atingir o valor especificado. O alerta será automaticamente desativado após ser acionado." Botões Cancelar / Criar alerta.

### 19.2 (complemento da seção 16) Favoritar (coração no cabeçalho do ativo)
**É um toggle imediato, sem confirmação**: clicar no ♥ vermelho remove o ativo dos favoritos *e de todas as listas personalizadas*; clicar no ♥ cinza adiciona e mostra toast "Sucesso! Adicionado aos meus favoritos" com botão **Incluir na lista** (abre "ADICIONAR ITEM A SUA LISTA" com checkboxes das listas + Salvar). Os cards de indicador também têm botão "Adicionar aos favoritos" (indicadores favoritos).

## 20. Endpoints / API observados (todos GET, sessão por cookie, `credentials:'include'`)

| Endpoint | Uso / parâmetros | Resposta (resumo) |
|---|---|---|
| `/api/search/unified` | `q`, `limit`, `types` (csv: stock, etf, fii, fiagro, fi_infra, reit, index, rate, page), `countries` (ISO3: BRA, USA, JPN...), `market=national` | `{items:[{resourceKey, resourceType, productType, code, name, description, href, internalType, exchangeId (BVMF/NAS/NYS/BUE...), countryId, sectorKey, sectorName, popularity30d, quote:{value,date,change}, rating: blue/green/yellow/red/null}], total, page, limit}` |
| `/api/search/unified/options` | — | `{types:[{value,label}], countries:[{value,label}]}` |
| **`/api/balance`** | `codes=A,B,...`, `exchanges=BVMF,NAS,...` (um por código), `indicators=<keys csv>`, `dres=<keys csv>`, `period=<n anos>` ou `from`/`to` (anos), `formatted=true|false`, `frequency=yearly`, `valueFormat=simple` | **JSON multi-ativo de indicadores históricos por ano**: `{"BBAS3":{"2021":{"p_l":"4.51","roe":"12.85%",...},...,"2026":{...}}}` (ano corrente = últimos 12m). `formatted=false` devolve números como string sem % (ex. `"roe":"135.42"`); "---"/null = sem dado. **Melhor endpoint para coleta** (substitui o parse do RSC). Funciona p/ ações BR, stocks, FIIs |
| `/api/quotes/<T>` | `period=1m|...`, `exchange` | `[{value, open, close, high, low, volume, change, change_percent, date, adjusted_close, min_52_weeks, max_52_weeks, ...}]` |
| `/api/dres` | `asset`, `period=5Y`, `aggregate=ANUAL|TRIMESTRAL`, `dre=<key>`, `is_fund`, `exchange` | `[{date:"2021", value, currency}]` |
| `/api/codes/dres` | `from`, `to`, `key`, `codes=A,B` | séries de DRE multi-ativo (comparador) |
| `/api/dividends` | `code`, `period=5Y`, `aggregate=ANUAL`, `exchange` | `{data:[{date, dividend, dy}], dividends:[{label, last_date_prior (data-com), payment_date, approval_date, value, type (DIVIDENDO/JCP/RENDIMENTO), adjusted_value, closing_quote_value, is_provisioned}], lastDividend}` |
| `/api/summaries/<T>` | — | resumo IA dos releases: `{items:[{documentId, type, typeLabel, period:{kind,quarter,year}, deliveryDate, urlView, urlDownload, label, previewContent, fullContent, summaryCreatedAt}], isPremium}` |
| `/api/fii-summary/<T>` | — | idem para relatórios gerenciais de FII |
| `/api/rentability/<T>` | `period=1y` ou `period=<anos>&monthly_investment&reinvest_dividends&exchange` | `{evolution:[{date, balance (base 1000), rentability}], ...}` |
| `/api/rentability/config/<T>` | — | `{min_year}` |
| `/api/codes` | `code`, `exchange` | `{symbol, name, fullName, sector, isFund, exchange_id}` |
| `/api/share-holders` | `ticker` | `[{name, positions:[{type:ON/PN/TOTAL, participation}]}]` (com nulls) |
| `/api/documents` | `code`, `page`, `from`, `to`, `exchange` | `{data:[{id, document_id, title, description, url_view, ...}]}` (CVM/fnet/SEC) |
| `/api/credit-portfolio` | `companyId`, `report=indexador|pf_pj|region`, `period`, `aggregate` | `{unit, series, data}` (bancos) |
| `/api/news` | `asset`, `page` | `{data:[{category, title, slug, publishedAt, image, viewsCount, readingTime, subtitle}], total}` |
| `/api/videos` | `asset`, `page` | `{videos:[...]}` |
| `/api/reviews` | `code` | `{total, positive (%), userReview}` (enquete "viável para estudo") |
| `/api/etfs/portfolio` | `issuer_id`, `page`, `limit` | composição do ETF |
| `/api/etfs/portfolio/sectors` · `/countries` | `issuer_id` | exposição |
| `/api/index/list-with-last-quote` | — | `[{id, code, name, country_id, last_quote, variation}]` |
| `/api/rate/list-with-last-value` | — | `{"cdi":13.65,"selic":13.75,"ipca":4.63,"igpm":1.24}` |
| `/api/index/<COD>/companies` | — | composição do índice `[{part, theoretical_quantity, company_code:{code,type,company:{name}}}]` |
| `/api/index/<COD>/compare-rentabilities` | `from`, `to` | `{<COD>Rentability:[{balance, rentability, date}], ...}` |
| `/api/currency-quote` | `currency=USD` | cotação do câmbio ("Ver em BRL") |
| `/api/views` · `/api/views/most-viewed` | `companyType=BRA:stock`, `limit` | histórico de acessos do usuário / mais vistos |
| `/api/favorites/list` · `/api/favorites?symbol=` | — | listas de favoritos / `{favored:bool}` |
| `/api/alerts?asset=` | — | alertas do ativo |
| `/api/column-templates?type=balance-stock` | — | `{templates, favorites, publicTemplates}` |
| `/api/assets-config?companyType&countryType` | — | config de seções (vazio) |
| `/api/auth/is-premium` · `/api/credits` · `/api/feature-flags/user` | — | `{isPremium}` · limites free · `{enabledFlags:["i18n","stock-summary-ai","chat-ai"]}` |
| `/api/chat-ia/sessions` · `/credits-status` · `/sessions/<id>/messages/stream` | — | chat (POST para enviar) — `credits-status` → `{monthStatus:{remaining, used, limit:2000000,...}}` |
| `/api/onboard?scope=` | rankings, advanced_search... | estado do tour |
| `/api/bff?key=` | — | BFF interno (não investigado) |
| RSC (`<rota>` com header `RSC: 1` ou `?_rsc=`) | páginas de ativo, rankings, screener, renda fixa, listas | payload React Server Components (~5 MB na página de ação) com todo o histórico de indicadores `{value,start_date,end_date,indicator:{key}}` — usado pelo coletor atual |
Imagens: `/api/cdn/images/assets/<T>.svg` (307 → CDN). Telemetria Datadog (bloqueada).

**Chaves de indicador** (para `/api/balance`, URL da busca avançada e RSC): `p_l, p_vp, dividend_yield, lpa, vpa, p_ebitda, p_ebit, psr (p_receita?), p_fco, p_fcl, ev_ebitda, ev_ebit, earning_yield, valor_mercado, enterprise_value, divida_liquida, divida_liquida_ebitda, divida_liquida_pl, liquidez_corrente, roe, roa, roic, payout, margem_liquida, margem_bruta, margem_ebitda, margem_ebit, cagr_receita_5_anos, cagr_lucro_liquido_5_anos, indice_basileia, graham, fcl, patrimonio_liquido` e FII: `vacancia_fisica, vacancia_financeira, alavancagem_financeira_pl, tx_adm, ffo_yield`. DREs: `receita_liquida, custos, lucro_bruto, lucro_liquido, ebitda, ebit, depreciacao_amortizacao, ativo, ativo_circulante, passivo, passivo_circulante, patrimonio_liquido_consolidado, caixa_e_equivalentes, caixa_liquido_atividades_operacionais, ...` (as testadas: p_l, p_vp, dividend_yield, roe, divida_liquida_ebitda, cagr_lucro_liquido_5_anos, vpa, divida_liquida, margem_liquida, ebitda, p_ebitda, valor_mercado, vacancia_*, alavancagem_financeira_pl, tx_adm, ffo_yield; as demais vêm dos nomes usados pela própria página/RSC e devem ser validadas).

## 21. Pegadinhas de automação

- **Navegação só por clique**: menus Radix do topo são toggles; via JS funciona disparar `pointerdown,mousedown,pointerup,mouseup,click` no `header button` e depois clicar o `<a>` dentro de `[data-state=open]`. Clicar em outro menu com um aberto às vezes só fecha.
- **Busca global**: diálogo `role=dialog` com `input`; resultados são `button` com `<img alt="<TICKER>">` — clique no botão (Enter não navega). Para setar o texto via JS use o setter nativo de `HTMLInputElement.value` + evento `input`.
- Páginas de ativo são **longas e com lazy-load**: role a página (ou use `scrollTo` em passos) antes de ler `innerText`; a lista de favoritos mostra skeleton por ~5 s.
- `get_page_text` pega `<main>`; em várias páginas (rankings, favoritos, busca avançada) o conteúdo está fora de `<main>` → use `document.body.innerText`.
- Tooltips ⓘ são **popovers Radix** (`button[aria-haspopup=dialog]` com `svg.lucide-info`, conteúdo em `#<aria-controls>`); abrir via eventos de ponteiro. Escape nem sempre fecha — dispare o clique de novo.
- O `javascript_tool` trunca retornos em ~1.000 caracteres e **bloqueia saída com query string/URL de API** → guarde em `window.__x` e leia em fatias; para listar URLs, troque `?`/`=`/`&` por outros separadores.
- Campos monetários vêm **pré-preenchidos** (ex. R$ 10.000,00) com máscara — selecione tudo (triple-click/cmd+A) antes de digitar.
- Estado em URL (útil para "deep link" via clique em link, não para digitar na barra): screener `indicator_from[k]/indicator_to[k]/ratings/type`, comparador `?tickers=A,B`, simulador `?ticker&period&initialInvestment&monthlyInvestment&reinvestDividends`, renda fixa `?orderBy&order&categories&page`, ranking de viabilidade `?classification&type`.
- **Botões de escrita sem confirmação**: ♥ (favoritar/desfavoritar, apaga das listas), "Salvar filtro" (ranking), "SALVAR FILTROS" (screener), Personalizar → Salvar, enquete SIM/NÃO, comentários, Criar Template, alertas. Evite clicar neles em automação.
- Página de ação BR do Graham pode mostrar "esticada"/"sem indicadores viáveis" sem número; a visão simplificada mostra o número mesmo assim. Bazin varia entre página do ativo (média de anos fechados) e calculadora (inclui últimos 12m).
- CDI na home (12,28%) ≠ CDI em `/indices` (13,65%).
- Dados de FIAGRO e de alguns FIIs vêm vazios ("--"); REIT não tem selo nem FFO.

## 22. Ideias para a skill

- **Coleta**: preferir `GET /api/balance?codes=...&exchanges=...&indicators=...&period=5&formatted=false&frequency=yearly` (vários tickers por chamada, histórico anual + 12m) e `/api/search/unified` (href, exchange, cotação e `rating` = selo). Atualizar `analitica_coletor.js` para usar `/api/balance` em vez de baixar 5 MB de RSC por ativo; manter RSC só como fallback.
- **Selo/viabilidade**: `rating` do search (blue/green/yellow/red) + critérios descritos aqui para explicar o porquê (lucros 10 anos, DL/EBITDA ≤2/≤3, tag along ≥80%, segmento perene; FII: vacância ≤5/10%, ≥10/5 imóveis, alavancagem ≤15/25%, segmento).
- **Macro**: `/api/rate/list-with-last-value` (Selic, CDI, IPCA, IGPM) e `/historico-taxas-tesouro` para avaliar IPCA+.
- **Preço justo**: ler Graham/Bazin da visão simplificada (`/acoes/<T>/simplificada`) ou recomputar (√(22,5·LPA·VPA); média dividendos 5a / 6%; Gordon com Ke = Selic, g = 5%).
- **Dividendos**: `/api/dividends` (data-com, pagamento, tipo, valor) e agenda.
- **FIIs**: `/api/balance` com chaves de FII + `/api/fii-summary` para o resumo do gerencial; `/api/rentability` para retorno vs CDI/IFIX.
- **Screener**: montar a URL `/busca-avancada?...` e abrir via clique em link é difícil; mais simples iterar tickers da lista (`/acoes`, rankings) e filtrar localmente com `/api/balance`.
- **Nunca**: favoritar/desfavoritar, salvar filtros/templates, votar, comentar, criar alerta, usar Chat IA em massa (cota, respostas fracas), clicar "Investir com a AUVP Capital".

## 23. Lacunas

- Não abri: página de ação internacional de país específico (`/internacional/<pais>` — só vi links e itens na lista de viabilidade), FI-Infra, páginas de setor/segmento, detalhe de carteira recomendada, artigo de notícia, detalhe de vídeo, calculadoras além de Preço Justo/Juros Compostos (só o título), Comparador de Renda Fixa, aba "Planejador" do Bola de Neve, gráfico individual "Abrir gráfico de X" da DRE, Transparência (site externo), `/assinar`, notificações do sino do topo, idiomas EN/ZH.
- Não executei (somente leitura): salvar filtros/templates/Personalizar, criar alerta, criar lista, votar enquete, comentar, investir.
- Lista exata de chaves de indicador do `/api/balance` não foi enumerada (não há endpoint de catálogo); a escala numérica de `ratings` no screener (só confirmei 4 = Azulim) e o nível "Bomba" do critério Segmento ficaram inferidos.
- O Chat IA recusou a pergunta genérica; não testei perguntas sobre um ativo específico.
- Notícias: não verifiquei a origem das matérias (parecem geradas por IA).

