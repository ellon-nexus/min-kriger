// Carrega o código verdadeiro do Min Kriger num browser falso (jsdom) e expõe as funções de combate.
// Assim o simulador usa sempre as mesmas regras que o jogo publicado.
const fs = require('fs');
const path = require('path');
const { JSDOM } = require('jsdom');

function carregar(ficheiroHtml) {
  const html = fs.readFileSync(ficheiroHtml, 'utf8');
  // o jogo é o maior <script> do ficheiro (os outros só carregam bibliotecas)
  const scripts = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let js = scripts.sort((a, b) => b.length - a.length)[0];
  // expõe o que o simulador precisa, mesmo antes da linha window.__MK do jogo
  const expor = 'window.__SIM={setG:function(x){G=x;},getG:function(){return G;},newGame:newGame,mkItem:mkItem,mkMythic:mkMythic,mkLegend:mkLegend,' +
    'heroStats:heroStats,power:power,enemy:enemy,fight:fight,clBoss:clBoss,clFight:clFight,CLGOD:CLGOD,CLGK:CLGK,CLNEED:CLNEED,CLMIN:CLMIN,SLOTS:SLOTS,setEN:function(v){EN=v;}};\n';
  const i = js.indexOf('/* ============ arranque ============ */');
  if (i < 0) throw new Error('Não encontrei o arranque do jogo: o código mudou de forma.');
  js = js.slice(0, i) + expor + 'return;\n' + js.slice(i); // não arranca a interface
  js = js.replace(/^\s*\(function\(\)\{/, '(function(){');

  const dom = new JSDOM('<!DOCTYPE html><body></body>', { url: 'https://minkriger.local/', runScripts: 'outside-only', pretendToBeVisual: true });
  const w = dom.window;
  w.fetch = () => Promise.reject(new Error('sem rede'));
  w.AudioContext = undefined;
  w.eval(js);
  if (!w.__SIM) throw new Error('O jogo não carregou.');
  return w.__SIM;
}

module.exports = { carregar };
