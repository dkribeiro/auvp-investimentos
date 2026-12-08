# Roteiro de análise de ação / FII / REIT

## 1. Checklist AUVP (nota oficial)
As perguntas de ações estão em `carteira/config.json → checklist_acoes`. Para FIIs/REITs, veja a seção 3. A regra é **SIM = +1, NÃO = −1**, então são 11 perguntas e a nota vai de −11 a +11. Só ativos com nota > 0 recebem aporte.

Para cada pergunta, mostre resposta + evidência + fonte:

| Critério | Onde achar | Cuidado |
|---|---|---|
| ROE > 5% histórico | AUVP Analítica → Indicadores | Olhe vários anos, não só o último |
| CAGR receita ou lucro > 5% (5 anos) | Analítica → Contábil / Indicadores | Calcule: (final/inicial)^(1/5) − 1 |
| Histórico de dividendos | Analítica → Dividendos | Regularidade, não só o valor |
| Pesquisa e inovação | RI, relatório anual | Setor obsoleto = sempre NÃO |
| > 30 anos de mercado | Analítica → Sobre (fundação) | Fundação, não IPO |
| Líder do setor | RI, notícias, market share | Só vale se for a 1ª colocada |
| Setor com > 100 anos | Julgamento histórico | Bancos, energia e saneamento sim; tech recente não |
| Blue chip | Valor de mercado/liquidez | Grandes e muito negociadas (ex.: Ibovespa top) |
| Boa gestão | Notícias, CVM, histórico | Histórico de corrupção = sempre NÃO |
| Sem controle estatal / cliente único | Composição acionária | Estatal = NÃO (ex.: BBAS3, PETR4) |
| Dív. Líq./EBITDA < 2 (5 anos) | Analítica → Indicadores | Bancos: o indicador não se aplica; diga isso e use Basileia/alavancagem como proxy, marcando como julgamento |

Dados: `window.__auvp.historico([...])` dá ROE, CAGR, DL/EBITDA, payout etc. ano a ano numa chamada; `proventos(t)` dá a regularidade de dividendos.

Se a nota que você calcular for diferente da nota em `posicoes.csv`, mostre a diferença pergunta a pergunta e deixe o usuário decidir se atualiza na AUVP.

## 1b. Selo de Viabilidade AUVP (filtro antes do checklist)
O selo vem em `buscar(t).selo` (coletor). Mostre-o sempre e explique pelo critério que o rebaixou. AZULIM = todos os critérios "Viável"; um "Requer atenção" → VIÁVEL/REQUER ATENÇÃO; um "Bomba" → BOMBA.

| Ações | Viável | Requer atenção | Bomba |
|---|---|---|---|
| Lucros consistentes | lucro nos 10 últimos anos | lucro em ≥8 de 10, ou todos os anos com IPO há 5–9 anos | inconsistente ou IPO < 5 anos |
| Dív. Líq./EBITDA (5 anos) | ≤ 2 | ≤ 3 | > 3 (não se aplica a bancos) |
| Tag along | 100% (80% em bancos tradicionais) | — | < 80% |
| Segmento | perene | — | não perene |

| FIIs | Viável | Requer atenção | Bomba |
|---|---|---|---|
| Vacância | ≤ 5% | 5–10% | > 10% |
| Quantidade de imóveis | ≥ 10 | 5–9 | < 5 |
| Alavancagem financeira/PL | ≤ 15% | 15–25% | > 25% |
| Segmento | perene | — | — |

FII de papel recebe "A seu critério" (a AUVP não considera viável). FIAGRO, REIT e ETF não têm selo. Selo BOMBA não impede a análise, mas o veredito precisa justificar por que o ativo entraria mesmo assim.

## 1c. Preço justo (sanidade de valuation)
`scripts/calculadoras.py todos --lpa .. --vpa .. --payout .. --dpa <5 anos> --preco ..` reproduz a calculadora da Analítica (Graham √(22,5·LPA·VPA); Bazin média DPA 5a / 6%; Gordon com Ke = Selic e g = 5%). Graham não vale para empresa com prejuízo, tech ou "esticada" (a Analítica nem mostra). Use como faixa, nunca como gatilho único.

## 2. Lente dos clássicos (complementar à nota)
- **Graham:** P/L e P/VP vs. histórico da própria empresa e do setor, número de Graham como sanidade e endividamento conservador.
- **Fisher:** a empresa tem espaço para crescer por anos? As margens estão estáveis ou subindo? A gestão é transparente nas notícias ruins?
- **Marks:** o que o preço atual já supõe? O consenso está otimista ou pessimista com ela?
- **Taleb:** o que acontece num cenário extremo (crise de crédito, intervenção estatal, disrupção)? A empresa sobrevive?
- **Siegel:** o histórico de dividendos reinvestidos e o valuation razoável importam mais que a narrativa de crescimento.

## 3. FIIs e REITs
Use `config.json → checklist_fiis`: são 6 perguntas (+1/−1), com nota de −6 a +6. **Regra eliminatória:** P/VP acima de 1,5 descarta o fundo em qualquer hipótese.

| Critério | Onde achar | Cuidado |
|---|---|---|
| Localização nobre | Relatório gerencial (lista de imóveis) | Fundos de papel (CRI) não têm imóvel: diga que não se aplica e trate como NÃO, ou pergunte ao usuário |
| Propriedades novas | Relatório gerencial, idade/padrão (AAA, A) | |
| P/VP < 1 | Analítica (página do FII) | Entre 1 e 1,5 é NÃO. Acima de 1,5 descarta. |
| Dividendos consistentes > 4 anos | Analítica → Dividendos | Regularidade, sem cortes grandes |
| Não depende de um inquilino/imóvel | Relatório gerencial (concentração de receita) | Fundo monoativo = NÃO |
| Yield ≥ média do segmento | Analítica / rankings de FIIs por tipo | Compare com o mesmo segmento (logística, shopping, híbrido, papel) |

Complemente com vacância física e financeira, contratos (típicos/atípicos, vencimentos), gestão, taxa de administração e liquidez diária. Esses pontos não entram na nota, mas vão para os riscos.

## 4. Formato da resposta
1. Tabela do checklist (critério | resposta | evidência | fonte/data) e nota final.
2. Indicadores-chave (cotação, P/L, P/VP, DY, ROE, Dív.Líq./EBITDA) com data.
3. 3 pontos fortes / 3 riscos.
4. Veredito pelas regras do usuário: entra/permanece/sai do diagrama, e o peso ideal se entrar.
