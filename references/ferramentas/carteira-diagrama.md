# Ferramentas AUVP — Carteira (Diagrama do Cerrado) — mapeamento

Mapeado em 2026-12-08 via Claude in Chrome (somente leitura). Valores do usuário omitidos (R$ X).

## Sumário

- 1. Visão geral
- 2. Home (`/home`)
- 3. Carteira (`/carteira`) — Diagrama do Cerrado
  - 3.1 ATIVOS
  - 3.2 METAS ("Metas de Investimento", âncora `#metas`)
  - 3.3 APORTAR ("Novo Aporte", âncora `#novo-aporte`)
  - 3.4 PERGUNTAS (âncora `#perguntas`)
  - 3.5 MAPA (âncora `#mapa`)
- 4. Ferramentas (`/ferramentas`)
  - 4.1 Primeiro Milhão (executado com os valores já preenchidos — cálculo 100% no navegador, nenhuma requisição de rede)
  - 4.2 Ativos vs Passivos (não executado)
- 5. Orçamento Doméstico (`/orcamento-domestico`) — resumo (fora do foco)
- 6. FAQ (`/faq`, também `/faq?categoria=carteira|ferramentas`)
- 7. Metodologia consolidada (pela própria ferramenta)
- 8. Importação / sincronização / histórico
- 9. Endpoints observados (backend `https://ferramentas-backend.auvp.com.br`)
- 10. Pegadinhas de automação
- 11. Como uma skill pode usar
- 12. Lacunas

## 1. Visão geral

- URL base (front): `https://ferramentas.auvp.com.br/` — SPA (React). Backend: `https://ferramentas-backend.auvp.com.br`.
- Entrada: abrir `https://ferramentas.auvp.com.br/` → tela de boas-vindas com foto + botão **"Continuar como <nome>"** (e "Sair") → cai em `/home`. A partir de minha.auvp.com.br: menu do topo → "Carteira" (o link do topo aponta para `https://ferramentas.auvp.com.br/`).
- Barra superior (comum a todos os produtos AUVP): Aulas, Comunidade, HUB AUVP, Lives, Minhas Finanças, Analítica, PIAR, Carteira, Suporte, botão Perfil (ícone de pessoa).
- Menu lateral esquerdo (ícone + rótulo): **Home** (`/home`), **Carteira** (`/carteira`), **Orçamento Doméstico**, **Ferramentas**, **FAQ** (`/faq`). No rodapé do menu: "Precisa de ajuda?", botão **"Alternar tema"** (sol/lua) e **Sair**.
  - Os itens do menu lateral não aparecem como `link`/`button` no `read_page` interativo; clicar por coordenada/screenshot ou `find` com o texto.

## 2. Home (`/home`)

- Título "Home" + seletor de moeda (bandeira BR "BRL" / bandeira EUA "USD") no canto superior direito.
  - ATENÇÃO: o seletor de moeda **grava preferência** no servidor (PATCH `/users/<id>` com `preferences.currency`, toast "Dados atualizados com sucesso!"). E ele apenas troca o símbolo (R$ → US$) sem converter o valor (mesmo número). Não usar. (Durante o mapeamento foi clicado uma vez por engano e revertido para BRL logo em seguida.) O botão "Alternar tema" provavelmente também grava `preferences.theme`.
- Card **Carteira** (ícone "i" com tooltip: o gráfico mostra a "saúde" da diversificação macro; objetivo é evitar concentração excessiva numa única classe, protegendo o capital contra oscilações específicas de um setor).
  - Gráfico de rosca com total no centro ("R$ X", legenda "Total").
  - Legenda com % atual por classe (7 classes): Ações Internacionais, Ações Nacionais, Fundos Imobiliários, REITs, Criptomoedas, Renda Fixa, Renda Fixa Internacional. Formato "Classe(NN.NN%)".
- Card **Histórico de orçamento doméstico**: gráfico de barras mensal (eixo 02/2026…12/2026) com séries **Gastos** e **Renda** (dados do módulo Orçamento Doméstico).
- Banner "Comunidade AUVP — Compartilhe sua opinião sobre os produtos — Acessar"; player do Spotify embutido (podcast AUVP); rodapé "Ferramentas AUVP".

## 3. Carteira (`/carteira`) — Diagrama do Cerrado

Faixa amarela no topo: "Essa é a nova versão do Diagrama do Cerrado, se encontrar algum erro nos avise aqui" (link "aqui" → `https://sard.ink/auvp-atendimento`).

**Importante: é UMA página longa.** As "abas" ATIVOS / METAS / APORTAR / PERGUNTAS / MAPA são `button`s que apenas rolam até a seção (âncoras `#ativos`?, `#metas`, `#novo-aporte`, `#perguntas`, `#mapa` aparecem na URL). Todo o conteúdo de todas as seções já está no DOM: um único `get_page_text` devolve a tabela de ativos, metas, aporte, perguntas do tipo selecionado e o mapa.

Cada seção tem um ícone "?" ao lado do título; o tooltip é sempre "Dúvidas? Veja as perguntas frequentes" (link para `/faq?categoria=carteira`).

### 3.1 ATIVOS
- Título "Ativos" + subtítulo "Gerencie os ativos que você possui"; seletor de moeda BRL/USD (mesmo do Home — grava preferência; não clicar).
- Campo **Pesquisar** (textbox, placeholder "Pesquisar") — filtra a tabela por texto.
- Botão **Adicionar ativo** (abre modal; ver fluxo 3.1.2).
- **Chips de filtro por classe** (um ativo por vez): Todos, Ações Internacionais, Ações Nacionais, Fundos Imobiliários, REITs, Criptomoedas, Renda Fixa, Renda Fixa Internacional (cada classe tem uma cor fixa, igual à do gráfico).
- **Tabela "Lista de Ativos"** (container com rolagem interna própria — rolar a página não rola a tabela; use DOM/`get_page_text`):

| Coluna | Ordenável | Tooltip (texto da ferramenta) |
|---|---|---|
| Tipo | sim (▲/▼) | "Classificação do investimento (Ações, FIIs, Renda Fixa, etc.). Isso ajuda o sistema a organizar sua diversificação e a comparar se você está respeitando sua estratégia de alocação por categoria." O badge de tipo em cada linha tem tooltip descritivo da classe (abaixo). |
| Ticker | sim | "O código de negociação do ativo na Bolsa (ex: VALE3, HGLG11). É através dele que buscamos as cotações atualizadas para manter seu patrimônio em dia." Para Renda Fixa mostra o **Nome** livre. |
| Valor atual | sim | "Representa o valor total que você possui hoje neste ativo (Preço de Mercado x Quantidade). É o valor real que seria obtido em caso de venda imediata." Formato "R$ 1.234,56" (verde). |
| Percentual(%) p/ tipo | não | "Indica quanto este ativo representa dentro da classe dele. Por exemplo: se você tem R$ 100 em Ações e R$ 10 são de PETR4, o percentual por tipo será 10%." Formato "35.42%". |
| Nota | não | "O coração do Diagrama do Cerrado. Atribua uma nota de 0 a 10 baseada na qualidade e confiança que você tem no ativo. O sistema usará essa nota para calcular a prioridade dos seus próximos aportes." Na prática é inteiro e pode ser **negativo** (ex.: -1 = mais NÃOs que SIMs). |
| Quantidade | não | "O número total de unidades que você possui. Lembre-se de atualizar este campo sempre que realizar uma nova compra ou venda." Decimal com ponto (ex.: 0.033). Renda Fixa = 1. |
| Ultima atualização | não | "Data e hora da última atualização dos dados do ativo". Formato en-US `MM/DD/YYYY, h:mm:ss AM/PM`; "N/A" se nunca editado. |
| Ação | — | "Aqui você encontra os controles para modificar os dados de um ativo já cadastrado ou removê-lo da sua listagem." Botão **Editar**. |

- Ordenação padrão observada: por Tipo (alfabético) e, dentro do tipo, por valor desc.
- Tooltips dos badges de classe:
  - Ações Internacionais: "Ações de empresas listadas em bolsas de valores no exterior (ex: NYSE, NASDAQ)."
  - Ações Nacionais: "Ações de empresas listadas na bolsa de valores brasileira (B3)."
  - Fundos Imobiliários: "Fundos de investimento negociados em bolsa que investem em imóveis ou títulos ligados ao setor imobiliário (FIIs)."
  - Criptomoedas: "Ativos digitais descentralizados baseados em tecnologia blockchain (ex: Bitcoin, Ethereum)."
  - Renda Fixa: "Títulos de dívida com rentabilidade previsível, como Tesouro Direto, CDBs, LCIs e LCAs."
  - (REITs e Renda Fixa Internacional: sem linha na carteira atual, tooltip não visto.)
- Coluna direita: card **Carteira** (mesmo gráfico de rosca do Home: total "R$ X" e % atual por classe; tooltip "saúde da diversificação macro…").
- Rodapé da seção: "* Atenção! Apenas ativos que possuem nota maior que 0 serão considerados no cálculo do diagrama." → ativos com nota ≤ 0 não recebem aporte (e provavelmente não entram nos pesos).

#### 3.1.1 Tipos de ativo aceitos (dropdown "Tipo de investimento")
Opções, na ordem: **Ações Internacionais, Ações Nacionais, Fundos Imobiliários, REITs, Criptomoedas, Renda Fixa, Renda Fixa Internacional** (placeholder "Selecione"). São as mesmas 7 classes de metas. Não existe ETF, BDR, fundo de investimento, previdência, FIAGRO ou ouro como tipo próprio.

#### 3.1.2 Modal "Adicionar ativo" (não executado — somente leitura)
Campos mudam conforme o tipo:

| Tipo | Campos |
|---|---|
| Ações Nacionais, Ações Internacionais, Fundos Imobiliários, REITs | Ticker (Código) (texto, placeholder "Ex: PETR4"; ao digitar, aparecem **chips de sugestão** abaixo, ex.: "WEG" → `WEGE3`, `WEGE3F.SA`; para Ações Internacionais "WEG" → `WEGZY`) e Quantidade (number, placeholder "Ex: 10,25"). Sem campo de nota: o checklist é respondido depois em Editar. |
| Criptomoedas | Ticker (com sugestões), Quantidade, **Nota de força** (número manual, placeholder "Ex: 10"). |
| Renda Fixa, Renda Fixa Internacional | **Nome** (texto livre), **Alocado em** (instituição, placeholder "Ex: AUVP Investimentos"), **Valor Atual** (moeda, "R$ 0,00" — também em RF Internacional), **Nota de força** (manual, "Ex: 10"). Sem quantidade/cotação: o valor é digitado. |

Botão **Adicionar** (grava; POST — não clicado) e X para fechar. Ao trocar o tipo, o texto digitado no ticker é mantido. O formulário permanece aberto após adicionar (permite vários em sequência — fonte: mapeamento anterior).

Passo a passo (para uma skill, quando o usuário pedir): Adicionar ativo → clicar no dropdown → escolher tipo → digitar ticker → clicar no chip exato (preferir o sem ".SA"/"F") → Quantidade → Adicionar. Ativo nasce com nota 0 (ações/FIIs).

#### 3.1.3 Modal "Editar ativo"
- **Ações (nac./int.) e FIIs/REITs**: Tipo de investimento (desabilitado), Ticker (desabilitado), **Quantidade** (editável). Três caixas: **Pontos positivos** (nº de SIM), **Pontos negativos** (nº de NÃO), **Pontuação final** (= positivos − negativos). Ex.: 11 perguntas com 9 SIM/2 NÃO → 7; FII com 6 SIM → 6. Depois, um toggle SIM/NÃO por pergunta do checklist do tipo (ações usam "Diagrama do cerrado" — 11 perguntas; FIIs usam "Investimentos imobiliários" — 6). Nota máxima = nº de perguntas; mínima = −nº.
- **Renda Fixa (e RF Internacional, Cripto)**: Tipo (desabilitado), Nome, Alocado em, Valor Atual, **Nota de força** (número digitado — não há checklist).
- Botões no rodapé: **Remover** (vermelho — NUNCA) e **Atualizar e fechar** (grava). X fecha sem salvar.
- Pegadinha conhecida: os `input[type=checkbox]` dos toggles não refletem o estado visual — conferir por screenshot; esperar ~2 s após o último clique antes de "Atualizar e fechar".

### 3.2 METAS ("Metas de Investimento", âncora `#metas`)
- Subtítulo "Edite os itens abaixo para ajustar suas metas."
- Caixa "Seu perfil de investidor: **<Conservador|Moderado|Arrojado>**" — vem do PIAR (GET `/users/classification`).
- Bloco "Perfil de investimento": "Defina aqui o destino do seu dinheiro. Cada porcentagem ajustada aqui mudará o cálculo do seu Diagrama. Certifique-se de que a soma de todas as classes seja 100% para que o sistema consiga equilibrar sua carteira."
- Três cards clicáveis (div com onClick, cursor pointer — **presets**; não clicados, pois provavelmente sobrescrevem os sliders):
  - Conservador — "Foco em proteção do patrimônio e liquidez, com a maior parte do capital em investimentos mais seguros."
  - Moderado — "Busca o equilíbrio perfeito entre segurança e crescimento, dividindo o risco entre renda fixa e variável."
  - Arrojado — "Foco na multiplicação de capital a longo prazo, assumindo maior volatilidade em busca de retornos expressivos."
- Esquerda: "Total: NN%" + rosca das metas + legenda "Classe (NN%)".
- Direita: 7 sliders (`div[role=slider]`, `aria-valuemin=0`, `aria-valuemax=100`, `aria-valuenow`=%, passo 1, sem aria-label — identificar pela ordem/título acima): Ações Internacionais, Ações Nacionais, Fundos Imobiliários, REITs, Criptomoedas, Renda Fixa, Renda Fixa Internacional. Rótulo do valor acima do polegar e "0%"/"100%" nas pontas.
- Botões **Resetar valores** e **Salvar** (grava em `investimentGoals`; não clicados). Toast de sucesso: "Metas atualizadas com sucesso".

### 3.3 APORTAR ("Novo Aporte", âncora `#novo-aporte`)
- Texto: "Quanto você vai investir? Coloque aqui seu aporte deste mês. **O valor salvo é o último aporte que foi realizado.**"
- Campo **Valor do investimento** (moeda, "R$ 0,00") + botão **Calcular**.
- NÃO executado: o texto indica que o valor é **salvo** (registra o "último aporte"), logo Calcular grava no servidor. Por regra (qualquer dúvida → não executar) o resultado não foi visto.
- Como calcula (pelos textos da tela): metas % por classe (METAS) × patrimônio + aporte → diferença para o ideal de cada classe; dentro da classe, a **Nota** "calcula a prioridade dos seus próximos aportes"; ativos com nota ≤ 0 são ignorados. A fórmula exata (ex.: peso proporcional à nota, ideal por ativo = meta da classe × nota/Σnotas) não é exibida — lacuna. O `carteira.py` local replica isso; usar a AUVP só para conferência.

### 3.4 PERGUNTAS (âncora `#perguntas`)
- Subtítulo: "Adicione perguntas que deverão ser feitas quando você adicionar um ativo em sua carteira."
- Controles: campo Pesquisar; **Restaurar padrões** (volta ao checklist padrão — grava; não clicado); **Usar modelo** (não clicado — pode aplicar modelo); "Tipo de diagrama" com 2 chips: **Diagrama do cerrado** (azul) e **Investimentos imobiliários** (verde) — trocar o chip só muda a lista exibida.
- Tabela: Critério | Pergunta | Ação (Editar). Botão **Adicionar pergunta** → modal com **Critério** (placeholder "Ex: CAGR") e **Pergunta** (placeholder "Ex: Tem um crescimento de receitas (Ou lucro) superior a 5% nos últimos 5 anos?") + **Salvar**. Editar → modal "Editar pergunta" com os mesmos campos + **Excluir pergunta** + **Salvar**. (Nenhum salvo.)
- As perguntas são por usuário (`diagramQuestions` no documento do usuário: `{criterias, question, diagram}`).

#### Checklists padrão
- **Diagrama do cerrado** (ações nacionais e internacionais), 11 critérios: ROE, CAGR, Dividendos, Tecnologia e pesquisa, Tempo de mercado, Vantagens competitivas (liderança), Perenidade do setor, Tamanho (blue chip), Governança, Independência (estatal/cliente único), Pouco endividada (Dív.Líq./EBITDA).
- **Investimentos imobiliários** (FIIs e REITs), 6 critérios: Localização, Propriedades, P/VP (acima de 1,5 descarta), Dividendos, Dependência (inquilino/imóvel único), Setor (yield vs. pares).
- O texto completo é do usuário e pode ter sido editado: leia ao vivo com `__auvpD.carteira().perguntas` e guarde em `carteira/config.json` (`checklist_acoes`, `checklist_fiis`). Cripto, Renda Fixa e RF Internacional não têm checklist: nota de força manual.

### 3.5 MAPA (âncora `#mapa`)
- "Mapa — Verifique a baixo a saúde financeira de cada Pais."
- Campo "Buscar por país ou índice..." (Enter destaca o país e escurece os demais).
- Mapa Leaflet (tiles CARTO com marca d'água "API KEY REQUIRED"; zoom +/−). Países coloridos por risco soberano: verde = "AA (Alta Qualidade)" (ex.: EUA), laranja = "Médio Risco" (ex.: Brasil), vermelho = alto risco (provável), azul (ex.: Canadá — não confirmado, provavelmente AAA), cinza = sem dados.
- Clicar num país abre painel à direita: nome + selo de risco, e 3 sub-abas:
  - **Índices**: Principal Índice (ex.: Ibovespa / S&P 500), "Nome internacional", "Classificações de Risco" S&P / Moody's / Fitch (ex.: Brasil BB / Ba2 / BB-; EUA AA+ / Aaa / AAA).
  - **Empresas**: lista de grandes empresas com ticker e setor (ex.: Petrobras PETR4 · Energia; Vale VALE3 · Mineração; Itaú Unibanco ITUB4 · Bancário; Bradesco BBDC4 · Bancário…).
  - **ETFs**: ETFs para exposição ao país (ex.: Brasil → EWZ "ETF Americano").
- Dados estáticos do front: `/dados/paises_dados_completos_final.csv` e `/dados/world-countries.json` (GeoJSON, 177 países). Existe também a rota `/mapa` no build (provavelmente a mesma tela isolada).

## 4. Ferramentas (`/ferramentas`)
Duas "abas"-âncora na mesma página: **PRIMEIRO MILHÃO** e **ATIVOS VS PASSIVOS** (tooltip "?" → `/faq?categoria=ferramentas`). Seletor BRL/USD no topo (grava preferência — não usar). Não há outras calculadoras (juros compostos, aposentadoria, renda fixa, IR etc. **não existem** nesta ferramenta; ver Analítica para simulador de rentabilidade).

### 4.1 Primeiro Milhão (executado com os valores já preenchidos — cálculo 100% no navegador, nenhuma requisição de rede)
- "Preencha os campos para saber quando você terá o valor desejado."
- Campos: **Rendimento anual** (number, % a.a., placeholder "13,00%"), **Rendimento mensal** (somente leitura, derivado: (1+a)^(1/12)−1, ex.: 8% a.a. → 0,64% a.m.), **Valor inicial** (R$), **Valor desejado** (R$), botão **Calcular**.
- Resultado 1 — tabela: linhas = aportes mensais fixos pré-definidos (R$ 50, 100, 200, 300, 400, 500, 1.000, 2.000, 3.000, 5.000, 10.000, 15.000, 20.000, 30.000, 50.000); colunas = 10, 15, 20, 25, 30, 35, 40 anos; células = montante futuro (juros compostos mensais, valor inicial + aportes). Células em **verde** quando ≥ Valor desejado.
- Resultado 2 — gráfico de linhas (uma série por aporte, eixo X 10–40 anos, eixo Y em R$, tooltip "Em N anos" com todos os valores; legenda clicável por série).
- Conferência: 8% a.a., inicial R$ 10.000, aporte R$ 50 → 10 anos ≈ R$ 30.595 (bate com VF mensal).

### 4.2 Ativos vs Passivos (não executado)
- "Preencha com suas rendas e despesas para descobrir como está sua saúde financeira."
- Card **Patrimônio Líquido** (R$, vermelho se ≤ 0) = Ativos − Passivos.
- Card **Ativos** (total verde) com grupos e botão "+" cada: Contas a receber, Investimentos, Disponibilidade, Passivo de valor.
- Card **Passivos** (total vermelho) com grupos e "+": Passivo circulante, Não circulante.
- Os itens ficam em `assetsLiabilities` no documento do usuário (vazio hoje) → o "+" provavelmente grava; não clicado. **Não é ligado à carteira** do Diagrama.

## 5. Orçamento Doméstico (`/orcamento-domestico`) — resumo (fora do foco)
Âncoras ORÇAMENTO DOMÉSTICO e MINHAS METAS. Seletor de mês ("Dezembro/2026"), campo **Renda do mês**; card Gastos (rosca por categoria, vazio = "Você não possui gastos cadastrados"); **Resumo** (Budget | Valor Gasto | Devo gastar | Utilizado | Total) para 6 categorias: Custos fixos, Conforto, Metas, Prazeres, Liberdade financeira, Conhecimento; totais "Total gastos / Total a gastar / Utilizado"; card Metas (% por categoria + Editar). Abaixo, ícones por categoria (casa, carro, alvo, taça, $, capelo) com lista "Custo | Valor Gasto" e formulário "Adicionar custo" (Nome, Valor, Adicionar). **Auto Preenchimento** ("Preencher", "Ver gastos") para gastos recorrentes. "Minhas Metas": 6 sliders que somam 100% + Resetar valores/Salvar. Dados em `costs`, `defaultCosts`, `incomes`, `goals` do usuário. O usuário usa o produto separado Minhas Finanças (financas.auvp.com.br) para isso.

## 6. FAQ (`/faq`, também `/faq?categoria=carteira|ferramentas`)
Acordeões: **Minha carteira**, **Orçamento Doméstico**, **Ferramentas**; rodapé "Suporte AUVP" (WhatsApp + QR code). Textos relevantes (resumo fiel):
- **Como o Diagrama sugere seus aportes? (Guia Rápido)**: 1) análise fora da ferramenta (Mód. 4 – Aula 7); 2) cadastrar ativos; 3) dar nota — "A nota define a prioridade dentro da mesma classe… a que tiver a nota maior receberá aportes primeiro"; 4) metas por classe; Regra de Ouro: soma = 100%; meta numa classe sem ativo com nota "trava" o Diagrama; 5) "Novo Aporte" cruza Carteira × Metas e sugere o ativo mais "atrás".
- **Como realizar o seu aporte – passo a passo** (algoritmo oficial):
  1. identifica a **classe com maior "vácuo"** entre % atual e % meta;
  2. dentro dessa classe consulta as **notas** (maiores priorizadas);
  3. sugere a compra do **ativo de maior nota da classe mais desbalanceada**.
- **Quantidade 0**: "ativos com quantidade 0 não irão receber indicação de aporte, pois todo número multiplicado por 0 é 0" → ativo da watchlist (qtd 0) nunca é sugerido; para entrar no aporte precisa ter ao menos 1 unidade.
- **Sem nota**: só nota > 0 entra no cálculo.
- **Sugestão não aparece**: checar soma 100%, meta sem ativo com nota, ativos sem nota, quantidade 0.
- **Simulação vai para a corretora AUVP Capital?** Não — "é apenas para você ter uma referência"; confirmar o aporte não envia ordem.
- Ativo não encontrado na busca → pedir inclusão ao suporte. Alterações cadastrais → suporte (`https://sard.ink/auvp-atendimento`). Uso gratuito por 1 ano da AUVP Escola; depois plano "AUVP Para sempre". Conta individual, sem subcontas.
- **Usar modelo** (PERGUNTAS): "carteira > diagramas, selecione o diagrama… aplicar no botão 'Usar modelo'" → aplica o checklist-modelo do tipo (grava).
- Ferramentas: Primeiro Milhão serve "para saber quando você terá o valor desejado e quanto irá precisar aportar"; Ativos e Passivos para ver o patrimônio a partir de bens/direitos e obrigações.

## 7. Metodologia consolidada (pela própria ferramenta)
- **Nota de ações/FIIs/REITs** = nº de SIM − nº de NÃO no checklist do tipo (ações: 11 perguntas → −11…11; FIIs/REITs: 6 → −6…6). O texto da UI fala em "0 a 10", mas o cálculo real é o saldo de pontos.
- **Nota de Cripto/RF/RF Internacional** = "Nota de força" digitada.
- **Valor atual** = preço de mercado × quantidade (cotação buscada pelo ticker no backend; ações internacionais convertidas em R$ com `/config/dollar-quote`). RF: valor digitado (não atualiza sozinho).
- **% atual por classe** (Home e card Carteira) = valor da classe ÷ total. **% p/ tipo** = valor do ativo ÷ valor da classe.
- **Aporte**: classe com maior déficit (meta% − atual%) → ativo de maior nota (>0) e quantidade (>0) dessa classe. Rodapé: "Apenas ativos que possuem nota maior que 0 serão considerados no cálculo do diagrama". O formato exato da saída (um ativo só, ou distribuição em R$ por vários ativos) não foi observado.
- **Perfil** (Conservador/Moderado/Arrojado) vem do PIAR e oferece presets de metas.

## 8. Importação / sincronização / histórico
- **Não há** importação de planilha, integração B3/CEI, Open Finance nem sincronização com corretora em nenhuma tela. Tudo é manual (ticker + quantidade, ou valor para RF). O único "automático" é a cotação por ticker.
- **Não há** histórico de rentabilidade, evolução patrimonial, proventos nem gráfico temporal da carteira. O único histórico é "Histórico de orçamento doméstico" (gastos × renda por mês) no Home. A coluna "Ultima atualização" é a única marca temporal por ativo.
- Configurações: só preferências (moeda BRL/USD e tema claro/escuro), alteradas por clique e gravadas imediatamente. Menu Perfil (topo) mostra nome/e-mail e "Sair". Rotas do build não expostas no menu: `/admin`, `/aulas`, `/login`, `/mapa`, `/perfil` (não visitadas — navegação só por clique).

## 9. Endpoints observados (backend `https://ferramentas-backend.auvp.com.br`)
Autenticação via token do app (não é cookie simples; `fetch` manual não foi usado). Front é Next.js (`window.__BUILD_MANIFEST`).

| Método | Rota | Quando | Resposta (formato) |
|---|---|---|---|
| GET | `/config` | boot | config do app |
| GET | `/auth/me` | boot e a cada página | **documento inteiro do usuário**: `_id, name, email, patrimony:number, createdAt, role, active, migrated, ssoId, avatar, preferences{theme,language,currency}, activeModules[3], products[2], costs[{_id,createdAt,monthAndYear,…}], defaultCosts[], incomes[{monthAndYear,value}], goals[{type,value}]` (6 categorias do orçamento), `investimentGoals[{type,value}]` (7 metas da carteira), `assetsLiabilities[]`, `diagramQuestions[{_id,criterias,question,diagram}]` (17), `assets[{_id,type,name,assetId,amount,value,strength,diagramResponses[…],updatedBy,updatedAt}]`. É a fonte de tudo da carteira: `amount`=quantidade, `value`=valor atual, `strength`=nota, `diagramResponses`=respostas do checklist. |
| GET | `/users/classification` | /carteira | `{email, classificacao}` (perfil PIAR) |
| GET | `/assets/sugestions?type=<tipo>&search=<texto>` | digitar ticker em Adicionar ativo | `[{_id,name,value(preço),type,createdAt,updatedAt,__v,ForceStrength?}]` (até 5) |
| GET | `/assets/<assetId>/force-strength` | abrir Editar ativo | `{strength:number}` |
| GET | `/config/dollar-quote` | Carteira/Adicionar | `{dollarQuote:number}` |
| PATCH | `/users/<userId>` | trocar moeda (e provavelmente tema) | body `{preferences:{theme,language,currency}}` → devolve o usuário inteiro. **Grava.** |
| (não observados) | POST/PATCH/DELETE de ativos, metas, perguntas, aporte | botões Adicionar / Atualizar e fechar / Remover / Salvar / Calcular | não executados |

Arquivos estáticos do front: `/dados/paises_dados_completos_final.csv` (dados do Mapa), `/dados/world-countries.json` (GeoJSON).

## 10. Pegadinhas de automação
- **Seletor BRL/USD e "Alternar tema" gravam no servidor** ao primeiro clique (toast "Dados atualizados com sucesso!"). BRL→USD só troca o símbolo, sem converter. Não clicar.
- Itens do menu lateral não aparecem no `read_page` interativo; usar `find("Carteira")`/coordenadas.
- `/carteira` é uma página única: `get_page_text` traz tudo. As "abas" só rolam. As perguntas mostradas dependem do chip de "Tipo de diagrama" selecionado (o padrão é "Diagrama do cerrado").
- A tabela de ativos tem scroll interno. Ler via `get_page_text` ou `document.querySelectorAll('tr')`. A data está em formato en-US.
- Modais (Adicionar/Editar ativo, Adicionar/Editar pergunta) fecham pelo **X** no canto superior direito. Não há botão "Cancelar". Em Editar ativo, **Remover** (vermelho) fica ao lado de **Atualizar e fechar**.
- Dropdown "Tipo de investimento" é customizado (não é `<select>`): clicar no campo e depois na opção. As sugestões de ticker são chips/botões que aparecem ~1 s após digitar.
- Sliders: `div[role=slider]` sem label; a ordem é fixa (AI, AN, FII, REITs, Cripto, RF, RFI).
- Cards de perfil (Conservador/Moderado/Arrojado) são clicáveis e provavelmente aplicam presets nos sliders. Evitar.
- Tooltips de cabeçalho/badge já estão no DOM (ocultos): dá para lê-los por texto sem hover.
- O mapa usa tiles CARTO sem chave (marca d'água "API KEY REQUIRED"). Clique em país funciona; a busca filtra/destaca.
- O monitoramento de rede por monkey-patch de XHR funciona (axios). `performance.getEntriesByType` só mostra o carregamento inicial.

## 11. Como uma skill pode usar
- **Ler (seguro)**: entrar por "Continuar como …", ir em Carteira e fazer um `get_page_text` → parsear linhas "Tipo Ticker R$ valor %tipo nota qtd data" para conferir `posicoes.csv`, notas e metas (`config.json`). Home dá o % atual por classe.
- **Conferir checklist**: abrir Editar de um ativo, ler Pontos positivos/negativos/final e fechar no X.
- **Automatizar (só com pedido explícito do usuário)**: atualizar quantidades e notas (Editar → Atualizar e fechar), adicionar ativos, ajustar metas (sliders + Salvar). Nunca Remover, Resetar, Restaurar padrões nem Usar modelo.
- **Lógica de aporte**: replicar localmente (`carteira.py`) seguindo o algoritmo oficial (classe com maior déficit → maior nota com qtd > 0). Lembrar que ativos com qtd 0 (watchlist) nunca são sugeridos pela AUVP.
- **Checklist como fonte**: usar as 11 + 6 perguntas acima para responder a nota com dados da AUVP Analítica (ROE, CAGR, Dív.Líq./EBITDA, P/VP, DY etc.).
- **Nunca**: clicar em BRL/USD ou tema, Calcular do Novo Aporte (grava "último aporte"), "+" de Ativos vs Passivos, presets de perfil.

## 12. Lacunas
- **Resultado do Novo Aporte não visto**: Calcular grava o valor como "último aporte", por isso não foi executado. Não se sabe se ele sugere um ativo só ou uma distribuição em R$, nem a fórmula exata de peso nota × déficit.
- Corpo das requisições POST/PATCH de ativo/metas/perguntas não observado (nenhuma gravação feita). Valores enum de `type` (ex.: como "Ações Nacionais" é codificado no backend) não capturados: a leitura de corpos brutos foi bloqueada pelo classificador de permissões, e só o formato (shape) foi registrado.
- Tooltip dos badges REITs e Renda Fixa Internacional (não há ativos dessas classes).
- Ação de "Usar modelo", "Restaurar padrões", presets de perfil e "+" de Ativos vs Passivos: não clicados.
- Legenda completa das cores do Mapa (azul e vermelho não confirmados) e colunas do CSV de países.
- Rotas `/admin`, `/aulas`, `/perfil`, `/mapa` isolado: não acessíveis por menu e não visitadas por URL (regra de navegação por clique).
- FAQ de Orçamento Doméstico: não transcrito (fora do foco).
