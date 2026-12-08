# auvp-investimentos

Skill para o Claude ([app com Cowork](https://claude.com/download) ou [Claude Code](https://code.claude.com)) que vira um copiloto de investimentos para **alunos da AUVP**. Ela usa as ferramentas da AUVP com a sua própria conta (Diagrama do Cerrado, AUVP Analítica, PIAR e Minhas Finanças) e aplica o método AUVP e os clássicos (Graham, Fisher, Marks, Siegel, Taleb, Dalio).

> Projeto pessoal, **sem vínculo com a AUVP**. Não é recomendação de investimento nem consultoria: a skill aplica as regras que você definiu, mostra números e trade-offs, e a decisão é sempre sua. Ela nunca executa ordens nem move dinheiro.

## Instalação

### No app do Claude (Cowork): o jeito mais fácil

Precisa do app desktop do Claude e de um plano pago.

1. Baixe o `auvp-investimentos.zip` da [última release](https://github.com/dkribeiro/auvp-investimentos/releases/latest).
2. No app: **Customize → Skills → + → Upload a skill** e envie o .zip, sem descompactar.
3. Instale a extensão [Claude in Chrome](https://claude.com/chrome), conecte-a ao app e deixe o Chrome logado na sua conta AUVP.
4. Abra o **Cowork** e conecte uma pasta do seu computador (ex.: `Finanças`). Seus dados de carteira ficam lá.
5. Opcional, para o Minhas Finanças: **Configurações → Conectores → Adicionar conector personalizado**, com a URL `https://financas-api.auvp.com.br/mcp` e, em Configurações avançadas, OAuth Client ID `financas-mcp`. É o passo a passo da página "Conectar IA" do Minhas Finanças.
6. Peça: **"sincroniza minha carteira do Diagrama"**.

Para atualizar, baixe o .zip da release nova e envie de novo.

### No Claude Code: peça ao Claude

Abra o Claude Code na pasta onde você quer guardar seus dados de carteira (ex.: `~/financas`) e diga:

```
Instale a skill https://github.com/dkribeiro/auvp-investimentos
```

O Claude segue as instruções da seção [Para o Claude](#para-o-claude-instalação) abaixo: clona a skill, confere os requisitos e te guia no que faltar (extensão do Chrome, login na AUVP, MCP do Minhas Finanças).

### Instalação manual

```bash
# só para você, em qualquer projeto:
git clone https://github.com/dkribeiro/auvp-investimentos ~/.claude/skills/auvp-investimentos
# ou só neste projeto:
git clone https://github.com/dkribeiro/auvp-investimentos .claude/skills/auvp-investimentos
```

Atualizar: `git -C <pasta da skill> pull`. Reinicie a sessão do Claude Code para ele enxergar a skill.

### Requisitos

| Item | Para quê | Obrigatório |
|---|---|---|
| App do Claude (Cowork) **ou** Claude Code, com plano pago | rodar a skill | sim |
| Python 3 | scripts de aporte, renda fixa e calculadoras (só biblioteca padrão) | sim |
| Google Chrome + extensão [Claude in Chrome](https://claude.com/chrome) (conectada ao app, ou `/chrome` no Claude Code) | ler Diagrama, Analítica e PIAR com o seu login | para os fluxos AUVP |
| Conta AUVP logada no Chrome | acesso aos dados | para os fluxos AUVP |
| MCP oficial do Minhas Finanças (`auvp-financeiro`) | sobra do mês, orçamento | opcional |

A skill faz essa checagem sozinha na primeira vez que precisar e diz exatamente o que fazer. Ela não instala extensões nem digita senhas.

## Como usar

Fale normalmente com o Claude (no Cowork ou no Claude Code). A skill entra quando o assunto é carteira ou dinheiro do mês:

| Você diz | O que acontece |
|---|---|
| "tenho 5 mil esse mês, onde coloco?" | aplica a **regra oficial do Diagrama** (classe com maior déficit → ativo de maior nota) e devolve quanto e quantas cotas, com selo e preço justo |
| "o que acha de WEGE3? daria nota quanto?" | puxa os indicadores na Analítica, explica o **Selo de Viabilidade**, responde o checklist com evidência e calcula Graham/Bazin/Gordon |
| "venceu meu CDB de 50 mil" | busca CDI/IPCA atuais, compara opções líquidas de IR e diz se o dinheiro deveria mesmo voltar para renda fixa |
| "me mostra FIIs AZULIM bons pagadores" | monta uma lista de candidatos por selo e filtra pelos indicadores |
| "compara minha carteira com o PIAR" | lê seu perfil e a carteira compatível e mostra os desvios |
| "quanto sobrou esse mês?" | lê renda, gastos e aportado no Minhas Finanças |
| "atualiza a quantidade de XPLG11 para 10 no diagrama" | grava no Diagrama **só depois de você confirmar** e confere em seguida |
| "faz um relatório da carteira" | gera HTML/PDF com diagnóstico, riscos, plano de rebalanceamento e recomendações por ativo |
| "a bolsa caiu 10%, faço algo?" | responde ancorado no seu processo e nos princípios dos livros |

Seus dados ficam numa pasta `carteira/` dentro da pasta conectada ao Cowork (ou do diretório onde você abre o Claude Code) (`config.json` com metas e checklists, `posicoes.csv`, `perfil.md`, `preferencias.md`, `historico/`). Na primeira vez, a skill cria essa pasta sincronizando com o seu Diagrama.

## Segurança

- **Somente leitura por padrão.** Qualquer gravação (nota, quantidade, ativo, meta, transação) exige seu pedido explícito e confirmação, item a item.
- Usa a **sua sessão** no Chrome. Os tokens de cada app são lidos na hora, dentro da aba, e **nunca** são salvos em arquivo nem mostrados.
- Navega por clique (só a página inicial de cada site é aberta por URL) e mantém uma lista de botões que nunca clica (Remover, Resetar, Refazer Análise, favoritar, conectar banco etc.).
- Nenhum dado sai da sua máquina além das chamadas aos próprios sites da AUVP.

## Estrutura

```
SKILL.md                      instruções principais (fluxos, regras, armadilhas)
references/
  setup.md                    checagem de requisitos e passo a passo
  acesso-auvp.md              como ler/gravar em cada ferramenta e o que nunca clicar
  analise-acoes.md            checklist, selo, preço justo, lente dos clássicos
  renda-fixa.md, impostos.md, principios.md, relatorios.md
  ferramentas/*.md            mapeamento detalhado de cada ferramenta AUVP (telas, endpoints)
scripts/
  carteira.py                 status e aporte pela regra oficial (--resgate para vencimentos)
  renda_fixa.py               rentabilidade líquida de IR, % do CDI
  calculadoras.py             Graham, Bazin, Gordon, Primeiro Milhão
  analitica_coletor.js        leitura da Analítica via API (colado no navegador)
  diagrama_coletor.js         leitura do Diagrama e do PIAR via API (colado no navegador)
evals/casos.md                casos de teste
build_zip.py                  gera o .zip para o app (descrição curta, limite de 200 caracteres)
```

Os endpoints documentados foram observados no navegador e podem mudar sem aviso. Se algo quebrar, a skill volta a ler a tela.

## Para o Claude (instalação)

Quando o usuário pedir para instalar esta skill:

1. Pergunte onde instalar, se ele não disse: **usuário** (`~/.claude/skills/auvp-investimentos`, vale em qualquer projeto; recomendado) ou **projeto** (`.claude/skills/auvp-investimentos` no diretório atual).
2. Se a pasta já existir, rode `git -C <pasta> pull` em vez de clonar. Caso contrário: `git clone https://github.com/dkribeiro/auvp-investimentos <pasta>`.
3. Confira `python3 --version`.
4. Leia `<pasta>/references/setup.md` e faça a checagem: Claude in Chrome conectado, login na AUVP, MCP `auvp-financeiro` (opcional). Para cada item que faltar, dê o passo exato e espere o usuário. Não instale extensões, não digite senhas, não crie API keys.
5. Diga ao usuário para reiniciar a sessão do Claude Code (ou abrir uma nova) para a skill aparecer, e sugira um primeiro pedido: "sincroniza minha carteira do Diagrama". Esse pedido cria a pasta `carteira/` com os dados dele.

## Licença

MIT. Veja [LICENSE](LICENSE).
