# Renda fixa: o que olhar além da taxa

## Checklist de uma oferta
1. **Rentabilidade líquida.** Rode `scripts/renda_fixa.py`. Compare sempre líquido com líquido e no mesmo prazo.
2. **FGC.** CDB, LC, LCI e LCA têm cobertura de R$ 250 mil por CPF por instituição (conglomerado), com teto global de R$ 1 milhão a cada 4 anos. Some o que o usuário já tem no mesmo conglomerado em `posicoes.csv` antes de sugerir mais. Tesouro é risco soberano. CRI, CRA e debêntures **não** têm FGC: o risco é do emissor.
3. **Risco do emissor.** Taxa muito acima do mercado (ex.: CDB a 140% do CDI) é sinal de banco que precisa captar caro ou de produto promocional com limite. Verifique o rating e o tamanho do banco.
4. **Liquidez.** Diária, no vencimento ou com carência? Case com o objetivo: reserva de emergência pede liquidez diária e só pós-fixado.
5. **Marcação a mercado.** Prefixados e IPCA+ oscilam se vendidos antes do vencimento. Só são "garantidos" se levados até o fim.
6. **Indexador × cenário** (Dalio): pós (CDI) protege de juros subindo, pré trava a taxa (bom se os juros caírem) e IPCA+ protege da inflação. A divisão-alvo da RF por indexador fica em `config.json → renda_fixa_divisao_pct` (a carteira compatível do PIAR sugere uma).
7. **Contexto da carteira.** Se a RF estiver acima da meta (`carteira.py status`), ao vencer um título, pergunte se o dinheiro deve ir para outra classe abaixo da meta antes de reaplicar em RF.

## Tributação (confirme a vigente na web antes de afirmar)
- Tabela regressiva sobre o ganho: até 180 dias 22,5%, 181–360 20%, 361–720 17,5%, acima de 720 15%. Retida na fonte.
- Isentos para PF: LCI, LCA, CRI, CRA, debêntures incentivadas (Lei 12.431) e poupança.
- IOF regressivo nos primeiros 30 dias.
- Tesouro Direto: taxa de custódia B3 de 0,20% a.a. (Tesouro Selic é isento até um limite de saldo). Confira a regra atual.
- Houve propostas recentes de mudar a tributação de isentos e unificar alíquotas (ex.: MP 1303/2025, que caducou). **Sempre** verifique se algo novo entrou em vigor.

## Renda fixa internacional (classe própria; meta em `config.json`)
As opções são Treasuries via corretora americana, ETFs de títulos (ex.: BND, SHY, TIP), bonds corporativos ou BDRs/ETFs de RF na B3. Vale olhar exposição cambial, IR pela Lei 14.754/2023 (ver `impostos.md`), custo de remessa/câmbio e retenção nos EUA.
