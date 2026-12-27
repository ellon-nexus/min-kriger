# Min Kriger — instruções para a Claude

O dono do jogo é tratado por **Mestre**. Responder sempre em **português de Portugal**, curto e direto.

## O jogo
Jogo de browser viking (género Gladiatus) em https://minkriger.com. O jogador é o **kriger**; moeda **prata**, moeda rara **Pedras do Sol**. Sem nível máximo. Sem pagamentos com dinheiro real (por agora).
Áreas: Aldeia, Kriger, Taberna (missões D–SS), Masmorras (+ Yggdrasil, + Yule no Natal), Holmgang, Clã (guerras contra deuses, drakkar do clã, Alþingi), Jötunn (Bergrisi, antes «Titã»; no código continua `tita`), Mensagens/Relatórios, Porto (Mercador, Ferreiro/Oficina, Eremita, mercado negro), Ranking, Guia.
**Já não existem** (só ficou código antigo, não mexer nem perguntar por eles): treino com tempo (`train`), caçadas (`raid`), grutas (`tomb`). Os pontos compram-se com prata (`trbuy`).

## Ficheiros
- `index.html` — o jogo inteiro (HTML + CSS + um `<script>`). Textos PT/EN com `L("pt","en")`. Muito grande: procurar com `grep -o '.\{80\}nome.\{80\}'`, nunca ler inteiro.
- `sb.js` — Supabase (contas, nuvem, `MKSB.mk.*`). `sw.js` — PWA e avisos. `supabase/*.sql` e `supabase/functions/push/` — servidor.
- `simulador/` — jsdom com o `index.html` verdadeiro. `verificar.js` (obrigatório antes de publicar), `carimbo.sh` (ao publicar), `kraken.js` (deuses do clã).
- `HISTORICO.md` — tudo o que já se fez, por data, com nomes de funções e constantes. **Só ler a secção que interessa** (`grep -n '^## ' HISTORICO.md` e depois ler as linhas certas).
- Repositório `ellon-nexus/min-kriger` (ramo `main`; `refinados` é cópia; `arte` tem originais de imagens e a pasta `play/`).

## Servidor
Supabase `pftadbudnhjomkiynyrj`. Gravações em `docs` (`col like 'data/users/%'`, campo `data->>'g'`). Tabelas novas precisam de `grant` explícito. Nunca pôr chaves privadas no git (VAPID só em `push_cfg`).

## Regras de trabalho
- **Publicar só quando o Mestre disser.** Juntar o que se faz num dia num só pacote.
- Antes de publicar: tirar as gravações reais (`select json_agg(data->>'g') from docs where col like 'data/users/%' and updated_at > now()-interval '2 days'`, guardar o array em `/tmp/saves.json`) e correr `cd simulador && NODE_PATH=$(npm root -g) node verificar.js /tmp/saves.json`. Só se publica com «Tudo bem». Atividade ou página nova → acrescentar ao `verificar.js`.
- Ao publicar: `sh simulador/carimbo.sh`, commit, `git fetch -q origin && git merge-base --is-ancestor origin/main main && git push -q origin main:main && git push -q -f origin main:refinados`.
- Ficha de novidades (só quando o Mestre quiser anunciar): passar `[NOTES_D[0],NOTES_D[1],NOTES]` para o fim de `NOTES_H`, depois mudar `NOTES`, `NOTES_D`, `NOTES_V`.
- Alterações pequenas e testadas (telemóvel 390 px e PC 1280 px). Equilíbrio com o simulador, não com palpites. **Confirmar no código que uma coisa existe antes de falar dela.**
- Depois de cada mudança, uma entrada curta no fim do `HISTORICO.md` (data, o quê, nomes no código). Este ficheiro só muda se mudar uma regra.

## Regras do Mestre para o jogo
- Nunca mostrar probabilidades nem fórmulas aos jogadores. Não usar a palavra «escalões». Não dar pistas da melhor distribuição de atributos.
- Na Taberna não se perde (só a SS). Dificuldade fica para masmorras, Árvore, eventos e clã.
- Eventos de 2027: o calendário de festas está no `HISTORICO.md` («Calendário de festas para eventos em 2027»). Cerca de 3 semanas antes de cada data forte, lembrar o Mestre para se pensar no evento.
- Sem repetições: masmorras e eventos acabam quando vencidos (só o clã repete). Prémios sem peças repetidas. Nada se perde com o armazém cheio (Árvore usa a fila `G.ygq`).
- Armas nunca aparecem no retrato.
- Raridade por nível (`QLV`): Raro 11, Épico 21, Lendário 36, Mítico 71; regra única de bloqueio em `lockMsgs`/`canUse`.
- Bênção dos erros (`bugBless`, via `GIFTS`) a quem reporta um erro, quando o Mestre pedir.

## Segurança
Não escrevo palavras-passe nem colo chaves de API (o Mestre faz). Não introduzo números de identificação, IBAN nem códigos de SMS/2FA. Não leio a chave de assinatura da app.

## Imagens
Feitas no ChatGPT pelo browser integrado do Mac do Mestre (como fazer: `HISTORICO.md`, secções «Retratos com o conjunto de Yule», «Krigers novos» e «ChatGPT a partir do Mac»). Ferramentas de corte e de trazer imagens em `ferramentas/` (`cutout.py`, `cut9i.py`, `grab.py`, `grab2.py`, `buildh.py`, `hairfix.py`); algumas esperam os originais em `mk/art/`, que não estão no git.
