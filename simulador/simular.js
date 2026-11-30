#!/usr/bin/env node
// Simulador de equilíbrio das guerras de clã do Min Kriger.
// Usa o código do próprio jogo (jogo.html) para criar krigers e correr guerras completas.
//
// Exemplos:
//   node simular.js                                  -> krigers nível 160, mítico +10, runas 5, 1 a 15 krigers
//   node simular.js --nivel 90 --qual lendario --forja 8
//   node simular.js --nivel 200 --krigers 1-5 --guerras 500
//   node simular.js --deus Thor --krigers 1-12
//   node simular.js --perfil forca --extra 300
//
// Opções:
//   --jogo FICHEIRO   ficheiro html do jogo (por omissão ../index.html)
//   --nivel N         nível de cada kriger (160)
//   --qual Q          mitico (Valquíria) | lendario (Lobo de Sangue) (mitico)
//   --forja F         forja de cada peça, 0 a 10 (10)
//   --runas R         nível das 2 runas de cada peça, 0 = sem runas (5)
//   --perfil P        como se distribuem os pontos: equilibrado | forca | vigor | destreza (equilibrado)
//   --extra X         pontos de atributo extra, como os 300 do teste do clã (0)
//   --krigers A-B     de quantos a quantos krigers vão à guerra (1-15)
//   --guerras G       guerras simuladas por caso (200)
//   --deus NOME       só esse adversário (todos)
//   --alvo P          percentagem de vitórias para contar como "vence" (75)
//   --csv FICHEIRO    guarda também os resultados em CSV

const { carregar } = require('./carregar');

function args() {
  const o = { jogo: require('path').join(__dirname, '..', 'index.html'), nivel: 160, qual: 'mitico', forja: 10, runas: 5, perfil: 'equilibrado', extra: 0, krigers: '1-15', guerras: 200, deus: null, alvo: 75, csv: null };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    const k = a[i].replace(/^--/, ''), v = a[i + 1];
    if (!(k in o)) { console.error('Opção desconhecida: ' + a[i]); process.exit(1); }
    o[k] = typeof o[k] === 'number' ? +v : v; i++;
  }
  const [k0, k1] = String(o.krigers).split('-').map(Number);
  o.kMin = k0; o.kMax = k1 || k0;
  return o;
}

const RU = { arma: ['thurisaz', 'sowilo'], armadura: ['algiz', 'uruz'], elmo: ['uruz', 'algiz'], escudo: ['algiz', 'uruz'], luvas: ['thurisaz', 'sowilo'], botas: ['uruz', 'algiz'], colar: ['thurisaz', 'uruz'], anel: ['thurisaz', 'sowilo'], pulseira: ['thurisaz', 'uruz'] };
const PERFIS = {
  equilibrado: { for: .25, des: .25, vig: .25, sab: .25 },
  forca: { for: .5, des: .2, vig: .2, sab: .1 },
  vigor: { for: .2, des: .2, vig: .5, sab: .1 },
  destreza: { for: .2, des: .5, vig: .2, sab: .1 },
};

// cria um kriger com as regras do jogo e devolve o retrato que vai para a guerra (como clSnap)
function criarKriger(S, o, nome) {
  S.newGame(nome, 'm1');
  const G = S.getG();
  G.lvl = o.nivel;
  const pts = 5 + (o.nivel - 1) * 3 + o.extra; // 5 iniciais + 3 por nível
  const p = PERFIS[o.perfil];
  if (!p) throw new Error('Perfil desconhecido: ' + o.perfil);
  G.attr = { for: 5 + Math.round(pts * p.for), des: 5 + Math.round(pts * p.des), vig: 5 + Math.round(pts * p.vig), sab: 5 + Math.round(pts * p.sab) };
  G.pts = 0;
  S.SLOTS.forEach(s => {
    const it = o.qual === 'lendario' ? (s === 'arma' ? S.mkLegend(o.nivel, 'matador') : s === 'pulseira' ? S.mkItem('pulseira', o.nivel, 3, 0) : S.mkLegend(o.nivel, 'lobo_' + s)) : S.mkMythic(o.nivel, 'valq_' + s, o.forja);
    it.f = o.forja;
    if (o.runas > 0) it.r = it.r.map((x, i) => ({ k: RU[s][i % 2], l: o.runas }));
    G.eq[s] = it;
  });
  const h = S.heroStats();
  return { nm: nome, lvl: G.lvl, s: { hp: h.hp, d: h.d, arm: h.arm, des: h.des, sab: h.sab, crit: h.crit, blk: h.blk, vamp: h.vamp }, pw: S.power(h) };
}

function main() {
  const o = args();
  const S = carregar(o.jogo);
  S.setEN(false);
  const deuses = S.CLGOD.map((d, g) => ({ g, nome: d[0], lvl: d[2] })).filter(d => !o.deus || d.nome.toLowerCase().includes(o.deus.toLowerCase()));
  if (!deuses.length) { console.error('Não há nenhum adversário com esse nome.'); process.exit(1); }

  // um grupo de krigers diferentes (os itens têm sorte nos bónus, por isso cada um é um pouco diferente)
  const grupo = [];
  for (let i = 0; i < o.kMax; i++) grupo.push(criarKriger(S, o, 'Kriger ' + (i + 1)));
  const pwMedio = Math.round(grupo.reduce((a, k) => a + k.pw, 0) / grupo.length);

  console.log(`\nMin Kriger — simulador das guerras de clã`);
  console.log(`Krigers: nível ${o.nivel}, ${o.qual === 'lendario' ? 'lendário (Lobo de Sangue)' : 'mítico (Valquíria)'} +${o.forja}, runas ${o.runas || 'nenhuma'}, pontos ${o.perfil}${o.extra ? ' +' + o.extra : ''} · poder médio ${pwMedio.toLocaleString('pt-PT')}`);
  console.log(`${o.guerras} guerras por caso · "vence" = pelo menos ${o.alvo}% de vitórias\n`);

  const ns = []; for (let n = o.kMin; n <= o.kMax; n++) ns.push(n);
  const cab = 'Adversário'.padEnd(20) + 'Nív.'.padStart(5) + ns.map(n => (n + 'k').padStart(6)).join('') + '   precisa';
  console.log(cab); console.log('-'.repeat(cab.length));
  const linhas = [['adversario', 'nivel', ...ns.map(n => n + ' krigers'), 'precisa']];

  for (const d of deuses) {
    const res = [];
    let precisa = null;
    for (const n of ns) {
      let v = 0;
      for (let t = 0; t < o.guerras; t++) {
        const acc = {};
        for (let i = 0; i < n; i++) { const k = grupo[i]; acc['k' + i] = { nm: k.nm, lvl: k.lvl, av: '', s: k.s }; }
        const r = S.clFight({ id: `sim_${d.g}_${n}_${t}`, g: d.g, acc, test: 1 });
        if (r.win) v++;
      }
      const pct = Math.round(v / o.guerras * 100);
      res.push(pct);
      if (precisa === null && pct >= o.alvo) precisa = n;
    }
    const txt = precisa === null ? `mais de ${o.kMax}` : `${precisa} kriger${precisa > 1 ? 's' : ''}`;
    console.log(d.nome.padEnd(20) + String(d.lvl).padStart(5) + res.map(p => (p + '%').padStart(6)).join('') + '   ' + txt);
    linhas.push([d.nome, d.lvl, ...res, precisa === null ? '' : precisa]);
  }
  if (o.csv) { require('fs').writeFileSync(o.csv, linhas.map(l => l.join(';')).join('\n')); console.log('\nResultados guardados em ' + o.csv); }
  console.log('');
}

main();
