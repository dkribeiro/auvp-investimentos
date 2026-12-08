# AUVP Minhas Finanças — mapeamento

> Mapeado em 2026-12-08 via Claude in Chrome, somente leitura. A conta mapeada **não tem nenhuma conta bancária conectada nem transações** (todos os cards mostram "Nenhum resultado encontrado" / "Nenhuma conta encontrada"), então vários estados descritos são os *estados vazios*. Valores monetários estão ocultos por padrão ("R$ ****").

## Sumário

- 1. Visão geral
  - Estrutura de navegação
- 2. Páginas
  - 2.1 Início — `/dashboard/home`
  - 2.2 Transações — `/dashboard/transactions`
  - 2.3 Orçamento — `/dashboard/budget`
  - 2.4 Contas — `/dashboard/general-accounts`
  - 2.5 Faturas — `/dashboard/invoices`
  - 2.6 Tags — `/dashboard/tags`
  - 2.7 Perfil e Metas — `/settings/profile` (abas Perfil | Metas; `?tab=metas`)
  - 2.8 API keys — `/settings/api-keys`
  - 2.9 Conectar IA — `/settings/mcp`  ⭐ (mais relevante para a skill)
  - 2.10 Ajuda — `/faq`
- 3. Fluxos (todos **não executados — somente leitura**, exceto navegação)
- 4. Regras e metodologia (da própria ferramenta)
- 5. Endpoints / API observados
- 6. Pegadinhas de automação
- 7. Como uma skill pode usar a ferramenta
- 8. Lacunas

## 1. Visão geral

- **Propósito:** gestor de finanças pessoais (PFM) da AUVP: agrega contas bancárias/cartões (Open Finance), classifica transações por **tags**, controla **orçamento mensal** dividido nas 6 categorias do método AUVP (Custos Fixos, Conforto, Metas, Prazeres, Conhecimento, Liberdade Financeira) com % de meta, acompanha faturas de cartão, e expõe **API keys** e um **servidor MCP ("Conectar IA")** para IAs lerem os dados.
- **URL base (front):** `https://financas.auvp.com.br/`  — app Next.js (requisições `?_rsc=` de React Server Components).
- **API:** `https://financas-api.auvp.com.br/` (REST JSON, chamada pelo front).
- **Título da aba:** "AUVP - Minhas Finanças".
- **Como se chega:** em minha.auvp.com.br, menu superior → **Minhas Finanças** (link `/dashboard/home` no domínio financas). Abrindo `financas.auvp.com.br/` sem sessão própria cai em `/sign-in`.
- **Login (`/sign-in`):** tela dividida. Esquerda: "Transforme sua gestão financeira — Conecte suas contas bancárias automaticamente e tenha controle total dos seus gastos e metas financeiras em um só lugar", com 3 bullets: *Conexão Automática* (integre todas suas contas bancárias de forma segura e automática), *Metas Inteligentes* (defina e acompanhe metas com insights personalizados), *Segurança Total* (criptografia de nível bancário). Direita: botão amarelo **"Já tenho conta AUVP"** (SSO com a conta AUVP — se o usuário já está logado na AUVP, um clique entra direto em `/dashboard/home`, sem pedir senha) e link "Ainda não tem conta? Crie sua conta aqui".

### Estrutura de navegação

**Barra superior (global AUVP):** logo AUVP (`/`), Aulas (aulas.auvp.com.br), Comunidade (comunidade.auvp.com.br), Minha AUVP (contas.auvp.com.br/profile-costumer), Lives, **Minhas Finanças** (`/dashboard/home`, ativo), Analítica, PIAR, Carteira (ferramentas.auvp.com.br), Suporte (link WhatsApp da AUVP com texto "preciso de ajuda no finanças"). À direita: selo **"Aluno"**, botão **olho "Mostrar valores"** (alterna mascaramento dos valores R$ — padrão: ocultos), botão **"Tema claro"** (sol; alterna claro/escuro), botão **"Perfil"** (menu com nome, e-mail e **Sair**).

**Menu lateral (ícones; botão ">" no rodapé = "Fixar aberto", expande com rótulos):**

| Ícone | Rótulo | Rota |
|---|---|---|
| casa | Início | `/dashboard/home` |
| setas ⇄ | Transações | `/dashboard/transactions` |
| pizza | Orçamento | `/dashboard/budget` |
| cartão | Contas | `/dashboard/general-accounts` |
| documento | Faturas | `/dashboard/invoices` |
| etiqueta | Tags | `/dashboard/tags` |
| pessoa | Perfil e Metas | `/settings/profile` |
| chave | API keys | `/settings/api-keys` |
| tomada | Conectar IA | `/settings/mcp` |
| ? | Ajuda | `/faq` |

Botão flutuante lateral direito **"IDEIAS E BUGS"** (widget Userback para feedback).

**Não existem** (como menus próprios) as seções "Investimentos/Patrimônio", "Relatórios", "Categorias" ou "Metas" separadas: categorias = **Tags**; metas = **Perfil e Metas** + card "Metas Financeiras" do dashboard/orçamento; relatórios = gráficos do Início.

---

## 2. Páginas

### 2.1 Início — `/dashboard/home`

Cabeçalho: "Bom dia, <Nome>!" / "O que está acontecendo hoje?".

**Seletor de período (canto superior direito):**
- Chip informativo "→ 1 dez – 31 dez" (intervalo do mês selecionado; clicar não abre nada).
- `<` **Mês anterior** / `>` **Próximo mês** (aria-labels).
- Botão central "📅 dezembro 2026 ˅" (aria-label "Escolher mês de referência") abre popover: navegação de ano (`< 2026 >`), grade de 12 meses (jan…dez; mês selecionado em amarelo, mês atual com contorno), link **"Ir para o mês atual"**.
- O período é sempre um **mês de referência** (não há intervalo customizado).

**Linha de 4 cards** (cada um com ícone "i" — tooltip por *hover*, aria-label "Entenda a soma de …"):
| Card | Cor | Tooltip "O que entra nesta soma" |
|---|---|---|
| Resultado do Período | branco | Renda … / Resultado do período … |
| Receitas | verde | Todas as entradas do mês … / Renda … |
| Despesas | vermelho | Todas as saídas do mês … / Despesas … |
| Saldo em conta | branco | lista os saldos por conta; vazio: "Nenhuma conta encontrada" |

Rodapé comum dos tooltips: *"Transferências entre suas contas e transações ocultas não entram em nenhuma soma."* Cada linha do tooltip tem o valor à direita (mascarado "•••").

**Saídas por dia** — "<mês> · quanto saiu em cada dia" (i: Todas as saídas do mês / Despesas). Total "R$ X em N dias com saída". **Calendário-heatmap** DOM–SÁB, cada dia é um botão (aria-label ex.: "3 · nada gasto"; com gasto presumivelmente "3 · R$ X") com valor ou "–". Rodapé: **MÉDIA POR DIA**, **MAIOR DIA**, **DIAS SEM SAÍDA**; mensagem "Nenhuma saída neste mês" quando vazio.

**Por tags** (i: Todas as saídas do mês / Despesas) — toggle **Despesas | Receitas**; gráfico/lista de totais por tag. Vazio: "Nenhum resultado encontrado".

**Histórico Financeiro** — "Comparativo mensal de entradas e saídas" (i: "O que entra nesta soma (dezembro 2026)": Renda / Resultado do período). Toggle de janela **3M | 6M (padrão) | 1A**. Gráfico de barras mensal entradas × saídas (vazio: "Nenhum resultado encontrado").

**Metas Financeiras** — "quanto cada orçamento já usou da meta de <mês>". Seis linhas com bolinha de cor, nome, % alvo da renda, % usado e barra de progresso:
| Orçamento | % padrão | cor | texto |
|---|---|---|---|
| Custos Fixos | 30% | azul | "R$ X de R$ Y" |
| Conforto | 15% | rosa | "R$ X de R$ Y" |
| Metas | 15% | roxo | "R$ X **aportados** de R$ Y" |
| Prazeres | 10% | laranja | "R$ X de R$ Y" |
| Conhecimento | 5% | amarelo | "R$ X de R$ Y" |
| Liberdade Financeira | 25% | violeta | "R$ X **aportados** de R$ Y" |
Sem renda/meta: "sem meta definida". (Metas e Liberdade Financeira são "aportes" — quanto mais, melhor; as demais são limites de gasto.)

**Transações recentes** — lista curta + link **"Ver todas"** (→ Transações). Vazio: "Nenhum resultado encontrado".

### 2.2 Transações — `/dashboard/transactions`

Subtítulo "Aqui você pode visualizar todas suas transações". Mesmo seletor de mês do Início. Duas abas (role `tab`):
- **Histórico** (padrão)
- **Recorrência** (aria-label "Entradas e saídas fixas — o sistema já lança os próximos meses no Histórico"); a URL vira `/dashboard/transactions?referenceMonth=2026-12&tab=recorrencia` (o mês de referência vai na query `referenceMonth=AAAA-MM`).

#### Aba Histórico
Barra de ferramentas:
- **Busca** textbox "Buscar por descrição…" (aria-label "Buscar transação por descrição").
- **Filtros ˅** — abre painel inline (botão "Recolher filtros" fecha):
  - **TIPO** (segmentado): Todos | Entradas | Saídas | Transferências | Investimentos.
  - **OCULTAR DOS RELATÓRIOS** (select): Todas | Só as ocultas | Só as visíveis.
  - **TRANSFERÊNCIAS INTERNAS** (select): Padrão | Todas | Só as internas | Sem as internas. ("Padrão" = comportamento default, que exclui internas das somas.)
  - **CONTA** (checkboxes): "Sem conta" + uma por conta cadastrada.
  - **META** (checkboxes, lista com rolagem): Sem meta, Liberdade Financeira, Custos Fixos, Conforto, Metas, Prazeres, Conhecimento.
  - **TAG** (checkboxes): Sem tag + tags do usuário (padrão de fábrica: Alimentação, Educação, Lazer, Transporte, Vestuário).
  - **VALOR (R$)**: "mín" e "máx" (textboxes "Valor mínimo"/"Valor máximo").
- Toggle de visualização: **Ver em lista** | **Ver agrupado por dia** (ícone calendário).
- Contador "N transações".
- **"…" Mais ações** (menu): **Sincronizar contas** — "Busca novas transações nos seus bancos." (dispara sync Open Finance sob demanda); **Importar do sistema antigo** — "Traz o histórico da ferramenta anterior." (migração da versão antiga do Minhas Finanças). *Não executados.*
- **+ Lançamento manual** (botão amarelo).
- Paginação: "Mostrando a-b de N", **Por página** (10 | 50 | 100 | 200 | 500), botões Primeira/Anterior/Próxima/Última página.
- Estado vazio: "Nenhuma transação neste mês — Ajuste os filtros ou troque o mês de referência no topo da tela."
- **Não há importação de OFX/CSV nem exportação (CSV/Excel/PDF) na interface.** A única importação é "Importar do sistema antigo"; dados entram por Open Finance, lançamento manual, recorrência, ou API/MCP.
- Colunas da lista: não visíveis (conta sem transações). Pela API/forms, cada transação tem: descrição, valor, data, tipo (entrada/saída/transferência/investimento), conta, meta (categoria AUVP), tag, mês de referência, observações, flags transferência interna / oculta dos relatórios, parcelas.

#### Modal "Lançamento manual" (não executado — somente leitura)
Topo com tipo segmentado **Entrada | Saída (padrão) | Transferência**.

*Saída:*
| Campo | Tipo | Obrig. | Notas |
|---|---|---|---|
| Valor | moeda "R$ 0,00" | sim | |
| Data | date picker (padrão hoje, dd/mm/aaaa) | sim | |
| Descrição | texto "Descreva a transação" | sim | |
| Meta | chips: Sem meta (padrão), Liberdade Financeira, Custos Fixos, Conforto, Metas, Prazeres, Conhecimento | não | categoria AUVP |
| ▸ **Inserir detalhes** ("Conta, parcelas, tag, mês de referência, observações e contabilização") — expande: |||
| Conta | combobox com busca ("Buscar conta…"), opções "Sem conta" + contas + **"+ Nova conta"** | não | |
| Tag | combobox com busca **"Buscar ou criar tag…"**; cada tag tem lápis (editar) e lixeira (excluir) inline | não | digitar nome novo cria tag |
| Mês de referência | picker "Selecione mês e ano" | não | para competência diferente da data |
| Observações | textarea, máx. 150 caracteres | não | |
| Transferência interna | switch — "Mesma titularidade — não conta nos relatórios" | não | |
| Ocultar dos relatórios | switch — "Fica desconsiderada nos cálculos de entradas, saídas e saldo" | não | |
Parcelas: citadas no subtítulo, mas o campo não apareceu sem conta de cartão selecionada (provavelmente só aparece com conta tipo cartão).
Botões: **Cancelar**, **+ Salvar e adicionar outra**, **Adicionar transação** (submit).

*Entrada:* igual à Saída **sem o seletor de Meta** (metas só se aplicam a saídas/aportes).

*Transferência:* Origem (conta), Destino (conta), Valor, Data, Descrição (placeholder "Transferência"), Observações; botões Cancelar / **Transferir**.

#### Aba Recorrência
Texto: "O lugar certo para as suas entradas e saídas fixas. Você configura o cadastro aqui e o sistema já lança os próximos meses no seu Histórico…". Botão **Nova recorrência**. Vazio: "Nenhum lançamento fixo cadastrado — Assinatura, aluguel, salário: cadastre uma vez e o lançamento entra sozinho todo mês."

Modal **Nova recorrência** (não executado): "Uma entrada ou saída fixa por mês. **Sem prazo, o sistema mantém os próximos 24 meses lançados; com prazo, ele lança todos os meses de uma vez — no máximo 20 anos.**"
| Campo | Tipo | Obrig. |
|---|---|---|
| Entrada / Saída (padrão) | segmentado | — |
| Descrição | texto (placeholder "Netflix") | sim |
| Valor | R$ | sim |
| Dia do mês | número (padrão 1) | sim |
| Conta | select | não |
| Meta * | botão "+ meta" | sim (para saída) |
| Começa em | mês/ano (padrão mês atual) | sim |
| Termina em | mês/ano ou "Sem prazo" | não |
| Tag | select | não |
| Observação | textarea 150 | não |
Botões: Cancelar / **Criar recorrência**.

### 2.3 Orçamento — `/dashboard/budget`

"Controle seu orçamento com base em suas metas e rendimentos". Seletor de mês igual.

**4 cards** (i com tooltip "Entenda a soma de …"):
- **Sua Renda** — "Soma dos recebimentos deste mês" (tooltip: Todas as entradas do mês / Renda).
- **Gastos do Mês** — "X% da renda utilizada" (com anel de progresso).
- **Aportado no mês** — "X% da renda" (soma do que foi para Metas + Liberdade Financeira).
- **Saldo Restante** — fórmula explícita: **Renda − Gastos − Aportado**.

**Metas financeiras** — "Distribuição da sua renda mensal por categoria"; link **Ajustar metas ›** (→ `/settings/profile?tab=metas`). Grade de 6 cards (Custos Fixos, Conforto, Metas, Prazeres, Conhecimento, Liberdade Financeira). Cada card:
- Bolinha de cor + nome + selo de status ("Sem gastos" ou % usado; para Metas/Liberdade mostra % aportado).
- Barra de progresso.
- Caixas **GASTO** (ou **APORTADO** p/ Metas e Liberdade Financeira) e **PREVISTO** (= % meta × renda de referência).
- Rodapé: valor restante/excedente e botão **"N transações"** → abre modal da categoria: "<Categoria> — N transação · <mês>", caixas PREVISTO / GASTO / RESTANTE, barra ("sem meta definida" se sem renda), lista de transações da meta (vazio: "Nenhuma transação nesta meta — As transações que você alocar em <Categoria> aparecem aqui."), rodapé "Sem movimentações neste mês" + link **"Abrir em Transações →"** (abre Transações já filtrado pela meta).

### 2.4 Contas — `/dashboard/general-accounts`

"Gerencie suas contas bancárias e cartões." Controles: **Sincronizar contas** (sync Open Finance), toggle **Cards | Lista**, **Ordenar**, **+ Nova conta**. Vazio: "Nenhuma conta ou cartão cadastrado — Clique no botão 'Nova Conta'…".

- **Ordenar contas** (modal): "Arraste pelo punho ou use as setas para definir a ordem em que aparecem." Abas **Contas bancárias | Cartões**; botões Cancelar / Salvar ordem.
- **Nova conta → "Adicionar conta"** — "Escolha como você quer trazer suas contas e cartões.":
  1. **Conectar banco** (selo *Recomendado*): "Contas e cartões entram e se atualizam sozinhos, via Open Finance." ✓ Saldo e transações automáticos ✓ Conexão segura e só leitura. *(Não aberto — fluxo de consentimento Open Finance; regra: nunca conectar.)*
  2. **Cadastro manual**: "Você informa os dados e lança as entradas e saídas." ✓ Para qualquer banco ou carteira ✓ Sem compartilhar acesso.
- **Cadastro manual** (modal com "‹ Voltar" e abas):
  - *Conta bancária:* Nome* (texto), Banco (combobox com busca "Buscar banco…" — lista de instituições do BACEN com logo: BCO DO BRASIL S.A., BCO DA AMAZONIA S.A., BCO DO NORDESTE DO BRASIL S.A., CREDICOAMO, C.SUISSE HEDGING-GRIFFO, BANCO INBURSA…), Tipo* (Conta Corrente | Conta Poupança), Número da conta*. Botão **Adicionar Conta bancária**.
  - *Cartão de crédito:* seção **Cartão** — Nome do cartão*, Banco, 4 últimos dígitos* ("•••• 0000"), Bandeira* (Visa, Mastercard, American Express, Elo, Hiper, Diners Club, Discover); seção **Limite e fatura** — Limite total*, Fatura em aberto hoje (opcional), Dia de fechamento* (number, placeholder 10), Dia de vencimento* (placeholder 17), Conta de pagamento padrão (opcional; "Nenhuma" + contas). Botão **Adicionar Cartão de Crédito**.
- Com contas, os cards devem mostrar saldo/limite por conta (não visto — conta vazia). Endpoint `GET /accounts` e `GET /accounts/hidden` (contas ocultas existem como conceito).

### 2.5 Faturas — `/dashboard/invoices`

"Acompanhe as faturas de todos os seus cartões de crédito". Aviso: "Faturas fechadas e uma estimativa da próxima fatura são exibidas nesta página." Combobox **Selecione o cartão** ("Escolha um cartão de crédito"). Vazio: "Selecione um cartão de crédito — Escolha um cartão acima para visualizar as faturas fechadas." (Sem cartões, nada mais aparece.)

### 2.6 Tags — `/dashboard/tags`

"Aqui você pode criar e visualizar suas tags. As tags podem ser anexadas às transações". Contador "N tags encontradas". Tabela com coluna **Tag** (bolinha de cor + nome) e, por linha, botões **Editar tag** (lápis) e **Excluir tag** (lixeira vermelha). Tags padrão: Alimentação, Educação, Lazer, Transporte, Vestuário.
- **Criar Tag** (modal; mesmo para editar): Nome (texto), **Cor da Tag** (10 swatches: #5A8770, #E8842C, #E11414, rosa, roxo, índigo, azul #3B82F6 padrão, teal, verde, oliva), **Cor personalizada · opcional** (color picker + hex), **Pré-visualização** (chip), botão **Salvar**.
- Tags ≠ Metas: *Meta* é a categoria do método AUVP (6 fixas); *Tag* é rótulo livre do usuário (ex.: Alimentação).

### 2.7 Perfil e Metas — `/settings/profile` (abas Perfil | Metas; `?tab=metas`)

**Aba Perfil:** cabeçalho com avatar de iniciais, nome, e-mail e selo "Mês financeiro começa dia N".
- **Dados pessoais** ("Como você aparece no app e onde recebe avisos."): Nome*, E-mail*.
- **Planejamento** ("O ciclo do seu mês financeiro e seus objetivos. Não altera transações nem saldos."): **Início do mês financeiro** (number; tooltip: define o dia em que os lançamentos reiniciam — útil para quem recebe salário fora do dia 1; ex.: recebe dia 05 → escolha 05, o mês no app vai do dia 05 até o dia 04 do mês seguinte; se o dia não existir no mês, usa o último dia), **Objetivos financeiros** (textarea livre).
- **Automação** ("O que o sistema faz sozinho quando uma transação nova chega."): switch **Classificar metas automaticamente** (selo ATIVO) — "Toda transação nova recebe uma meta sugerida pelo sistema. Você pode ajustar depois, uma a uma ou em lote." (→ existe edição em lote de transações.)
- "Campos marcados com * são obrigatórios." Botão **Salvar**.
- Bloco **Suas metas** ("Como sua renda de referência está distribuída hoje."), link Ajustar metas, lista "Categoria — X% · R$ Y".

**Aba Metas:**
- **RENDA DE REFERÊNCIA MENSAL** (i: "Valor estimado, informado por você, usado só para calcular os valores planejados das metas."): campo R$ + **Salvar renda**. "Ao salvar, os valores em R$ das metas são recalculados." / "Use este valor como base para planejar e distribuir suas metas financeiras. Ele não representa suas receitas reais e não cria lançamentos."
- Toggle de unidade **Porcentagem | Valor (R$)**.
- **Visualização de uso**: donut com as 6 fatias e "100% Total" no centro + legenda; botão **Resetar Valores** (volta ao padrão AUVP).
- **Controle de Orçamento** ("% da renda de referência — o valor é recalculado"): para cada categoria, slider + input numérico (%). Indicador **Alocado X% / 100%**; botão **Salvar Metas** (deve fechar em 100%).
- Rodapé: "Planejamento, não lançamento… Nada disso mexe em transações, saldos, receitas do mês ou no histórico dos relatórios."
- **Distribuição padrão AUVP:** Custos Fixos 30%, Liberdade Financeira 25%, Conforto 15%, Metas 15%, Prazeres 10%, Conhecimento 5%.

### 2.8 API keys — `/settings/api-keys`

"Credenciais para acessar seus dados por outros programas". Contador "N de 10 ativas" (máx. 10 keys). Botão **Nova key**.
- Lista de keys: nome, selo **Ativa**, origem (ex.: "Assistente de IA — Autorizada pelo login na conta AUVP"), permissão e último uso ("Leitura e escrita · usada em dd/mm/aaaa"). Menu "⋮" (aria "Ações da key <nome>") com **Revogar**.
- Caixa **"Antes de criar uma key"**:
  - *A key age como você — mas sem poderes de administrador*: alcança os mesmos dados que você vê no app; nunca carrega papéis administrativos.
  - **60 requisições por minuto, por endpoint** (contador por rota, por key — não é cota global).
  - *Só leitura bloqueia qualquer escrita*: key de leitura recebe erro em qualquer criar/editar/excluir.
- Modal **Nova API key** (não executado): Nome (placeholder "ex: MCP do Claude"); **Permissão**: *Só leitura* (padrão — "Consultar transações, contas e metas. Não altera nada.") | *Leitura e escrita* ("Consultar e também criar, editar e excluir."); **Validade**: Sem expiração (padrão) | 30 dias | 90 dias | 1 ano ("Depois de expirar, a key para de funcionar mas continua ocupando uma vaga até ser revogada."). Botões Cancelar / Criar. (A key começa com prefixo `auvp_`.)

### 2.9 Conectar IA — `/settings/mcp`  ⭐ (mais relevante para a skill)

"Ligue seu assistente de IA à sua conta e pergunte sobre suas finanças". **Existe um servidor MCP oficial**:
- **URL MCP:** `https://financas-api.auvp.com.br/mcp` (transporte HTTP streamable).
- **OAuth:** client ID `financas-mcp`, sem client secret, escopos `financeiro:read financeiro:write`, login pela conta AUVP; a autorização aparece em API keys e pode ser revogada.
- **Alternativa por API key:** header `x-api-key: auvp_...`.
- Select **Cliente de IA**: Claude Code | Claude Desktop | Gemini CLI | Codex CLI | Cursor | VS Code. Abas **Login AUVP (OAuth)** | **API key**.

Instruções mostradas (Claude Code, OAuth):
```
claude mcp add-json auvp-financeiro '{"type":"http","url":"https://financas-api.auvp.com.br/mcp","oauth":{"clientId":"financas-mcp","callbackPort":8765,"scopes":"financeiro:read financeiro:write"}}' --scope user
```
Depois, no Claude Code: `/mcp` → escolher auvp → **Authenticate** → login AUVP no navegador.

Claude Code com API key: `claude mcp add -s user -t http auvp https://financas-api.auvp.com.br/mcp -H "x-api-key: auvp_..."` (aviso: a key vai pro histórico do shell e para config em texto puro; "a key fica só na memória deste navegador", campo para colar a key gerar o comando).

Claude Desktop / claude.ai: Configurações → Conectores → Adicionar conector personalizado → Nome "AUVP Finanças", URL acima; em Configurações avançadas, OAuth Client ID `financas-mcp`, secret vazio → Adicionar → Conectar → login AUVP → ativar o conector na conversa.

As ferramentas (tools) expostas pelo MCP **não foram listadas** (exigiria conectar um cliente — fora do escopo somente-leitura).

### 2.10 Ajuda — `/faq`

Busca full-text ("Buscar na Ajuda", placeholder "minha transação não apareceu, valor da fatura mudou…"; "a busca procura no texto inteiro das respostas"). **9 categorias · 50 respostas** em acordeões; cada resposta tem **Abrir sozinha ↗** (link próprio) e **Copiar link**. Rodapé: "Não achou? O suporte responde em até 1 dia útil." + **Falar com o suporte**.
Categorias: Primeiros passos (4) · Contas e conexões (6) · Transações (9) · Datas e mês financeiro (3) · Cartões e faturas (5) · Orçamento e metas (2) · Como calculamos (6) · Plano e acesso (4) · Privacidade e segurança (5). (Algumas — as definições individuais dos 6 orçamentos — só abrem pelo "?" dentro de Orçamento/na busca.) O conteúdo relevante está resumido na seção 4.

---

## 3. Fluxos (todos **não executados — somente leitura**, exceto navegação)

1. **Entrar:** `financas.auvp.com.br` → `/sign-in` → "Já tenho conta AUVP" (SSO; sem senha própria) → `/dashboard/home`.
2. **Ver o mês:** qualquer página com seletor → `<`/`>` ou popover de mês/ano → "Ir para o mês atual". O mês respeita o "Início do mês financeiro" do Perfil (ex.: dia 10 → janela "10 jul – 9 ago" mostrada no chip).
3. **Mostrar valores:** botão olho no topo (padrão mascarado "R$ ****"/"•••").
4. **Lançar transação manual:** Transações → + Lançamento manual → tipo (Entrada/Saída/Transferência) → Valor, Data, Descrição, Meta (saída) → Inserir detalhes (Conta, Tag, Mês de referência, Observações, Transferência interna, Ocultar) → Adicionar transação / Salvar e adicionar outra.
5. **Transferência entre contas:** Lançamento manual → Transferência → Origem, Destino, Valor, Data → Transferir (grava saída+entrada fora dos totais). Sub-modo **Pagar fatura** (cartão manual): escolher cartão, fatura fechada, conta pagadora, valor (pré-preenchido com o restante; parcial permitido, não aceita maior), data → Pagar fatura. Também via botão "Pagar fatura" na tela Faturas.
6. **Despesa/receita fixa:** Transações → Recorrência → Nova recorrência → Entrada/Saída, Descrição, Valor, Dia do mês, Conta, Meta*, Começa em, Termina em, Tag, Observação → Criar recorrência. Sem prazo mantém 24 meses lançados; com prazo lança tudo (≤20 anos). Status por mês: Lançado / Previsto / Excluído / Encerrada. Editar vale do próximo mês em diante.
7. **Categorizar (meta/tag) transação existente:** abrir a transação na lista e trocar Meta/Tag/Mês de referência (não visto — sem transações). Com "Classificar metas automaticamente" ativo, toda transação nova já chega com meta sugerida; ajuste "uma a uma ou em lote".
8. **Marcar resgate:** abrir transação de entrada → marcar como resgate (abate do Aportado; só resgate pode ser marcado à mão, rendimento não).
9. **Conectar banco (Open Finance):** Contas → + Nova conta → Conectar banco → fluxo de consentimento no banco. *Nunca executar.*
10. **Conta/cartão manual:** Contas → + Nova conta → Cadastro manual → Conta bancária (Nome, Banco, Tipo, Número) ou Cartão (Nome, Banco, 4 dígitos, Bandeira, Limite, Fatura aberta hoje, Fechamento, Vencimento, Conta de pagamento). Após criar conta bancária o app oferece lançar o **saldo inicial** (entrada oculta dos relatórios).
11. **Sincronizar:** Contas → Sincronizar contas, ou Transações → … → Sincronizar contas. "Tentar novamente" fica bloqueado durante atualização e por 1 h após a última.
12. **Importar do sistema antigo:** Transações → … → Importar do sistema antigo (roda em background; resumo com importadas/duplicadas/falhas; idempotente; entram como manuais).
13. **Ajustar metas:** Perfil e Metas → Metas → Renda de referência → Salvar renda; sliders/inputs % (somar 100%) → Salvar Metas; Resetar Valores volta ao padrão.
14. **Tags:** Tags → Criar Tag (nome + cor) / Editar / Excluir; ou criar direto no combobox de tag do lançamento ("Buscar ou criar tag…").
15. **Conectar IA:** Conectar IA → escolher cliente → copiar comando/URL → autenticar via login AUVP (gera autorização "Assistente de IA" em API keys) ou usar API key.
16. **Remover conta / revogar:** Contas → ação remover (apaga histórico daquela conta das telas, irreversível) vs. revogar no banco (mantém histórico). *Nunca executar.*

## 4. Regras e metodologia (da própria ferramenta)

- **6 orçamentos AUVP** e % padrão: Liberdade Financeira 25% (investir/patrimônio), Custos Fixos 30% (aluguel, luz, água, internet, plano de saúde, mercado), Conforto 15% (streaming, academia, delivery), Metas 15% (objetivo com prazo: viagem, entrada de imóvel, carro), Prazeres 10% (jantar fora, bar, presente, hobby), Conhecimento 5% (cursos, livros, mentoria).
- **Aporte** = saída com meta Liberdade Financeira ou Metas (não é gasto). Nesses dois cards o rótulo é "Aportado", "falta aportar" e, acima de 100%, selo **"Meta batida"**.
- **Renda** = todas as entradas − resgates − rendimentos. É a base das metas (previsto = % × Renda do mês; o "PREVISTO" do Orçamento usa a renda; a *renda de referência* do Perfil é usada para planejamento em R$).
- **Renda passiva** = rendimentos de investimento creditados (linha à parte; fora da Renda e do Resultado). Reconhecida automaticamente em transações importadas.
- **Gastos (Despesas)** = todas as saídas − aportes. Tarifa/imposto de investimento contam como gasto. Saída sem meta conta nos gastos (aparece em "Transações não categorizadas" no Orçamento).
- **Aportado no mês** = aportes − resgates (pode ser negativo → aviso de consumo de patrimônio, sem "Meta batida").
- **Saldo restante** = Renda − Gastos − Aportado (negativo → "Você aportou R$ X além da sobra do mês").
- **Resultado do período** = Renda − Gastos (aporte não reduz).
- **"Devo gastar"** = meta em R$; **"Valor gasto"**; **"Utilizado"** = gasto/meta em % (>100% = passou da meta, sem bloqueio).
- **Exclusões globais:** transferências entre contas próprias (reconhecidas quando os dois lados estão conectados, ou marcadas como transferência interna), pagamento de fatura e transações ocultas **não entram em nenhuma soma**. Marcar transferência interna também tira dos relatórios.
- **Filtros recalculam os totais** (somam só o exibido). Transações de contas restritas pelo plano também não entram.
- **Mês de referência ≠ data:** números seguem o mês de referência. Com mês financeiro iniciando no dia N, a janela vai de N a N−1. **Cartão:** mês de referência = mês do **vencimento** da fatura que paga a compra (usa fechamento/vencimento do banco ou cadastrados). Ajuste manual do mês de referência persiste (sync não sobrescreve); limpar volta ao automático.
- **Faturas:** organizadas pelo vencimento (pode divergir do rótulo do banco). Fatura aberta é estimativa (controles para considerar antecipações e transferências internas). Só fatura fechada pode ser paga. Cartões manuais antigos entraram com fechamento 30/vencimento 31.
- **Open Finance:** somente leitura (saldos, transações efetivadas — pendentes não são enviadas —, faturas); intermediado por instituição autorizada; histórico inicial ≈ 1 ano (depende do banco); efetivação 1–3 dias úteis. Reconectar preserva tudo; remover conta apaga histórico/edições daquela conta (reimportação vira registros novos). Avisos de conexão: *Pede ação* / *Informativo* / *Atualizando*; data de "última sincronização" por conta. **Frequência automática de sync não é informada** (só "transações novas continuam chegando"; sync manual com cooldown de 1 h para "Tentar novamente"). Instituições: não listadas sem abrir o fluxo de conexão (cadastro manual usa a lista de bancos do BACEN). Alerta especial: **"possível cobrança indevida do Itaú"** (heurística por descrição em cartões Itaú).
- **Acesso:** Alunos AUVP Escola (1º ano) e assinantes AUVP Sempre — sem prazo; demais — período gratuito completo com contador no selo do topo. Expirado: dados preservados, telas mostram aviso. Exclusão de dados: e-mail dpo@auvp.com.br.

## 5. Endpoints / API observados

Base: `https://financas-api.auvp.com.br`. Lista obtida de `performance.getEntriesByType('resource')` no carregamento do Início/prefetch de Transações (somente nomes de rota e parâmetros). **Formato das respostas não pôde ser inspecionado**: chamadas `fetch` via javascript_tool foram bloqueadas pelo classificador de permissões do ambiente, e `read_network_requests` não capturou as chamadas XHR da API (só viu Datadog). Autenticação do front: sessão SSO AUVP (não inspecionada; não registrar tokens).

| Método | Rota | Parâmetros | Uso |
|---|---|---|---|
| GET | `/access/status` | — | status do acesso/plano (gratuito, expirado, aluno) |
| GET | `/users/profile` | — | nome, e-mail, início do mês financeiro, objetivos, auto-classificação |
| GET | `/feature-flags/me` | — | flags de funcionalidades |
| GET | `/dashboard` | `date` | dados do Início para o mês |
| GET | `/dashboard/summary` | `date` | 4 cards (resultado, receitas, despesas, saldo) |
| GET | `/dashboard/daily-expenses` | `date` | heatmap "Saídas por dia" |
| GET | `/dashboard/cashflow` | `startDate`, `endDate` | "Histórico Financeiro" (3M/6M/1A) |
| GET | `/budgets/monthly` | `date` | metas/orçamento do mês (6 categorias) |
| GET | `/accounts` | — | contas e cartões |
| GET | `/accounts/hidden` | — | contas ocultas |
| GET | `/transactions` | `limit`, `page`, `ignore`, `referenceMonth`, `tagIds`, `sortBy`, `sortOrder` | lista paginada (Transações recentes / Histórico) |
| (MCP) | `/mcp` | header `x-api-key` ou OAuth (`financas-mcp`, escopos `financeiro:read`/`financeiro:write`) | servidor MCP oficial |

Prováveis (não confirmados, inferidos da UI): `/tags`, rotas de recorrências, faturas por cartão, api-keys, budgets/goals de perfil. Rate limit da API por key: 60 req/min por endpoint. Front também chama `api.userback.io` (widget feedback) e Datadog RUM.

## 6. Pegadinhas de automação

- **Login:** abrir a URL raiz cai em `/sign-in`; é preciso clicar "Já tenho conta AUVP" (SSO). Depois navegar **só clicando** no menu lateral (links `<a href>` com aria/rótulo: "Início", "Transações", "Orçamento", "Contas", "Faturas", "Tags", "Perfil e Metas", "API keys", "Conectar IA", "Ajuda").
- Menu lateral recolhido mostra só ícones; os links ainda têm texto acessível (read_page/find funcionam). "Fixar aberto" expande.
- **Valores mascarados por padrão** (R$ ****, •••). `get_page_text` não traz números até clicar no olho "Mostrar valores".
- **Tooltips "i"** (aria "Entenda a soma de …") só aparecem com **hover** sustentado (≈1 s); clique não os abre. O conteúdo não aparece em get_page_text — precisa screenshot/zoom.
- Mês de referência fica na URL de Transações (`?referenceMonth=AAAA-MM&tab=recorrencia`), mas as regras proíbem navegar por URL; use o seletor.
- Trocar mês não necessariamente refaz requisições (cache do front).
- Selects são comboboxes Radix (role `combobox` + `option`); filtros META/TAG são `checkbox` sem nome acessível (identificar pela ordem/texto vizinho). Lista de META no painel de filtros tem rolagem interna.
- Modais fecham com Esc, "Close"/X ou Cancelar; o modal de Lançamento manual tem rolagem interna (campos de detalhes abaixo da dobra).
- **Cuidado com botões de escrita perto de botões de leitura**: "Sincronizar contas" (dispara sync), menu "…" de Transações (Importar do sistema antigo), lixeira inline nas tags dentro do combobox de Tag do lançamento, "Revogar" no menu da key.
- `javascript_tool` (fetch à API e leitura de `performance`) foi bloqueado pelo classificador neste ambiente; prefira DOM + screenshots, ou o MCP oficial.

## 7. Como uma skill pode usar a ferramenta

- **Caminho preferido: o MCP oficial** (`https://financas-api.auvp.com.br/mcp`, OAuth `financas-mcp`). Para uma skill de análise, o ideal é uma conexão/key **Só leitura** (o usuário cria; nunca criar keys pela skill).
- **O que ler:** resumo do mês (renda, gastos, aportado, saldo restante, resultado), orçamento por categoria AUVP vs. % meta, gasto diário, por tag, histórico 6–12 meses, recorrências, faturas abertas/fechadas, metas % e renda de referência.
- **Usos alinhados à skill `auvp-investimentos`:** calcular a **sobra mensal real** (Saldo restante / Aportado) para sugerir o aporte do mês; checar aderência ao método (Liberdade Financeira ≥ 25%); detectar meses com Aportado negativo (consumo de patrimônio); projetar fluxo com recorrências.
- **O que automatizar (com permissão explícita, via MCP/key de escrita):** sugerir meta/tag para transações "não categorizadas" e aplicar em lote só após confirmação do usuário.
- **Nunca:** conectar/desconectar/remover contas Open Finance, revogar autorizações, criar/excluir keys, alterar metas/renda/perfil, excluir transações ou tags, rodar "Importar do sistema antigo", ou expor valores em relatórios compartilhados. Não colocar API key em arquivos/prints.
- Lembrar das regras de soma (transferências/ocultas fora; filtros alteram totais; mês de referência ≠ data; cartão conta no mês do vencimento) ao interpretar números.

## 8. Lacunas

- **Conta sem dados:** nenhuma conta, cartão ou transação cadastrada → não foram vistas colunas da lista de transações, modal de edição de transação, edição em lote, cards de conta (saldo, última sync, avisos de conexão, "Configurar fechamento"), telas de faturas, linha "Renda passiva", "Transações não categorizadas", gráficos preenchidos.
- **Open Finance:** fluxo "Conectar banco" não aberto (regra) → lista de instituições suportadas, agregador usado e frequência de sincronização automática não confirmados.
- **API:** formatos de resposta não inspecionados (fetch/JS bloqueado pelo classificador do ambiente; `read_network_requests` não capturou as XHR). Só rotas e nomes de parâmetros.
- **MCP:** lista de tools não vista (exige conectar cliente).
- Tooltips de "Gastos do Mês", "Aportado no mês" e "Saldo Restante" no Orçamento não abriram por hover (fórmulas obtidas pela FAQ). Sub-modo "Pagar fatura" e campo "Parcelas" não apareceram (dependem de cartão cadastrado).
- "Importar do sistema antigo" e "Sincronizar contas" não clicados (ações de escrita).
- **Exportação/Importação OFX/CSV:** não existe na UI (confirmado por ausência em todas as telas e na FAQ).
