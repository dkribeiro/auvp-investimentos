// Coletor do Diagrama do Cerrado e do PIAR (somente leitura, GET).
// Cole o conteúdo inteiro no javascript_tool numa aba já logada em ferramentas.auvp.com.br (diagrama)
// ou em piar.auvp.com.br/dashboard (piar), depois chame:
//   window.__x = await window.__auvpD.carteira(); window.__x.resumo           // Diagrama: ativos, metas, notas
//   window.__x.csv.slice(0, 900)                                              // posicoes.csv pronto (ler em fatias)
//   window.__x = await window.__auvpD.piar(); window.__x.resumo                 // PIAR: perfil + carteira compatível
//
// Autenticação: cada app guarda o próprio bearer no localStorage da sua origem
// ("auvp-web@token" nas Ferramentas, "piar_access_token" no PIAR). O token é lido em tempo de execução,
// dentro da própria aba, e NUNCA deve ser retornado, impresso ou salvo em arquivo.
// Validado em 08/12/2026: /auth/me ~300 ms; get-profile e get-portfolio-recommendation ~250 ms.

window.__auvpD = window.__auvpD || {};

// Tipos do backend -> classes de carteira/posicoes.csv
window.__auvpD.CLASSE = {
  acoes_nacionais: 'acoes_br', acoes_internacionais: 'acoes_exterior', fundos_imobiliarios: 'fiis',
  reits: 'reits', criptomoedas: 'cripto', rendafixa: 'renda_fixa', rendafixa_internacional: 'renda_fixa_exterior',
};

window.__auvpD.carteira = async function () {
  const tok = localStorage.getItem('auvp-web@token');
  if (!tok) return { erro: 'sem token: abra ferramentas.auvp.com.br e entre (botão Entrar/Continuar) antes' };
  const r = await fetch('https://ferramentas-backend.auvp.com.br/auth/me', { headers: { Authorization: 'Bearer ' + tok } });
  if (r.status !== 200) return { erro: 'HTTP ' + r.status + ' em /auth/me: refaça o login clicando em Entrar' };
  const me = await r.json();
  const perguntas = {};
  for (const q of me.diagramQuestions || []) (perguntas[q.diagram] = perguntas[q.diagram] || []).push(q);
  // value = valor total da posição em R$ (cotação da última atualização); strength = nota usada pelo Diagrama;
  // diagramResponses = ids das perguntas respondidas SIM (nota = SIM - NÃO para ações/FIIs/REITs).
  const ativos = (me.assets || []).map((a) => ({
    ativo: a.name, classe: window.__auvpD.CLASSE[a.type] || a.type, quantidade: a.amount, valor: a.value,
    nota: a.strength, sim: (a.diagramResponses || []).length, atualizado_em: String(a.updatedAt || '').slice(0, 10),
  }));
  const metas = Object.fromEntries((me.investimentGoals || []).map((g) => [window.__auvpD.CLASSE[g.type] || g.type, g.value]));
  const csv = ['ativo,classe,quantidade,valor_atual_brl,nota,atualizado_em']
    .concat(ativos.map((a) => [/[",]/.test(a.ativo) ? '"' + a.ativo.replace(/"/g, '""') + '"' : a.ativo,
      a.classe, a.quantidade, Number(a.valor || 0).toFixed(2), a.nota, a.atualizado_em].join(','))).join('\n');
  const total = ativos.reduce((s, a) => s + (+a.valor || 0), 0);
  return {
    ativos, metas, csv,
    perguntas: Object.fromEntries(Object.entries(perguntas).map(([d, qs]) => [d, qs.map((q) => q.criterias + ': ' + q.question)])),
    resumo: ativos.length + ' ativos, total R$ ' + total.toFixed(2) + ', metas ' + JSON.stringify(metas) +
      ', perguntas ' + Object.entries(perguntas).map(([d, qs]) => d + '=' + qs.length).join(' '),
  };
};

window.__auvpD.piar = async function () {
  const tok = localStorage.getItem('piar_access_token');
  if (!tok) return { erro: 'sem token: em piar.auvp.com.br clique em "Acessar Plataforma" antes' };
  const base = 'https://piar-auvp-production.up.railway.app/api/v0/';
  const get = async (p) => {
    const r = await fetch(base + p, { headers: { Authorization: 'Bearer ' + tok } });
    if (r.status !== 200) throw new Error('HTTP ' + r.status + ' em ' + p);
    return r.json();
  };
  const perfil = await get('get-profile');
  const carteira = await get('get-portfolio-recommendation');
  delete perfil.nome_usuario; delete perfil.user_id; // dados pessoais desnecessários
  return {
    perfil: { classificacao: perfil.perfil_investidor && perfil.perfil_investidor.classificacao,
      alocacao_por_classes: perfil.alocacao_por_classes, alocacao_geografica: perfil.alocacao_geografica,
      estrategia_ideal: perfil.estrategia_ideal, resumo: perfil.resumo_personalizado,
      justificativa: perfil.perfil_investidor && perfil.perfil_investidor.justificativa },
    carteira: { distribuicao_classes: carteira.distribuicao_classes, distribuicao_geografia: carteira.distribuicao_geografia,
      ativos: (carteira.ativos_recomendados || []).map((a) => ({ nome: a.nome, tipo: a.tipo, setor: a.setor, peso_na_classe: a.percentual })),
      criada_em: carteira.created_at, justificativa: carteira.justificativa },
    resumo: 'perfil ' + (perfil.perfil_investidor && perfil.perfil_investidor.classificacao) + ', classes ' +
      JSON.stringify(perfil.alocacao_por_classes) + ', carteira compatível ' + (carteira.ativos_recomendados || []).length +
      ' ativos ' + JSON.stringify(carteira.distribuicao_classes),
  };
};
'coletor Diagrama/PIAR pronto: await window.__auvpD.carteira() | await window.__auvpD.piar()';
