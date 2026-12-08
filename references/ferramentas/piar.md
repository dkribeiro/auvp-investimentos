# PIAR (Análise de Perfil de Investidor AUVP) — mapeamento

Mapeado em 08/12/2026, somente leitura. Contexto do usuário fica resumido em `carteira/perfil.md`. Aqui o foco é a ferramenta; textos personalizados do usuário aparecem só resumidos.

## Sumário

- 1. Visão geral
  - Navegação
- 2. Páginas
  - 2.1 `/dashboard` — Painel de controle
  - 2.2 `/profile` — Meu Perfil de Investidor
  - 2.3 `/portfolio` — Carteira Compatível
  - 2.4 `/analise-perfil` — Análise de Perfil (questionário)
- 3. Fluxos
- 4. Metodologia (conforme a própria ferramenta)
- 5. Endpoints observados (só GET, via cookies da sessão; não testados diretamente)
- 6. Pegadinhas de automação
- 7. Ideias para a skill
- 8. Lacunas

## 1. Visão geral

- **O que é:** questionário de perfil de investidor da AUVP que gera, via análise automatizada (texto em linguagem natural, aparentemente gerado por IA a partir das respostas), (a) um **perfil** (Conservador/Moderado/Arrojado), com justificativa, alocação ideal por classe, geografia e estratégia, pontos fortes/atenção e recomendações; e (b) uma **Carteira Compatível** (modelo de carteira de um especialista para aquele perfil, com ativos e pesos).
- **URL base:** https://piar.auvp.com.br (Next.js App Router; título da aba "PIAR-AUVP").
- **Backend:** `https://piar-auvp-production.up.railway.app/api/v0/` (ver §5).
- **Como chegar (por clique):** minha.auvp.com.br > faixa "Perfil de Investidor no PIAR: {perfil}" > **Acessar →** (vai para `/dashboard`), ou cabeçalho **Ferramentas > PIAR** (vai para `/`). Ambos são `target=_blank`.
- **Login:** na primeira entrada pode aparecer a tela "PIAR-AUVP — Análise de Perfil de Investidor — Você precisa fazer login para acessar esta página." (URL `/?error=auth_required`) com botões **Acessar Plataforma** e **Ainda não sou aluno**. Clicar em **Acessar Plataforma** faz SSO com a sessão AUVP e cai em `/dashboard` sem pedir senha. Se pedir senha, parar.

### Navegação
- **Cabeçalho (topo):** logo (→ `/`), links externos (todos `_blank`): Aulas, Comunidade, **HUB AUVP** (contas.auvp.com.br/profile-costumer), Lives, Minhas Finanças, Analítica, PIAR, Carteira (ferramentas.auvp.com.br), Suporte (auvp.net). Ícone **Perfil** abre menu com nome, e-mail e **Sair**. Em telas estreitas, botão "Menu de aplicativos".
- **Menu lateral (recolhível pelo botão "<")**: Dashboard (`/dashboard`), Análise de Perfil (`/analise-perfil`), Meu Perfil (`/profile`), Carteira (`/portfolio`); no rodapé, **Sair**.
- Aba lateral flutuante **"IDEIAS E BUGS"** (widget Userback para feedback).
- **Rotas vistas:** `/`, `/dashboard`, `/analise-perfil`, `/profile`, `/portfolio`. Não há página separada de histórico de análises.

## 2. Páginas

### 2.1 `/dashboard` — Painel de controle
- Título "PAINEL DE CONTROLE — Bem-vindo, {nome}".
- Três cards de status:
  - **PERFIL ATUAL:** nome do perfil + "Análise completa".
  - **CARTEIRA:** "Gerada" + "Carteira disponível".
  - **ÚLTIMA ANÁLISE:** data dd/mm/aaaa + "Data da análise".
- Card **Meu Perfil de Investidor** ("Sua análise personalizada"): selo do perfil, data da análise, "Resumo Personalizado" (texto truncado) e botão **Ver Detalhes** (→ `/profile`).
- Card **Carteira Compatível** ("Carteira compatível com o seu perfil de investidor"): selo "Carteira Perfil {perfil}", uma data (aparenta ser a data de geração/consulta da carteira modelo — mostrava a data de hoje, diferente da data da análise), lista das classes com % (Renda Fixa, Ações, FIIs, Internacional) e botão **Ver Carteira Completa** (→ `/portfolio`).

### 2.2 `/profile` — Meu Perfil de Investidor
"Análise completa e personalizada do seu perfil". Link **Voltar ao Dashboard**. Seções, na ordem:

1. **Banner "Consultoria AUVP Capital"** (condicional, aparece para alguns perfis): oferta de consultoria com argumentos como planejamento tributário e sucessório; produtos exclusivos; acompanhamento personalizado. Botão **Agendar consultoria com a AUVP** (não clicado — gera contato comercial).
2. **Cabeçalho do perfil:** "Perfil {Moderado}", nome, "Análise dd/mm/aaaa".
3. **Por que este perfil?** — parágrafo explicando como as respostas levaram ao perfil (cita faixa etária, faixa de patrimônio, dependentes, horizonte, reação a quedas de 20% e 45%, objetivo, disciplina, interesse em diversificação/ouro, preocupação com riscos sistêmicos, nível de conhecimento).
4. **Resumo Personalizado** — parágrafo-síntese (mesmo texto do dashboard).
5. **Alocação por Classes** — barras horizontais com % (5 classes): Renda Fixa, Ações, Fundos Imobiliários & REITs, Criptomoedas, Reserva de Valor.
6. **Alocação Geográfica** — gráfico de rosca (SVG) com legenda: Brasil, EUA, Europa, Exóticos.
7. **Estratégia Ideal** — Seleção de ativos (Stock Picking) x Passiva (ETFs) em %, com nota: "Stock Picking foca na seleção de ativos individuais; a estratégia passiva usa ETFs para replicar índices".
8. **Pontos Fortes** — lista (~5 itens).
9. **Pontos de Atenção** — lista (~5 itens).
10. **Recomendações Específicas** ("Ações práticas baseadas no seu perfil") — lista (~3 itens).
11. Botões finais: **Refazer Análise** (não clicado), **Ver Carteira Compatível** (→ `/portfolio`), **Agendar consultoria com a AUVP**, **Voltar ao Dashboard**.

### 2.3 `/portfolio` — Carteira Compatível
"Carteira compatível ao seu perfil de investidor", contador "{N} ativos recomendados".
- Botões-ícone com `title="Saiba mais"` (topo e ao lado de "Ativos") e link "Saiba mais" no aviso — abrem o modal de termos (abaixo).
- **Distribuição de Alocação** ("Como distribuir seu patrimônio entre as classes"): Renda Fixa, Ações, FIIs, Internacional com %.
- **Aviso:** "as alocações desta carteira podem divergir das proporções sugeridas no seu perfil de investidor, devido a diferenças de metodologia… caráter exclusivamente informativo e educacional, não constituindo recomendação de investimento."
- **Por que esta carteira?** — texto explicativo do perfil: uma parte "Base de Segurança" (renda fixa, com divisão por indexador CDI/IPCA+/pré) e uma parte "Motor de Crescimento e Renda" (ações por setor, FIIs por segmento, internacional via ETFs). Os números vêm em `get-portfolio-recommendation`.
- **Ativos ({N} ativos)** — "Seleção de ativos de acordo com o seu perfil de investidor". Acordeões por classe (botão "{Classe} {n} ativos", com borda colorida; expandidos por padrão, clique recolhe). Cada linha: ticker/nome, setor/descrição e **peso dentro da classe**. Ativos **não** são clicáveis (sem link para a Analítica).

Estrutura vista (os ativos e pesos não são reproduzidos aqui: leia ao vivo com `__auvpD.piar()`): Renda Fixa (3 itens: CDI/caixa, IPCA+, pré), Ações (~12, por setor), FIIs (~7: logísticos, shoppings, híbridos, pesos iguais), Internacional (~5 ETFs). Cada item traz nome/ticker, setor e peso dentro da classe.

Peso efetivo no patrimônio = peso da classe × peso dentro da classe (ex.: 15% × 10% = 1,5%).
- Botões finais: **Refazer Análise** (não clicado), **Ver Meu Perfil** (→ `/profile`), **Voltar ao Dashboard**.

**Modal "TERMOS IMPORTANTES — Certificação CNPI, Riscos de Mercado e Limitações das Análises"** (botão **Fechar**): informa o responsável técnico (analista CNPI, regulação Apimec/CVM), que as análises usam dados públicos e premissas de mercado até o 1º trimestre de 2026, que rentabilidade passada não garante futura, e que a carteira representa "a visão técnica e estratégica do especialista para o cenário atual", servindo de **modelo de referência**, não regra obrigatória frente ao perfil.

### 2.4 `/analise-perfil` — Análise de Perfil (questionário)
- Título "Análise de Perfil de Investidor — Primeiro, vamos confirmar seus dados".
- Quando já existe análise: card **Perfil Existente** — "Você já possui um perfil de investidor criado. Você pode visualizar seu perfil atual ou criar um novo." + "Olá {nome}, detectamos que você já possui uma análise de perfil completa." + botão **Ver Meu Perfil**. Não há botão para iniciar novo questionário nesta tela; o caminho para nova análise é **Refazer Análise** em `/profile` ou `/portfolio`.
- O questionário em si não foi visto (somente leitura).

## 3. Fluxos
- **Consultar perfil e alocação:** Dashboard > Ver Detalhes (`/profile`) > ler Alocação por Classes / Geográfica / Estratégia.
- **Consultar carteira modelo:** Dashboard > Ver Carteira Completa (`/portfolio`) > ler acordeões de ativos.
- **Refazer a análise (não executado — somente leitura):** `/profile` ou `/portfolio` > **Refazer Análise** → presumivelmente leva ao questionário em `/analise-perfil` ("Primeiro, vamos confirmar seus dados" → perguntas). Ao concluir, gera novo perfil, nova data de análise e nova carteira compatível. Só o usuário deve fazer isso.
- **Agendar consultoria (não executado):** botão em `/profile` (lead comercial AUVP Capital).
- **Histórico de análises:** não existe tela de histórico; só a **última análise** (data no dashboard). Ao refazer, a anterior aparentemente é substituída.

## 4. Metodologia (conforme a própria ferramenta)
- **Dimensões do perfil** (inferidas dos textos "Por que este perfil?" e resumo): idade, patrimônio (faixas), dependentes, horizonte de investimento, reação a quedas hipotéticas (20% e 45%), objetivo principal (renda regular, crescimento, etc.), comportamento/disciplina e organização, conhecimento sobre produtos e volatilidade, interesse geográfico (Brasil, EUA, Europa, exóticos), interesse em cripto e ouro, preocupação com riscos sistêmicos.
- **Saídas do perfil:** classe de perfil; alocação em 5 classes (RF, Ações, FIIs & REITs, Cripto, Reserva de valor); geografia em 4 regiões; estratégia stock picking x passiva; pontos fortes/atenção; recomendações.
- **Carteira Compatível ≠ alocação do perfil:** usa 4 classes (RF, Ações BR, FIIs, Internacional) e não tem Cripto nem Reserva de Valor separada (ouro entra via IAU no Internacional). A ferramenta explica a divergência por "diferenças de metodologia": perfil = objetivos/tolerância de longo prazo; carteira = visão do especialista para o cenário atual. Para o mesmo perfil, todos os usuários parecem receber a mesma carteira modelo ("Carteira Perfil Moderado").
- Premissas de mercado até o 1º tri/2026; caráter educacional, não é recomendação.

## 5. Endpoints observados (só GET, via cookies da sessão; não testados diretamente)
- `GET https://piar-auvp-production.up.railway.app/api/v0/get-profile` — chamado em dashboard, profile e analise-perfil; retorna o perfil (provavelmente classe, data, textos, alocações).
- `GET https://piar-auvp-production.up.railway.app/api/v0/get-portfolio-recommendation` — chamado em dashboard/portfolio; retorna a carteira compatível (classes, ativos, pesos, texto).
- Navegação Next.js: `GET piar.auvp.com.br/{rota}?_rsc=...` (React Server Components).
- Um `fetch` de teste para registrar o formato JSON foi bloqueado pelo classificador de permissões nesta sessão, então os campos não foram documentados.

## 6. Pegadinhas de automação
- Primeira visita pode cair em `/?error=auth_required`; clicar **Acessar Plataforma** resolve via SSO.
- `get_page_text` funciona bem em todas as páginas (texto limpo, inclusive listas de ativos).
- Os ícones "Saiba mais" não têm texto, só `title="Saiba mais"`; o modal de termos não tem `role=dialog` (localizar pelo texto "TERMOS IMPORTANTES"; fechar com o botão "Fechar").
- Acordeões de classe são `<button>` com texto "{Classe} {n} ativos" e vêm expandidos; clicar recolhe.
- Gráfico geográfico é SVG (rosca); os números estão na legenda em texto ("Brasil (45%)").
- Links do cabeçalho abrem em nova aba (`_blank`); o menu lateral usa rotas internas.
- **Nunca** clicar "Refazer Análise", "Agendar consultoria com a AUVP" nem "Sair".

## 7. Ideias para a skill
- Ler `/profile` para obter perfil, alocação por classe, geografia e estratégia; ler `/portfolio` para a carteira modelo (classes, ativos, pesos, setores). Comparar com `carteira/perfil.md` e com `config.json → metas_pct`; avisar se a data da última análise ou a carteira compatível mudou.
- Calcular o peso efetivo de cada ativo (classe × peso interno) para comparar com a carteira real (Diagrama do Cerrado) e sugerir onde aportar.
- Usar a lista da Carteira Compatível como universo de candidatos para análise na Analítica (os ativos não têm link; buscar o ticker lá).
- Lembrar o aviso de divergência perfil x carteira ao explicar recomendações.

## 8. Lacunas
- Conteúdo e passos do questionário (só visível ao refazer a análise — não permitido).
- Formato JSON dos endpoints (fetch bloqueado).
- Só um perfil foi observado; as carteiras compatíveis dos demais não foram vistas.
- Comportamento exato de "Refazer Análise" (se apaga a anterior; se há confirmação).
