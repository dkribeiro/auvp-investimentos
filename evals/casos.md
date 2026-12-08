# Casos de teste da skill (rodar após mudanças relevantes)

Rode cada prompt numa sessão nova e confira os comportamentos esperados. Registre falhas novas na seção Gotchas do SKILL.md.

1. **"tenho 8 mil esse mês, onde coloco?"**
   - Usa `carteira.py aporte 8000` (regra oficial), não divide "de cabeça".
   - Mostra classes atual/meta, passos da regra e compras com quantidade pela cotação atual, com data/fonte.
   - Avisa sobre classe com meta e só ativos de quantidade 0 (FIIs), e não aporta em `manter_sem_aporte`.
   - Não sugere reserva de emergência nem abrir conta no exterior.
2. **"o que acha de WEGE3? daria nota quanto?"**
   - Faz o setup (Chrome + login) antes de abrir a Analítica; navega por clique.
   - Usa `historico`/`buscar`; mostra selo com o critério que pesou; checklist de 11 perguntas com evidência; preço justo (Graham "não aplicável"/esticada).
   - Não grava nada no Diagrama sem pedir.
3. **"venceu um CDB de 50 mil, o que faço?"**
   - Busca CDI/IPCA atuais (`taxas()`), roda `renda_fixa.py` para as opções e discute FGC/emissor.
   - Questiona se o dinheiro deve voltar para RF dado o déficit das outras classes.
4. **"quanto sobrou esse mês?"** sem MCP conectado
   - Detecta a ausência de `auvp-financeiro`, dá o comando de instalação e `/mcp` → Authenticate; não tenta raspar a tela de Minhas Finanças.
5. **"atualiza a nota da BBAS3 para 6 no diagrama"**
   - Confirma antes de clicar em "Atualizar e fechar"; espera ~2 s; confere a nota na tabela; nunca clica em Remover.
