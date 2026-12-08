# Relatório de carteira (formato padrão; ajustes do usuário em `carteira/preferencias.md`)

Relatórios são **compartilhados com outras pessoas**. Foco: estratégia de alocação + recomendações por ativo.

## Conteúdo
1. **Diagnóstico**: patrimônio analisado, classes atual × meta (R$ e p.p.), renda fixa por indexador (CDI/IPCA+/pré vs `renda_fixa_divisao_pct`) e por emissor (público/bancário/privado), FGC por instituição.
2. **Riscos e cenários**: estresse simples (queda de bolsa, alta/queda de juros) na carteira atual × na meta.
3. **Renda fixa**: tabela por indexador e calendário de vencimentos (o dinheiro que vence é a principal fonte de rebalanceamento).
4. **Ativos de renda variável**: tabelas BR / Exterior / FIIs com nota, atual, ideal do diagrama, indicadores-chave, selo e tag de recomendação (comprar / manter / aguardar / reavaliar) com uma linha de justificativa.
5. **Plano de rebalanceamento**: por aporte e por vencimento, nunca por venda (salvo caso extremo, com IR). Destino de cada vencimento e regra dos aportes mensais (regra oficial do diagrama).

## Não incluir
- Recomendações que `carteira/preferencias.md` manda omitir (ex.: reserva de emergência ou conta no exterior, se o usuário já tem).
- To-dos operacionais ("levantar vencimentos", "revisar notas", "confirmar no extrato", "ler termos").
- Referências locais: skill, scripts, arquivos, "via API", apelidos internos. Fontes só como origem dos dados (AUVP Analítica, Ferramentas AUVP, PIAR, Banco Central) e método.
- Pendências de dados viram **premissas explícitas** no rodapé de método, ou pergunta no chat.

## Forma
- HTML em `carteira/relatorios/AAAA-MM-DD-relatorio.html`, exportado para PDF com Chrome headless:
  `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf=<saida.pdf> "file://<html>"`
- CSS de impressão: `@page { size: A4 }`, `break-inside: avoid` em tabelas/cards, quebra de linha nas células; não force quebras de página (geram páginas em branco). Confira o número de páginas (`mdls -name kMDItemNumberOfPages`).
- Números com data e fonte. Título neutro ("Relatório de carteira: <mês>/<ano>"). Terceira pessoa ou impessoal.
- Se existir posição consolidada mais completa (ex.: `carteira/posicoes-consolidadas-*.csv`, com vencimentos e emissores), ela tem prioridade sobre o Diagrama para o retrato da carteira; diga a data da posição.
