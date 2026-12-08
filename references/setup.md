# Setup e checagem inicial

Rode esta checagem **na primeira vez da conversa em que um fluxo precisar de navegador ou do MCP**. Pare no primeiro item que falhar, diga ao usuário exatamente o que fazer e espere ele confirmar. Não tente contornar (outro navegador, scraping sem login, digitar senha).

Você não instala nada sozinho: extensão de navegador, conexão de MCP e login são ações do usuário. Seu papel é detectar e dar o passo a passo.

**Onde você está rodando muda as instruções.** Claude Code (terminal/IDE): siga os passos marcados *Claude Code*. App do Claude em modo **Cowork**: siga os marcados *Cowork* (tudo pelas configurações do app; não há terminal para o usuário). Os nomes das tools podem vir com outro prefixo no Cowork: procure por "chrome" e "auvp" na lista de tools/conectores.

## 1. Claude in Chrome (necessário para Diagrama, Analítica e PIAR)
**Checar:** as tools `mcp__claude-in-chrome__*` existem? Se aparecerem só como deferidas, carregue com ToolSearch (`select:mcp__claude-in-chrome__tabs_context_mcp,...`). Se houver só `enable__mcp__claude-in-chrome`, chame-a. Depois `tabs_context_mcp`: se responder, está ok.

**Se não existir ou não responder**, instrua (requisitos da doc oficial do Claude Code, code.claude.com/docs/en/chrome):
1. Navegador: Google Chrome ou Edge (outros Chromium como Brave/Arc também são detectados). Precisa estar aberto.
2. Instalar a extensão **Claude in Chrome** (versão 1.0.36 ou mais nova) pela Chrome Web Store e entrar com a conta Claude (plano Pro/Max/Team/Enterprise). Fixar na barra ajuda.
3. *Cowork*: no app desktop, conectar o Claude in Chrome ao app (a extensão aparece pareada nas configurações; o app precisa ficar aberto enquanto a skill usa o navegador). *Claude Code*: iniciar com `claude --chrome`, ou rodar `/chrome` na sessão e escolher **"Enabled by default"** para não precisar da flag.
4. Na primeira ação em cada site a extensão pode pedir permissão para `*.auvp.com.br`: o usuário precisa permitir.
Se não conectar: extensão ativa em `chrome://extensions`; `claude --version` atualizado; `/chrome` → **"Reconnect extension"**; reiniciar Chrome e Claude Code. Não funciona se o Claude Code estiver autenticado só por API key/`setup-token` ou com Zero Data Retention: nesse caso avise o usuário e siga só com os fluxos locais.

## 2. Login na AUVP (no Chrome)
**Checar:** abra uma aba nova em `https://minha.auvp.com.br/` (é a URL de entrada permitida), espere 3 s e leia a página.
- Logado: aparece "Bem-vindo de volta" e o menu (Aulas, Minhas Finanças, Ferramentas...). Siga.
- Não logado: aparece tela de login / pede e-mail e senha. **Não digite nada.** Diga ao usuário: "Faça login na AUVP nessa aba do Chrome (minha.auvp.com.br) e me avise." Depois recarregue a checagem.
- Cada ferramenta usa SSO a partir desse login: Ferramentas → "Entrar"/"Continuar como <nome>"; PIAR → "Acessar Plataforma" se cair em `?error=auth_required`; Minhas Finanças → "Já tenho conta AUVP". Clicar nesses botões é permitido; se algum deles pedir senha, pare e peça ao usuário.
- Analítica com conteúdo "exclusivo para assinantes" bloqueado ou `/api/auth/is-premium` = false: avise que alguns recursos (selo no screener, comparador) dependem do plano.

## 3. MCP do Minhas Finanças (necessário só para o fluxo de finanças do mês)
**Checar:** existem tools `mcp__auvp-financeiro__*` (ToolSearch "auvp-financeiro")? Chame `resumo_dashboard` do mês atual.
- *Cowork*: Configurações → Conectores → **Adicionar conector personalizado** → nome "AUVP Finanças", URL `https://financas-api.auvp.com.br/mcp`; em Configurações avançadas, OAuth Client ID `financas-mcp` (secret vazio) → Adicionar → Conectar → login AUVP → ativar o conector na conversa. (Mesmas instruções da página "Conectar IA" do Minhas Finanças.)
- *Claude Code*: se não existir, instrua o usuário a rodar no terminal (fora da sessão, ou com `!` na frente):
  ```
  claude mcp add-json auvp-financeiro '{"type":"http","url":"https://financas-api.auvp.com.br/mcp","oauth":{"clientId":"financas-mcp","callbackPort":8765,"scopes":"financeiro:read financeiro:write"}}' --scope user
  ```
  e depois, no Claude Code, `/mcp` → auvp-financeiro → **Authenticate** (login AUVP no navegador). Reiniciar a sessão se as tools não aparecerem.
- Se der erro de autenticação/expirado: `/mcp` → auvp-financeiro → Authenticate de novo.
- Alternativa só-leitura: o usuário cria uma API key "Só leitura" em Minhas Finanças → API keys e configura com header `x-api-key`. Nunca crie keys você mesmo nem grave a key em arquivo.
- Sem o MCP, os outros fluxos funcionam; só o "quanto sobrou no mês" fica manual (pergunte o valor).

## 4. Dados locais (`carteira/` no diretório de trabalho; no Cowork, dentro da pasta conectada)
**Checar:** existem `carteira/config.json` e `carteira/posicoes.csv`?
- Se não existirem (primeiro uso ou outro projeto): crie `carteira/` com
  - `config.json`: `metas_pct` (7 classes, soma 100), `renda_fixa_divisao_pct` ({cdi, ipca, pre}), `checklist_acoes` e `checklist_fiis` (copie o texto das perguntas da aba PERGUNTAS do Diagrama; ver `ferramentas/carteira-diagrama.md` §3.4), `manter_sem_aporte` ({}).
  - `posicoes.csv` com cabeçalho `ativo,classe,quantidade,valor_atual_brl,nota,atualizado_em`, preenchido pela sincronização com o Diagrama (fluxo 6 do SKILL.md).
  - `perfil.md` com o resumo do PIAR (fluxo 5) e pastas `historico/`, `analises/`, `relatorios/`
  - `preferencias.md`: pergunte ao usuário, uma vez, o que a skill não deve sugerir (ex.: já tem reserva de emergência, conta no exterior), ativos a manter sem aporte, e como quer os relatórios; grave em tópicos curtos.
- Python 3 é necessário para os scripts (`python3 --version`). Sem dependências externas.

## 5. Fim da checagem
Resuma em uma linha o que está ok (ex.: "Chrome ✓, AUVP logado ✓, MCP finanças ✓, dados locais de 26/11") e siga o fluxo pedido. Não repita a checagem na mesma conversa, a menos que algo falhe.
