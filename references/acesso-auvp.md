# Acesso às ferramentas AUVP: navegação, APIs e o que nunca clicar

Mapeamento completo de cada ferramenta (telas, campos, tooltips, endpoints, pegadinhas) em `ferramentas/`:
`analitica.md`, `carteira-diagrama.md`, `piar.md`, `minhas-financas.md`. Leia a seção da tela que for usar antes de automatizar.

## 1. Regras de navegação (Claude in Chrome)
- Carregue a skill `anthropic-skills:chrome-browser` e todas as tools `mcp__claude-in-chrome__*` necessárias numa única ToolSearch. Abra uma **aba nova** e feche-a no fim.
- O usuário fica logado no Chrome. Abra cada site **uma vez pela URL raiz**; depois navegue **só clicando** (menus, abas, links, botões; `navigate back` é ok). Trocar a URL para uma página interna derruba a sessão. Rotas citadas nos relatórios servem para saber onde se está.
- Entradas por SSO, sem senha: Ferramentas → "Entrar"/"Continuar como <nome>"; PIAR → "Acessar Plataforma" se cair em `?error=auth_required`; Minhas Finanças → "Já tenho conta AUVP". **Se pedir senha, pare e peça ao usuário.**
- `get_page_text` às vezes devolve só menu/rodapé enquanto carrega: espere 2–3 s; em várias páginas o conteúdo está fora de `<main>` (use `document.body.innerText` via JS).
- `javascript_tool` trunca retornos (~1.000 caracteres): guarde em `window.__x` e leia em fatias.
- **API primeiro, tela depois.** Para LER, use os coletores (uma chamada JSON em vez de dezenas de cliques). Tela só para o que não tem API ou para GRAVAR (a gravação continua pela UI, com confirmação).
- Tokens: cada app guarda o próprio bearer no `localStorage` da sua origem; os coletores o leem em tempo de execução, dentro da aba. Nunca devolva, imprima ou salve token/cookie. Chamadas só GET, ~300–400 ms entre elas.

| Ferramenta | Coletor (cole inteiro no `javascript_tool` na aba do site) | Cobre | Tela ainda necessária para |
|---|---|---|---|
| Diagrama | `scripts/diagrama_coletor.js` → `__auvpD.carteira()` | ativos, quantidades, valores, notas, metas, perguntas, CSV pronto | gravar nota/quantidade/ativo/metas; Mapa |
| PIAR | `scripts/diagrama_coletor.js` → `__auvpD.piar()` (aba em piar…/dashboard) | perfil, alocações, carteira compatível | — |
| Analítica | `scripts/analitica_coletor.js` → `historico`, `buscar`, `taxas`, `proventos`, `porSelo`, `rentabilidade` | indicadores anuais, selo, cotação, taxas, proventos, universo por selo, backtest | rankings por indicador e busca avançada (só RSC), tooltips, lista de imóveis de FII |
| Minhas Finanças | MCP `auvp-financeiro` | tudo | — |

## 2. Somente leitura por padrão
Qualquer gravação (nota, quantidade, ativo novo, meta, favorito, alerta, transação, tag) só com pedido **explícito** do usuário para aquela ação, confirmando o que será gravado antes do clique final. Depois de gravar, confira lendo de novo a tela.

### Nunca clicar (grava sem confirmação ou é destrutivo)
| Ferramenta | Elemento |
|---|---|
| Ferramentas/Carteira | **Remover** (ao lado de "Atualizar e fechar"), Resetar valores, Restaurar padrões, Usar modelo, cards de perfil Conservador/Moderado/Arrojado (presets de metas), seletor **BRL/USD** e **tema** (gravam na hora), **Calcular** do Novo Aporte (grava "último aporte"), "+" de Ativos vs Passivos |
| Analítica | **♥ favoritar** (toggle imediato; desfavoritar tira o ativo de todas as listas), Salvar filtro/SALVAR FILTROS, Personalizar → Salvar, Criar Template, enquete SIM/NÃO, comentários, Criar alerta, "Investir com a AUVP Capital", Chat IA em massa |
| PIAR | **Refazer Análise**, Agendar consultoria, Sair |
| Minhas Finanças | Conectar/remover banco (Open Finance), Sincronizar contas, Importar do sistema antigo, Revogar/criar API key, lixeira de tags, alterar metas/renda/perfil |

## 3. Diagrama do Cerrado — https://ferramentas.auvp.com.br
- `/carteira` é **uma página só**: ATIVOS / METAS / APORTAR / PERGUNTAS / MAPA são botões que rolam até a seção. Um `get_page_text` traz tabela de ativos, metas, perguntas e mapa. A tabela tem rolagem interna; para ler linha a linha use `document.querySelectorAll('tr')`. Data de atualização vem em en-US (`MM/DD/YYYY`).
- **Leitura: `diagrama_coletor.js` → `await __auvpD.carteira()`** (GET `ferramentas-backend.auvp.com.br/auth/me`, bearer `localStorage["auvp-web@token"]`, ~300 ms). Campos: `amount` = quantidade, `value` = valor total da posição em R$ **na cotação da última atualização** (pode estar velho: para valor atual use cotação da Analítica × quantidade), `strength` = nota, `diagramResponses` = ids das perguntas respondidas SIM. Tipos: `acoes_nacionais, acoes_internacionais, fundos_imobiliarios, reits, criptomoedas, rendafixa, rendafixa_internacional`. Se o token faltar ou der 401: abra a raiz e clique em Entrar.
- A tela continua valendo como plano B de leitura: `/carteira` é uma página só (ATIVOS/METAS/APORTAR/PERGUNTAS/MAPA rolam até a seção); `get_page_text` traz tudo; data em en-US.
- O cálculo oficial de aporte existe na API (`POST /users/suggestions`), mas **grava o último aporte**: não use; rode `carteira.py`.
- **Editar nota** (ações/FIIs/REITs): Editar na linha → toggles SIM/NÃO por pergunta → painel Pontos positivos/negativos/final. Os `input[type=checkbox]` não refletem o estado visual: confira por screenshot. Após o último clique **espere ~2 s** antes de "Atualizar e fechar" e confira a nota na tabela. Cripto e RF: "Nota de força" digitada.
- **Adicionar ativo**: tipo (dropdown custom: Ações Internacionais, Ações Nacionais, Fundos Imobiliários, REITs, Criptomoedas, Renda Fixa, Renda Fixa Internacional) → ticker → clicar a sugestão exata (sem ".SA") → quantidade → Adicionar. RF: Nome, Alocado em, Valor atual, Nota de força. Nasce com nota 0. Modais fecham pelo **X** (não há Cancelar).
- **Metas**: `div[role=slider]` sem rótulo, ordem fixa (AI, AN, FII, REITs, Cripto, RF, RFI). `focus()` via JS + setas ←/→ com `repeat`; reduza primeiro as que caem; confira os 7 valores (soma 100) e clique **Salvar** → toast "Metas atualizadas com sucesso".
- **Mapa**: clique num país → abas Índices (ratings S&P/Moody's/Fitch), Empresas, ETFs.
- **Primeiro Milhão** (`/ferramentas`): use `scripts/calculadoras.py milhao` (mesma conta).

## 4. AUVP Analítica — https://analitica.auvp.com.br
Use `scripts/analitica_coletor.js` (cole inteiro no `javascript_tool` numa aba da Analítica):
- `historico([...])` → `/api/balance` (JSON anual, vários ativos por chamada; ano corrente = 12m). **Preferido.**
- `buscar(t)` → cotação, exchange, href e selo. `taxas()` → Selic/CDI/IPCA/IGP-M. `proventos(t)` → dividendos/JCP. `rentabilidade(t, anos, mensal, reinvestir)` → backtest oficial. `coletar([...])` → fallback via RSC.
- Chaves de indicador, todos os endpoints e formatos: `ferramentas/analitica.md` §20 (algumas chaves são inferidas: valide com um ativo conhecido antes de confiar).
- Universo por selo: `porSelo('blue'|'green'|'yellow'|'red', 'stock'|'fii', paginas)` (GET `/api/codes/ranked-by-rating?rating_type=…`; `stock` mistura estrangeiras). Universo do índice: `/api/index/IBOV/companies`. Depois filtre com `historico`.
- Rankings por indicador, busca avançada e lista de renda fixa vêm só por RSC/tela. Estado na URL (para entender links, não para digitar): screener `indicator_from[k]/indicator_to[k]/ratings/type`, comparador `?tickers=A,B`, simulador `?ticker&period&initialInvestment&monthlyInvestment&reinvestDividends`.
- Tooltips ⓘ são popovers Radix (abrir com eventos de ponteiro); páginas de ativo têm lazy-load (role antes de ler).
- Sempre registre "fonte: AUVP Analítica, <data>".

## 5. PIAR — https://piar.auvp.com.br
- **Leitura: `diagrama_coletor.js` → `await __auvpD.piar()`** numa aba em `piar.auvp.com.br/dashboard` (GET `piar-auvp-production.up.railway.app/api/v0/get-profile` e `get-portfolio-recommendation`, bearer `localStorage["piar_access_token"]`, ~250 ms cada). Se cair em `/` sem token: clique "Acessar Plataforma".
- Tela (plano B): `/dashboard` → Ver Detalhes (`/profile`: perfil, alocação por 5 classes, geografia, stock picking × passiva, pontos fortes/atenção) e Ver Carteira Completa (`/portfolio`: 4 classes, 27 ativos com peso dentro da classe; peso efetivo = peso da classe × peso interno).
- `get_page_text` funciona bem. Não há histórico de análises; só a última (data no dashboard).

## 6. Minhas Finanças — MCP oficial (sem navegador)
- Servidor `https://financas-api.auvp.com.br/mcp`, configurado no Claude Code como **`auvp-financeiro`** (OAuth AUVP, escopos leitura+escrita). Tools (nome completo `mcp__auvp-financeiro__<tool>`): `resumo_dashboard`, `listar_contas`, `listar_transacoes`, `listar_orcamentos`, `listar_categorias`, `listar_tags`, `listar_faturas`, `saude_das_conexoes`, `buscar_endpoint`/`chamar_endpoint` (genéricas) e de escrita `criar_transacao_manual`, `editar_transacao`, `marcar_transacao_com_tags`, `desmarcar_transacao_tags`.
- Se as tools não aparecerem (nem via ToolSearch "auvp"), peça ao usuário para reconectar com `/mcp` → auvp-financeiro → Authenticate. Não use a tela como substituta para escrita.
- Escrita (criar/editar transação, tags): só com confirmação do usuário por lote. Regras de soma em `ferramentas/minhas-financas.md` §4.
