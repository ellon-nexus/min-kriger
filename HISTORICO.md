# Min Kriger — instruções para a Claude

O dono do jogo é tratado por **Mestre**. Responder sempre em **português de Portugal**.

## O que é
Jogo de browser viking, inspirado no género do Gladiatus, sem pagamentos. O jogador é o **kriger**. A moeda é a **prata**; as **Pedras do Sol** são a moeda rara.
Áreas: Aldeia, Kriger (atributos, equipamento, armazém), Taberna (missões), Masmorras, Holmgang (1 contra 1), Clã (guerras contra deuses), Mensagens, Porto (Mercador Asbjørn, Ferreiro Hallgrim, Eremita Ørn), Ranking, Guia.

## Ficheiros
- `index.html` — o jogo inteiro (HTML + CSS + um único `<script>`). Textos em PT e EN com `L("pt","en")`.
- `registo.html` — página de registo e Termos (ainda sem servidor).
- `img/` — imagens (webp). Os caminhos no código são relativos, por exemplo `img/cl/g1.webp`.
- `simulador/` — simulador de equilíbrio das guerras de clã. Carrega o `index.html` verdadeiro num browser falso (jsdom), por isso segue sempre as regras do jogo. `cd simulador && npm install && node simular.js --help`.

## Estado da migração (30-11-2026)
O jogo nasceu como página da Claude (artifact `c08c6db4-a6d6-44f8-8ef3-43623e9aac81`). Lá, quatro coisas dependem da Claude e deixam de funcionar fora dela:
contas/login (`window.claude`), gravação na nuvem, ranking e clãs (base de dados do artifact: `ranking`, `clans`).
Plano: publicar com GitHub Pages, ligar o domínio do Mestre, e trocar essas quatro coisas por um serviço próprio (ex.: Supabase), com login por email/Google e migração do progresso dos jogadores atuais.

## Contas (30-11-2026)
- Fora da Claude só se joga com conta (Supabase, `sb.js`). Sem sessão aparece o ecrã de entrada (`gate()` no arranque do `index.html`).
- Projeto Supabase `pftadbudnhjomkiynyrj`; tabela `docs` (ver `supabase/esquema.sql`). A chave em `sb.js` é a pública.
- Fase de testes (temporada 2, `SEASON=2`): `BETA=false` (tudo custa). Gravações de temporadas anteriores são ignoradas fora da Claude.
- Começa-se no nível 1. Ao criar o kriger abre uma só mensagem, "Bem-vindo a Hrafnvik" (`boostBeta`), por cima da Taberna: boas-vindas, a bênção da fase beta (+100 de prata, +20 pontos, pulseira Lágrima de Rán) e o botão Equipar a pulseira.
- Desbloqueios por nível (`UNL`): Forja 2, Comércio 3, Duelos 4, Runas 5, Masmorras 6, Drakkar 7, Clã 10. Ao subir, aparece uma mensagem e o jogo abre a página nova com uma explicação (`tutTick`).
- Os primeiros níveis são mais rápidos (`need`): fator 0,2 no nível 1 que sobe 0,06 por nível até 1 no nível 15.

## Regras de trabalho
- Atualizações em pacote: o que se faz num dia sai junto numa só publicação, quando o Mestre disser; não publicar cada ideia sozinha. Pacote de 8-12-2026 (Yule no retrato, lendários 10%/15%, 7 krigers novos, grelha de retratos) publicado às 13h30 com a ficha `NOTES_V="2026-12-08"`.
- Fazer alterações pequenas e testadas; nunca reescrever o ficheiro inteiro de memória.
- **Antes de cada publicação** (19-12-2026, pedido do Mestre depois do erro da SS): correr `cd simulador && NODE_PATH=$(npm root -g) node verificar.js gravacoes.json` com as gravações reais tiradas na hora (`select json_agg(data->>'g') from docs where col like 'data/users/%'`, guardar o array num ficheiro). Verifica constantes por definir, o fim de cada atividade (missões D–SS, masmorra, chefe, Árvore, Yule, saque, treino, gruta) a ganhar e a perder com relatório, e todas as páginas e separadores no PC e no telemóvel. Só se publica com «Tudo bem». Ao acrescentar uma atividade ou página nova, acrescentá-la ao `verificar.js`.
- **Ao publicar** (20-12-2026): correr `sh simulador/carimbo.sh` antes do último commit. Muda o `BUILD` do `index.html` e o `version.txt`; ao abrir, o jogo compara-os e, se a página for velha (cópia da cache do telemóvel), vai buscar a nova por `?b=<versão>` (`buildChk`; o `verTick` de 5 em 5 min faz o mesmo).
- Testar no telemóvel (360–430 px) e no PC antes de publicar. No telemóvel o armazém mostra 2 páginas de 5 colunas.
- Equilíbrio: usar o simulador em vez de palpites. Os deuses do clã estão afinados para ~10 krigers do nível do deus (Caranguejo nível 37 com lendário +5, até Odin nível 160 com mítico +10).
- O jogo não tem nível máximo. Sem pagamentos com dinheiro real.

## Suporte (2-12-2026)
- No fim do Guia há um formulário de Suporte. Cada pedido fica em `docs` com `col='suporte'`, caminho `suporte/<uid>_<hora>`; o jogador só vê os seus.
- Para ver os pedidos: `select path, data from docs where col='suporte' order by updated_at desc`.
- Para responder: acrescentar `{"x":"texto","t":<ms>}` a `data->'resp'` (e `data.st='resolvido'` se for o caso). A resposta chega ao jogador como mensagem (`supLoad`).

## Recomendações (2-12-2026)
- Ao criar o kriger há o campo opcional «Quem te recomendou?» (nome de um kriger do ranking). Fica em `G.ref={uid,nm}`.
- Ao chegar ao nível 10, o recomendado grava `refs/<uid de quem recomendou>_<uid dele>` e ganha 5 Pedras do Sol; quem recomendou encontra o documento (`refTick`, de 5 em 5 min) e ganha 5. Regras na tabela `docs`: uma recomendação por jogador, sem auto-recomendação, nível 10 no ranking. Cada kriger só recebe prémio por 3 recomendações (`REF_MAX`).
- Limpeza: contas paradas no nível 10–11 e sem atividade há 6 meses são apagadas todos os dias às 4h17 (função `public.limpar_contas_inativas`, pg_cron) e o email fica bloqueado (`public.emails_bloqueados`, só o sha256; gatilho em `auth.users`).

## Atributos e poder (2-12-2026)
- Destreza e Inteligência pesam tanto como Força e Vigor (`AP` e `apFrac` antes de `heroStats`): Destreza dá crítico e esquiva extra, Inteligência fura a defesa (`pen`) e aumenta o dano. O efeito depende do peso do atributo no total dos quatro (com equipamento e treino), não do nível. Monstros e deuses não mudaram.
- O poder (`power`) compara o kriger com três monstros de referência fixos (níveis 20, 60 e 120, `PW_REF`): quanto aguenta e quanto fere. Como as referências não mudam com o nível, subir de nível nunca baixa o poder (4-12-2026). Afinado com simulações de 10 distribuições de pontos nos níveis 20, 60 e 120.

## Atualização de 4-12-2026 (mercado negro e outros)
- Mercado negro (Porto, NPC «Thorfinn, o Negociante», antes «Sombra»; `vNegro`, `mk*`): nível 20, sem taxa, prata e/ou Pedras do Sol, anúncios de 3 dias, até 10 por jogador. No Supabase: tabela `public.mercado` e funções `mk_vender`, `mk_comprar`, `mk_cancelar`, `mk_fechar` (`supabase/mercado.sql`). O jogo recolhe vendas, devoluções e compras em `mkSettle` (`G.mkGot` evita receber duas vezes; `G.mkPend` é uma compra a meio). A Lágrima de Rán não se vende. Imagem do Thorfinn: `img/npc/negro.webp`.
- Suporte: botão ✉ no topo, mensagem a todos (`supNews`) e até 3 capturas por pedido, guardadas em `supimg/<pedido>_<n>` (JPEG até 1280 px). Ver: `select path, data->>'img' from docs where col='supimg'`.
- Pulseira dos testadores fixa a 40 em cada atributo (`BETA_B`, `fixBeta` acerta as antigas).
- Mudar de nome por 5 Pedras do Sol (`renameBox`, ação `rename`), na janela do retrato; nome único no ranking.
- Poder antes de equipar (`powSwap`), com aviso de runas e forja da peça atual.
- Atributos: o número principal junta pontos de nível e comprados/treinados; o verde é só do equipamento.
- Cores das runas pelo nível (`RQ`): 1 cinzento, 2 verde, 3 azul, 4 roxo, 5 laranja.
- Forja: Pedra do Ferreiro e Selo de Thor como interruptores explicados (`fxBox`). Mesa das runas: lista «Podes fundir» com «Pôr na mesa» (`rput3`), legenda 1-2-3-resultado, guia fechado por defeito (`G.rgOpen`).
- Aviso a correr no topo (`avisoHtml`): documento `avisos/geral` com `{"pt","en","ate":<ms>,"id"}`; o jogo lê de 3 em 3 min. Mudar só pelo SQL (o jogador pode fechar com ✕, fica em `G.avisoX`). Exemplo: `insert into docs(path,col,data) values('avisos/geral','avisos','{"id":"a1","pt":"Atualização às 16h","en":"Update at 4 pm","ate":1796400000000}') on conflict(path) do update set data=excluded.data;`
- Masmorra de Yule (evento de Natal, `vYule`, `YMON`, `YMULT`, `finishYule`): de 4-12-2026 às 16h a 6-1-2027 (`YULE_START`/`YULE_END`), cartão ao lado da masmorra atual. Como uma masmorra normal: um monstro de cada vez (`G.yule.f`), por ordem; depois do 10.º acaba (sem repetições, como em todo o jogo menos o clã). 10 monstros (níveis 10, 20, 40…180, imagens `img/yule/m1..10.webp`, fundo `img/bg/yule.webp`), só aparecem aqui. espera de 1 hora partilhada com a masmorra normal (`yuleCdSet`); vitória: 70% de peça do Conjunto de Yule (`yule_*`, UNIQ com `ev:1`, fora dos lendários/míticos ao acaso), 10% mítica. Força afinada: kriger do nível com raras +2 ganha ~metade.
- Evento de Natal no topo (`evBan`, botão «Evento Natal» ao lado do dos erros, `openNatal`): explica a Masmorra de Yule e dá +10% de prata enquanto `yuleOn()` (em `heroStats().ouro`).
- Ficha de novidades (`NOTES_V`, `NOTES`, `notesTick`): aparece a quem entra pela primeira vez depois da versão nova, até carregar «Li tudo». Para a próxima atualização: mudar `NOTES_V` e o texto.
- Sem feridas (4-12-2026): `wound` repõe sempre a vida cheia, ganhe ou perca. As poções ficam sem uso por agora; as poções continuam no jogo; o Mestre quer mais tarde poções de força, vida ou defesa que duram X horas.

## Atualização de 6-12-2026 (nível dos itens e missões SS)
- Nível dos itens: as peças que caem saem no máximo 3 níveis acima do kriger (`DROP_UP`, `dropL`, usado em `lootItem` e nas grutas antigas). Só se equipa até ao próprio nível (`lvlOk` em `equip`; mensagem «Não tens nível para usar este equipamento»). A Lágrima de Rán (`u:"safira"`) é exceção e continua sem se poder vender. As peças já equipadas ficam. As lojas do Porto (`shop`, `solShop`) vendem só até ao nível do kriger.
- Missões SS (grau 5 em `GR`, peso 0,5 em `GRW`): a Sombra, espelho exato do kriger no momento da luta (`misFoe` com `m.sh`), luta com `fight(...,{coin:1})` = cara ou coroa (~50%). Prémio: o dobro da prata e XP de uma S (calculado ao nível da S), `SS_PTS`=3 pontos de atributo, `SS_ITEM`=20% de peça (`SS_MYTH`=20% mítica, senão lendária). Imagem: o retrato do jogador, escuro e virado (`.bsh`).
- Ficha de novidades `NOTES_V="2026-12-06"`.
- Clã (6-12-2026): depois de o Jarl marcar a guerra, os membros têm 12 horas para aceitar (`CL_WAR_WAIT`) e a luta é no fim desse prazo; só se marca uma guerra de 4 em 4 dias, contados desde que foi marcada (`CL_CD`, `clCd`; as marcadas antes tinham 7 dias e `clCd` desconta 3).
- Clã (6-12-2026): membro aceite fica com a hora de entrada em `x.jn[uid]` e só vai à guerra ao fim de 24 h (`CL_NEW`, `clNewLeft`; quem já estava antes e o fundador não esperam). Quem sai espera 72 h para se candidatar ou fundar outro (`CL_LEFT`, `G.claLeft`, `clLeftWait`). A expulsão também conta: `clKick` grava `x.kick[uid]` e o expulso, ao abrir o jogo, fica com a espera a partir dessa hora e recebe mensagem. Quando o Jarl marca guerra, cada membro recebe uma mensagem ao abrir o jogo (`clAfter`, `G.clwn`).
- Clã (6-12-2026): Hersir, o posto abaixo do Jarl (no código «oficiais»: `x.off[uid]`, botão «Tornar Hersir» só para o Jarl; `clOfficer`, `clLead`) marcam guerras, aceitam/apagam candidaturas e expulsam membros (não o Jarl nem outros oficiais). Cada membro grava `x.seen[uid]` ao abrir o jogo (de 6 em 6 h); se o Jarl ficar 30 dias sem aparecer (`CL_AWAY`, `clJarlAway`), um oficial vê «Tornar-me Jarl» (`clTake`). Se o Jarl sair, o comando passa primeiro para um oficial.

## Atualização de 7-12-2026 (publicada sem aviso)
- Nível da peça à vista (`lvTag`) na janela da peça, na caixa do rato e nas lojas; vermelho se o kriger ainda não o tem.
- Abreviatura do clã (`x.tag`, 4 letras A-Z, única; `clTagNorm`, `clTagErr`, `clSetTag`): pedida ao fundar, o Jarl muda-a na página do clã. Cada membro guarda-a em `G.claTag` e envia-a ao ranking (`ct`). No ranking a 4.ª coluna passou de Nível (repetido) para Clã; o perfil também mostra o clã. Ragnarök = RGNK (já gravado no Supabase). Ao publicar preenchi `ct` nos documentos do ranking dos membros atuais.
- A abreviatura no ranking e no perfil vem da lista dos clãs (`rkTag`, campo `mids` em `clanList`), não do `ct` gravado por cada jogador, para não haver atrasos.
- Ranking (7-12-2026): dois separadores, Jogadores (Nível, Honra, Semana; Poder no fim menos na Semana, `rkPw` a partir da ficha `snap`) e Clãs; os Chefes saíram.
- Ranking dos clãs: separador «Clãs» no ranking (`RKMODE="clas"`), ordenado por deuses vencidos, depois poder somado dos membros (campos `won`, `pw`, `ship` em `clanList`).
- Mercado negro: procurar por peça (`MK.s`, select `mkfs`) e nível mínimo (`MK.lmin`, input `mkfl`; atenção: `mks` é o campo das Pedras do Sol na venda); com qualquer destes, só aparece equipamento.

## Página do clã (7-12-2026, publicada)
- Alþingi, o chat do clã (`CHAT`, `chatLoad`, `chatSend`, `chatPaint`; caixa `#alpbox`, campo `#alpin`, Enter envia): docs `clachat/<id do clã>/<hora>_<uid>` = `{u,nm,x,t}`, últimas 50, até 200 letras, 3 s entre mensagens. Lê de 12 em 12 s na página do clã e de 3 em 3 min fora dela (mensagens novas contam no número do separador Clã, `G.chatSeen`). `render()` guarda o texto escrito em `#alpin`. `supabase/alpingi.sql` já aplicado (função `e_membro_do_cla`, políticas só para membros, pg_cron `limpar_alpingi` às 4h37 apaga mensagens com mais de 14 dias).
- Membros do clã com a posição no ranking por nível (`rkPos`).
- Mural (`x.mural`, `clMural`) no topo do clã e mensagem de boas-vindas (`x.wel`, `clWel`), mural até 500 letras e boas-vindas até 1500, com mudanças de linha (`CL_TXT`, `CL_WEL`, `clTxt`), ambos escritos pelo Jarl ou Hersir; quem é aceite recebe a mensagem de boas-vindas ao abrir o jogo.
- Registo do clã (`x.log`, `clLog`, últimas 40): entradas, saídas, expulsões, Hersir, Jarl novo, guerras marcadas, resultados e doações ao drakkar.
- Herói da guerra: **retirado a 19-12-2026** (o dano é objetivo de todos): sem Pedras do Sol, sem ⭐, sem menção. `clFight` ainda devolve `hero` e fica `x.last.hero`, sem uso; `CL_HERO_SOL` sem uso.
- «visto: hoje/ontem/há N dias» por membro (`clAgo(clSeen())`).
- `render()` guarda o que está escrito nos campos do clã (`KEEP_IN`), e as atualizações automáticas (`clanLoad`, `clMut`, `rankLoad`, `clanList`) usam `softRender`, que espera o jogador acabar de escrever (`typing`, `RPEND`).
- Ideia 5 (estandarte do clã) fica para quando o Mestre estiver no PC.

## Separadores do clã (7-12-2026, publicado)
- Clã com 3 separadores (`CLSUB`, ação `clsub`; ao entrar no Clã volta sempre a «Início»):
  - Início: mural (ou, se não houver, a mensagem de boas-vindas), ranking do clã (por nível, com «geral #N» e «visto»), Hersir, candidaturas, definições, mural/boas-vindas, registo, sair.
  - Alþingi: só o chat (caixa maior; o número de mensagens novas aparece no botão; `G.chatSeen` só conta neste separador).
  - Drakkar e guerras: drakkar e doações, marcar guerra, adversários, última guerra e a classificação de dano de cada um (`x.last.dmg`, gravado a partir de `clFight().dmg`).

## Sincronização entre aparelhos (7-12-2026)
- `SYNCT` = hora (`G.t`) da última gravação que este aparelho leu ou escreveu na nuvem. Em `pull()`, se a nuvem tem outra hora, outro aparelho gravou entretanto e este adota-a (não a apaga com uma cópia velha). Antes, um aparelho parado (ex.: PC) que recebesse um clique gravava por cima e as missões começadas no telemóvel desapareciam.
- O evento `focus` também segura os cliques (`hold()`) até a nuvem responder.
- `navFix()` redesenha a barra de baixo ao voltar ao jogo (`visibilitychange`, `pageshow`, `resize`).
- `MYT` guarda as horas das gravações feitas por este aparelho: uma leitura que apanha a nossa própria escrita a meio não conta como «outro aparelho».
- A lista da taberna grava-se logo depois de criada (`tav.sv`); antes, se o telemóvel fechasse a página antes dos 20 s, as missões oferecidas mudavam.
- Registo de sincronização em `localStorage` `mk_dbg` (`dbg()`: adoções da nuvem, versão nova); vai em `info.dbg` nos pedidos de suporte.

## Retratos com o conjunto de Yule (8-12-2026, preparado)
- Elmo e armadura de Yule no retrato: código `y` em `gcode`; camadas `img/av/{id}_Ay.webp` (armadura) e `{id}_Hy.webp` (elmo), matrizes `AVM[id].y`. Feitas no ChatGPT (2×2 por kriger: armadura, elmo, os dois) e cortadas com `/home/claude/mk/tools/buildyule.py` (originais em `/home/claude/mk/art/yule/`).
- As armas nunca aparecem no retrato (decisão do Mestre, 8-12-2026), nem as de evento.
- Como gerar imagens no ChatGPT a partir daqui: no browser integrado, carregar as referências com JS (Image com crossOrigin a partir do GitHub Pages → canvas → File → input[type=file] + DataTransfer), escrever com `document.execCommand('insertText')`, carregar no botão «Enviar»; para trazer a imagem, desenhá-la num canvas e devolver o base64 (o resultado grande fica num ficheiro de /tmp/claude-tool-results; `mk/tools/grab.py` extrai-o).
- Lendários (8-12-2026): nos monstros normais das masmorras passam de 40% (masmorras 2–4) / 50% (seguintes) para 10% / 15%; o chefe continua a dar sempre. O Mestre rejeitou «Elevar ao teu nível», Essência e anúncios; conjuntos lendários ficam para mais tarde.

## Krigers novos (8-12-2026, preparado)
- 7 retratos novos: m5 (careca, sem barba, tatuagens), m6 (careca tatuado, barba entrançada), m7 (careca, valknut, barba ruiva), m8 (calvo, barba grisalha), f5 (cabeça rapada tatuada), f6 (loira platinada, tatuagens no rosto), f7 (cabelo curto, cicatriz no olho). Em `AVS`, `AVN`, `AV4` e `AVM`; ids válidos em `avSrc`: `m1..m8`, `f1..f7`.
- Cada um tem 29 ficheiros em `img/av/` (16 combinações clássicas, `A{u,c,s,v,y}`, `H{1,2,3,u,c,s,v,y}`). Feitos no ChatGPT com 4 pedidos por kriger (3×3 clássico; 2×2 A3/H3/Yule; 2×2 armaduras dos conjuntos com os ícones `st_*_armadura_t` como referência; 2×2 elmos `m1_H*`/`f1_H*`) e montados com `/home/claude/mk/tools/buildnew.py <id>` (originais em `/home/claude/mk/art/novos/`).
- Escolha do retrato (criação e «Mudar o retrato») passou a grelha de miniaturas (`avGrid`, CSS `.avg`/`.avt`); na criação fica um cartão grande do escolhido por cima.
- Truques do ChatGPT: o rascunho da página inicial fica guardado (limpar o editor antes de escrever); usar o editor visível (há um escondido para editar mensagens); nos pedidos seguintes dizer «a personagem da grelha 3×3 que geraste», senão ele copia a cara das referências.

## Drakkar do clã e saques (8-12-2026 à noite, publicado às 20h35, ficha `NOTES_V="2026-12-08b"`)
- Saques do drakkar pessoal: prata ×1,4 (`saqGold`, fator 4,2), um pouco de XP (`xpFor(G.lvl,h)`), recursos que crescem com as horas (madeira, ferro, peles e, às vezes, dentes), e espólio por duração em `SAQL` (2 h peça às vezes; 4 h peça/runa/âmbar às vezes; 8 h peça garantida, runa/âmbar às vezes e 1 Pedra do Sol). Botões só com a duração (o Mestre pediu para tirar o «~» e também os ícones por baixo; `saqIcons` ficou sem uso). Não mostrar probabilidades aos jogadores.
- Drakkar do clã redesenhado (5 níveis realistas: 6, 10, 9, 12 e 14 escudos visíveis (o 3 refeito com 10 pares de remos); o Mestre achou 20 e 30 remos um exagero, por isso os níveis 4 e 5 crescem em tamanho e talha, não em remos). Ficheiros `img/cl/ship{1..5}.webp` (vela em lã crua e escudos em madeira crua) e `ship{n}_m.png` (máscara: vermelho = vela, verde = escudos sem a bossa). Posições dos escudos e caixa da vela em `SHIPSH`. Feitos no ChatGPT (imagem + cópia com vela magenta e escudos ciano) e montados com `/home/claude/mk/tools/shipmask.py <n>` (GrabCut; originais em `/home/claude/mk/art/ships/`).
- Personalização (`x.look`, `clLook`, `LOOK0`, `shipLookBox`, `shipLookSave`, ações `shlook`, `lkset`, `lkalt`, `lkreset`, `lksave`): Jarl e Hersir, grátis. Vela lisa/riscas/losangos/xadrez, escudos liso/metades/quartos/cruz/espiral, cores só de tintas da época (`DYES`), alternar escudos. O jogo pinta no canvas (`shipSrc`, `shipComp`, cache `SHC`) mantendo luz e textura; fica no registo do clã.
- Símbolo na vela (8-12-2026 à noite, publicado às 20h55 sem ficha de novidades, a pedido do Mestre): 10 símbolos da época (`SYMS`: machados, corvo, corvos, lobo, javali, dragao, serpente, valknut, cornos, martelo; sem Vegvísir nem Ægishjálmur, que são posteriores), imagens `img/cl/sym_<id>.png` (silhueta preta com transparência, 256 px; geradas no ChatGPT numa folha 5×2 e cortadas). No desenho: `x.look.sy` (símbolo, "" = nenhum) e `x.look.sc` (cor, uma das `DYES`). Pintado no centro da vela em `shipComp`, com a luz da vela.
- Saques: o Mestre pediu para tirar os ícones por baixo das horas e o texto do espólio (poluição visual); a página do drakkar mostra só a fala da tripulação e os botões com a duração. As recompensas (sem valores) ficam só no Guia.
- Botão «📖 Saber mais no Guia» no fim de cada página (`GMAP`: separador → [secção do `FAQ`, pergunta a abrir], `guideBtn`, ação `toguia`, `FAQQ` abre e centra a pergunta). Guia com secção nova «Clã» (o que é, Jarl/Hersir, guerras, mudar de clã, drakkar do clã, Alþingi/mural/registo) e a pergunta «O mercado negro?» na secção 8. Ao acrescentar páginas novas, pôr a entrada em `GMAP`.
- Saques também trazem dentes às vezes (60%).

## Raridade dos materiais da forja (10-12-2026, publicado sem aviso)
- Ordem pedida pelo Mestre: Selo de Thor o mais raro, depois a Pedra do Ferreiro, o Cinzel do Eremita o mais comum.
- Masmorras (`dgExtra`): cinzel 6%, pedra 4%, selo 2% (antes 3,5/5/5). Missões (`extraDrops`): cinzel 4%, pedra 2,5%, selo 0,6% (antes 2,5/2/0,6). Grutas antigas: cinzel 3% (antes 1,5) e 6% nos monstros (antes 4). Missões do dia, guerras do clã e lojas sem mudança.

## Missões: rendimento por minuto (10-12-2026, publicado sem aviso)
- Problema: a D (1 a 3 min) rendia mais por minuto do que as outras quando calhava 1 min (nível 40: D de 1 min ~75 prata/min, S ~46). Os jogadores faziam só D e C.
- Agora prata e XP = taxa por minuto × minutos da missão (`GRATE`: D 0,30 · C 0,34 · B 0,38 · A 0,43 · S 0,53 · SS 1,06), em `mkMission`. `GGOLD`/`GXP` ficaram sem uso nas missões. A energia já era 2 por minuto (`misCost`), por isso por energia é igual.
- Resultado (nível 40, prata/min média): D 20 · C 28 · B 35 · A 44 · S 61; a melhor D (28) já não passa a média da C.
- XP por nível (10-12-2026, publicado sem aviso): a partir do nível 10, `need` pede mais XP: +10% no 10, +20% no 11… +50% a partir do 14 (pedido do Mestre: os jogadores subiam depressa demais). Ex.: nível 20 passa de 3983 para 5975 XP; nível 40 de 13 124 para 19 686.
- Bênção dos erros ao Fringer (10-12-2026), por ter reparado que as missões D curtas compensavam mais.

## Raridade por nível (10-12-2026; o Mestre não gosta da palavra «escalões», não a usar nos textos do jogo, publicado a 10-12-2026, ficha `NOTES_V="2026-12-10"`)
- Cada raridade pede um nível (`QLV`): Comum e Bom 1, Raro 11, Épico 21, Lendário 36, Mítico 71 (`qMax`, `tierOk`, `tierMsg`). `equip` recusa com «Precisas do nível X para usar peças …». `lvTag` mostra a raridade a vermelho e «protegida».
- O que cai segue o escalão: `giveItem` passa tudo por `tierCap` (desce para o escalão do kriger; 5% `TIER_NEXT` de vir uma do escalão seguinte; lendário vira `mkLegend`, mítico `rndMythic`). Presentes usam `giveItem(it,1)`. Lojas (`shop`, `solShop`) só geram até `qMax`.
- Exceções: peças de evento (`UNIQ[u].ev`, Yule) e a Lágrima de Rán (`evItem`). A Lágrima saiu do `mythPool` (deixa de cair como mítico).
- Proteção (`tierFix`, `G.tierV`, ao abrir o jogo): peças vestidas acima do escalão ficam `gf` (continuam a contar) e `rf`; as do armazém acima do escalão ficam `rf`. Mensagem «As tuas peças estão protegidas». Despir ou trocar uma peça `gf` pergunta antes (`gfAsk`, `GFOK`); ao sair do corpo perde `gf`.
- Reembolso: `ival` × `RF_MULT` (Raro 3, Épico 4, Lendário 6, Mítico 8) para peças `rf`. As peças `rf`/`gf` não vão para o mercado negro (`mkOk`; aviso na página Vender); só se vendem ao Mercador.
- Nenhuma peça nova fica com nível abaixo do que a raridade pede: `tierCap` sobe o nível da peça para `QLV[q]` (ex.: a peça lendária «de reserva» que cai a um kriger de nível 30 é de nível 36). As peças antigas protegidas ficam como estão.
- Ao publicar (10-12-2026, 11h): as 5 peças do Ellonson à venda acima do nível dele (anúncios 29, 30, 32, 33, 34) foram canceladas no Supabase com `rf:1` e voltam ao armazém por `mkSettle`; mensagem em `GIFTS` (`mkrf1`). As Manoplas de Yule (28) ficaram à venda.
- Simulei masmorras 1 e 2 nos níveis 22–34 com épicos +2: continuam a ganhar-se (89–100%), por isso os monstros não mudaram. Guia: pergunta «Que raridades posso usar?».

## Holmgang (10-12-2026, publicado sem aviso)
- `hgList` escolhe 3 adversários ao acaso entre os de ±5 níveis (antes eram sempre os 3 mais próximos e repetiam); o último adversário (`G.hgLast`, gravado em `doHolm`) não volta logo se houver mais de 3. Pedido de suporte do «vou-te montar». Os 5 pedidos de suporte foram respondidos e marcados como resolvidos.
- Guia revisto (10-12-2026): chefe das masmorras (lendário só a partir do 36), míticos (nível 71, sem percentagens), missões (rendem mais por minuto quanto mais difíceis), Holmgang (adversários ao acaso), Mercador (lendário na Banca do Sol a partir do 36, mítico do 71, peças protegidas valem mais), raridades (peças protegidas). A secção «Fase de testes» só aparece com `BETA=true`.

## Recursos refinados (10-12-2026, revisto a 11-12 com o Mestre, publicado a 11-12 com a ficha `NOTES_V="2026-12-11"`)
- Problema: os krigers do nível 33–40 tinham 1800–2800 de ferro/peles; cada missão dava ~13 recursos, fosse uma D de 2 min ou uma S.
- Refinar no Ferreiro (`refBox`, `refine`, ação `refine`, CSS `.refl/.refr`): 100 (`RMAT_N`) Ferro→Aço nórdico (`aco`), Peles→Couro curtido (`couro`), Madeira→Teixo seco (`teixo`), Dentes→Marfim polido (`marfim`), mais `refFee()` = 50 + 3×nível de prata por refinado. Estão em `MATS` (valor = 100× o recurso normal); `BMATS` é a lista dos recursos normais (usada nas bênçãos, em vez de `Object.keys(MATS)`).
- Forja: `forgeCost` devolve `rk`/`rn` (`refNeed`): lendários 1 refinado do +1 ao +5, 2 do +6 ao +8, 3 no +9 e +10 (17 até +10); míticos o dobro. O refinado de cada peça está em `RSLOT`: elmo, arma e pulseira aço; armadura, luvas e botas couro; escudo teixo; colar e anel marfim (o âmbar não se refina).
- Missões: `dropMats(...,sc)` com `sc = minutos/8` nas missões da Taberna (D ~3 recursos, S ~33; ~2 por minuto). Masmorras, saques e grutas iguais.
- Ícones `img/it/mat_{aco,couro,teixo,marfim}.webp` feitos no ChatGPT a 11-12-2026 (grelha 2×2 com os 4 ícones normais como referência; original em `/home/claude/mk/art/ref/grid.jpg`). Guia: pergunta «Recursos refinados?» na secção Equipamento e forja.
- Separador «Oficina» (11-12-2026, pedido do Mestre): na página do Ferreiro há os separadores Forja / Oficina (`FSUB`, ação `fsub`); a refinação (`refBox`) está só na Oficina. Na Forja, se faltar o refinado, aparece o botão «Fazer <refinado> na Oficina».

## Cinzéis da bênção dos erros (11-12-2026, publicado sem aviso)
- `bugBless(n)` passou a dar também n Cinzéis do Eremita. Compensação (`chisComp`, presente `chis1` em `GIFTS`) de 1 cinzel por cada bênção dada antes: Fringer 1, Bejnardo 9, Ellonson 8, ODIN 4, RDSA 14.

## Masmorras mais duras (11-12-2026, publicado; o Mestre escolheu «Médio»; depois substituído por «Jogo mais difícil»)
- Problema: krigers de nível 23–36 venciam masmorras com monstros de nível 60–90 (simulação com os krigers reais ODIN, Calas, Zack, Ellonson; `/tmp/chk55.js`, dados em `/tmp/players.json`).
- `DGB[d]=[1.º piso, último piso antes do chefe, chefe]` multiplica a força dos monstros em `dgFoe` (`dgBoost`, interpolado pelos pisos). Afinado (`/tmp/chk57.js`) para que um kriger típico (raridade máxima do nível, forja +3, 4 pontos/nível, treino 1,4×nível em cada atributo, Lágrima de Rán +8) com ~2/3 do nível dos monstros ganhe ~50%.
- Nível para 50% no chefe: M1 10, M2 21, M3 28, M4 42, M5 50, M6 69, M7 (Hel) 85 (antes 1, 7, 12, 21, 31, 36, 74). M6 e M7 com +20% a pedido do Mestre (11-12-2026).
- Masmorras já vencidas ficam vencidas; quem está a meio apanha os pisos novos (decisão do Mestre).

## Poções retiradas (11-12-2026, publicado, pedido do Mestre)
- Já não se vendem no Mercador, não caem nas missões/masmorras e o kriger novo não começa com 2. Saiu da Aldeia a frase «A vida volta sozinha… As poções aceleram» e o botão «Beber uma poção»; textos do Mercador e do Guia sem poções.
- `potGone()` (corre em `giftTick` depois de `tierFix`, uma vez, `G.potV`): tira as poções do armazém e paga o preço do Mercador (pequena 30, grande 80) com mensagem. Havia 279 poções em 21 jogadores.
- `POTS`, `drink`, `iname`/`icon` ficam no código para mensagens antigas e para as poções de X horas que o Mestre quer um dia.

## Equipamento novo (11-12-2026, publicado, aprovado pelo Mestre)
- Ferro Negro (lendário): `UNIQ.ferro_armadura`, `ferro_elmo`, `ferro_escudo` (imagens `img/it/u_ferro_*`). Mítico: `UNIQ.fende` (Fende-Montanhas, machado duplo, `u_fende_t.webp`). Estilo realista pedido pelo Mestre (fugir do estilo fantasia das valquírias).
- Desenhos novos de peças normais, cada um só numa raridade (`DSG`, campo `it.ds`, em `mkItem`/`itSrc`/`iname`): Espada Ulfberht (épica, `arma7_t`), Lança de Caça (rara, `arma8_t`), Botas de Guarda (épicas, `botas4`), Bracelete dos Lobos (rara, `pulseira4`).
- Retrato: código `n` em `gcode` (`ferro_*`), camadas `img/av/{id}_An.webp` e `_Hn.webp` e `AVM[id].n` para os 15 krigers. Feitas no ChatGPT (2×2: armadura, elmo, os dois, base) com `mk/tools/buildn.py` / `buildn_bl.py` (o `_bl` usa o painel de baixo para o elmo; usado em f1, f4, f7). Originais em `mk/art/ferro/`.

## Árvore de Yggdrasil (11-12-2026, refeita com portais; pacote de 11-12 publicado com a ficha `NOTES_V="2026-12-11"`)
- Separador «Yggdrasil» nas Masmorras (`DGSUB`, ação `dgsub`, `dgTabs`, `vYgg`), nível 15 (`YG_UNL`). 9 portais/mundos (`YGW`), 111 combates por mundo (`YG_W`), 999 no total (`YG_N`); o 111.º de cada mundo é o Guardião do portal (força ×1,4); só depois de o vencer se abre o mundo seguinte. Página com a lista dos portais e «Atravessar o portal» (`yggin`/`yggout`, `YGIN`, `ygInside`).
- Cada combate tem o seu monstro: `YGD[n]=[pt,en,tipo]` e imagem `img/ygg/m/<n>.webp` (360 px). Feitos a 11-12: 1–111 (Midgard inteiro) e os Guardiões 222, 333, 444, 555, 666, 777. Os que faltam usam `YGM` (`ygMon`; o campeão einherjar de Asgard, parecido com o Odin do clã, nunca é usado). Grelhas 3×3 no ChatGPT (originais `mk/art/tree/m/b*.jpg`, lista de Midgard em `mk/art/tree/midgard.py`, corte `mk/tools/cut9.py <lote> <primeiro n>`). Próximos lotes: Svartalfheim 112–221 e Guardiões 888/999.
- `G.ygg={r:combate seguinte,cd,max}`. Ganhar não tem espera, perder dá 1 h (`YG_CD`); «Tentar já» por 1 Pedra do Sol.
- Dificuldade contada desde o início: nível do monstro `20 + YG_S×n` (`YG_S=1`), força `YG_K=3.77` mais o extra pedido pelo Mestre a 11-12 em `ygMult` (+0,5 do combate 30 ao 49, +0,7 do 50 ao 69, +0,9 do 70 ao Guardião; nos mundos seguintes `YGX`: Svartalfheim +1,2, Alfheim +1,5, Vanaheim +1,8, Jötunheim +2,2, Niflheim +2,6, Muspelheim +3,0, Helheim +3,4, Asgard +4,2). Simulado com os krigers reais (`/tmp/chk70.js`): ODIN nv23 ~25, Calas nv28 ~27, Zack nv35 ~39, Ellonson nv36 ~49, Bejnardo nv41 ~58.
- Prata e XP só se o monstro não tiver mais de 10 níveis a menos (`ygPays`); prémio para todos de 10 em 10 combates, maior de 50 em 50 e no Guardião (3 Pedras do Sol, Selo de Thor, refinados, cinzéis) (`ygPrize`).
- Armadura do Lobo Negro (`UNIQ.lnegro_armadura`, `img/it/u_lnegro_armadura_t.webp`, substituiu a Cota de Ferro Negro; atenção: `lobo_*` é outro conjunto, o do Lobo de Sangue). No retrato usa o código `n` (como o Elmo de Ferro Negro): as camadas `img/av/{id}_An.webp`/`_Hn.webp` e `AVM[id].n` foram refeitas com a armadura nova para os 15 krigers (`mk/tools/buildln.py` / `buildln_bl.py`, originais em `mk/art/lnegro/`). Referências no ramo `arte` do GitHub (`g/ferro_<id>.jpg`, `g/lnegro.jpg`).
- No ChatGPT, anexar imagens com um evento `paste` (ClipboardEvent com DataTransfer) no editor; o `input[type=file]` deixou de funcionar a 11-12-2026.

## Atributos dos monstros (11-12-2026, pedido do Mestre)
- Antes a Destreza e a Inteligência dos monstros quase não subiam com o nível (ex.: nível 69 com Destreza 229 e Inteligência 64) e não tinham crítico: pareciam «sacos de vida». Agora `enemy()` dá-lhes atributos de kriger: Destreza `(6+7×nível)×força^0,25`, Inteligência `(4+7×nível)×força^0,25`, crítico 4% (`EA`).
- Para a dificuldade de cada sítio ficar igual, a vida e o dano levam o fator `enC(nível,força)` = 1,17 − 0,146·ln(nível) − 0,051·ln(força) (entre 0,25 e 1,6), afinado no simulador com o kriger típico (`/tmp/chk75.js`).
- O poder (`powRef`, `enemy(...,2)`) continua com os monstros de referência antigos, para o poder dos jogadores não mudar. `window.__EOLD=true` faz o jogo usar a fórmula antiga (só para testes).
- Reafinado com a fórmula nova: `DGB` (masmorras; chefes M6 ~nv 70, Hel ~88), `CLGK` (deuses do clã, mesmas hipóteses que antes com as equipas de teste), `YMULT` 5–10 (Yule), `YG_K=3.87` (Árvore: ODIN ~25, Calas ~27, Zack ~38, Ellonson ~53, Bejnardo ~58). Missões, saques, grutas e Holmgang continuam a ganhar-se como antes (100% ao nível).

## Contador da guerra no clã (11-12-2026, pedido do Mestre)
- No separador «Início» do clã, logo por baixo dos separadores, há um cartão em destaque (`.clwar`): com guerra marcada mostra o deus, o tempo que falta para a batalha (`.cd` com `data-end=w.end`), quantos aceitaram e o botão «Ir aceitar a guerra» (abre «Drakkar e guerras») ou «Já aceitaste»; sem guerra e com o clã a recuperar, mostra quanto falta para se poder marcar a próxima (`clCd`).

## Jogo mais difícil (11-12-2026, pedido do Mestre: «não faz sentido um nível 30 bater monstros de nível 90»)
- Regra nova: para ganhar metade das vezes a um monstro de nível X, um kriger típico precisa de ~0,9·X.
- Masmorras: `DGB` resolvido com essa regra (`/tmp/chk87.js`, verificado com `/tmp/chk88.js`): chefes M1 nv14, M2 28, M3 41, M4 52, M5 67, M6 80, M7 98. Com os krigers reais: ODIN (23) até ao meio de M2/início de M3, Ellonson (36) até ao início de M4.
- Árvore: os níveis dos monstros passaram a `12 + 0,55·n` (combate 111 = nível 73) e a força `YG_K=8.0` com os extras de Midgard e dos mundos como proporção (`ygMult = YG_K·(1+extra/3,77)`). Onde cada kriger real pára: ODIN ~19 (monstro nv 22), Calas ~26, Zack ~39, Ellonson ~54 (nv 42), Bejnardo ~59 (nv 44).
- Yule: `YMULT` resolvido com a mesma regra e o kriger típico (`/tmp/chk90.js`).
- Missões: a força cresce com o nível, `misK(l)=5,5·(1+(l/45)^2,15)` em vez de `MISK`: D e B ganham-se quase sempre; a S ~60–98% para um kriger bem equipado. **Desfeito a 12-12-2026**: os krigers mais fracos perdiam na Taberna (Toscany nv8 2% nas C, Anjinho nv21 0% nas A/S). O Mestre: na Taberna não é suposto perder. `misFoe` voltou a `MISK=1,35` (todos os graus ~100% com os krigers reais, `/tmp/chk99.js`); `misK` ficou sem uso.
- Deuses do clã, Holmgang, saques do drakkar e grutas antigas não mudaram.

## Materiais da forja +0,2% (11-12-2026, pedido do Mestre)
- Masmorras (`dgExtra`): cinzel 6,2%, pedra 4,2%, selo 2,2%. Missões (`extraDrops`): cinzel 4,2%, pedra 2,7%, selo 0,8%. Publicado com o pacote da dificuldade, sem aviso.

## Volta às masmorras à medida (12-12-2026, publicado às 00h20 com a ficha `NOTES_V="2026-12-12"`)
- `dgFit()` (em `giftTick`, uma vez por jogador, `G.dgfV`): se o kriger ganha menos de 30% no piso onde está, procura (busca binária, 40 lutas por ponto) o último piso de todas as masmorras onde ganha pelo menos 50% e põe-no aí; as masmorras desse ponto para a frente deixam de estar vencidas (`won=0`, `f=0`), por isso voltam a dar prémios. Mensagem «Voltaste a uma masmorra à tua medida».
- Com os krigers reais: ODIN M3 p5→M3 p1, Calas M3 p13→M3 p3, Zack M6 p20→M3 p11, Ellonson M7 p8→M3 p19, Bejnardo M7 p28→M4 p2.
- Árvore (`ygFit`, `G.ygfV`): o mesmo, combate a combate. Ellonson 58→49; Bejnardo, Zack e Calas ficam onde estão.
- Compensação (`balComp`, `G.bcV`, depois de `dgFit`): todos do nível 10 para cima recebem 5 Pedras do Sol, 1 Selo de Thor, 2 Pedras do Ferreiro e 3 Cinzéis, mais 1 Pedra do Sol por masmorra que voltou a ter de vencer (`G.dgLost`). Mensagem «Um pedido de desculpa dos deuses».
- Ficha de novidades `NOTES_V="2026-12-12"`: pedido de desculpa (porque era preciso, o que mudou, a volta às masmorras/Árvore e a compensação) e o contador da guerra no clã.

## Deuses do clã mais fortes (12-12-2026, pedido do Mestre)
- `CLGK` (vida e dano) ×(1+0,02·n): Caranguejo +2%, 2.º deus +4% … Odin +30%.

## Runas: textos e cores (12-12-2026, publicado sem aviso)
- Loja do Eremita: o bónus mostrado usa `runeTxt(k,l)` (antes mostrava sempre o do nível 1: Uruz 2 dizia +4% em vez de +8%).
- «Podes fundir»: a pedra mostra a runa que se ganha (nível l+1) com a cor do nome; a linha «3 × runa» tem a cor do nível que se gasta (`RQ(l)`).
- Bênção dos erros ao Ellonson (o Mestre) pelas runas (`GIFTS`, `erros5`, 12-12-2026).

## Cinzel por nível da runa (12-12-2026, pedido do Mestre)
- `chisCh(l)`: 70% nível 1, 60% 2, 50% 3, 40% 4, 30% 5 (antes 50% sempre). Textos do cinzel, da pergunta e do Guia atualizados.
- Publicado a 12-12 às 11h com a ficha `NOTES_V="2026-12-12b"` (só o cinzel) e 5 Cinzéis para todos (`chis5`, `G.ch5V`; se o armazém estiver cheio tenta outra vez mais tarde). Desde 22-12-2026 só os krigers criados antes de 12-12 às 11h (`CH5_T`) os recebem; antes, todos os krigers novos ganhavam 5 cinzéis.

## Relatórios e confirmação do drakkar (12-12-2026, pedido do Mestre)
- Mensagens com 2 separadores (`MSUB`, ação `msub`, `msgTabs`): «Mensagens» e «Relatórios». Os relatórios juntam `G.bats` (missões, masmorras, Árvore, Yule, Holmgang; agora as últimas 30) e as mensagens de saque e treino (`REPK={saq,train}`), por ordem de hora; tocar abre a luta (`rep` → `showBattle`) ou a mensagem. «Apagar os relatórios» (`delreps`). O número de não lidas do separador Mensagens e da Aldeia já não conta os relatórios.
- Drakkar: carregar numa duração pergunta antes de partir («Partir no drakkar?», com a duração e o aviso de que não se cancela).

## Domínio (12-12-2026)
- O jogo está em https://minkriger.com (Cloudflare, registos A/AAAA do GitHub Pages e `www` CNAME para `ellon-nexus.github.io`, todos «DNS only»). Ficheiro `CNAME` no repositório. O endereço antigo do github.io redireciona.
- Supabase Auth: Site URL `https://minkriger.com/`; redirect URLs `minkriger.com/**`, `www.minkriger.com/**` e o antigo do github.io. `sb.js` usa `location` (`GAME_URL`), não precisa de mudar.

## Missões sem derrotas (12-12-2026, pedido do Mestre)
- Nas missões só se perde contra a Sombra (SS). Como já não se perde vida, também não se perde a missão: em `finishAct`, se o kriger perder uma missão que não é SS, a luta repete-se (até 30 vezes; a partir da 6.ª o inimigo fica 20% mais fraco de cada vez) e o relatório mostra a luta ganha.
- Compensação (`misComp`, `G.mcV`, em `giftTick`): cada missão não-SS perdida desde 11-12 às 22h (`MC_T0`) dá a prata e o XP de uma missão A de 10 min do nível do kriger. Perderam: Toscany 4, Chefe Vinagre 4, PetardoEG 2, Fringer 1, Anjinho 1 (a do Nobreza foi SS).
- Bênção dos erros ao Chefe Vinagre (`erros6`), por ter descoberto o problema.

## Emails (12-12-2026)
- O Supabase envia os emails de login pelo Resend (conta do Mestre, com o email pessoal; plano grátis: 100 emails por dia, 3000 por mês). SMTP: `smtp.resend.com`, porta 465, utilizador `resend`, palavra-passe = chave API «supabase» do Resend (só o Mestre a cola; eu não meto chaves). Remetente `noreply@minkriger.com`, nome «Min Kriger». Domínio verificado na Irlanda; registos na Cloudflare: TXT `resend._domainkey`, CNAME `send` e `rsend` (Resend Forge), TXT `_dmarc` (`p=none`).
- Limite de emails do Supabase: 100 por hora (Authentication → Rate limits).
- Modelos em português em `supabase/emails/` (confirmar, palavra-passe, mudar-email), colados no Supabase (Authentication → Emails → Templates, editor Monaco: `monaco.editor.getModels()[0].setValue(...)`). Logótipo dos emails: `img/ui/logo_mail.png` (PNG, porque o Outlook não mostra webp).
- Teste: pedido de nova palavra-passe para o email pessoal do Mestre com `fetch` a `/auth/v1/recover` (200 = enviado). Se der 500 «535 Authentication credentials invalid», a chave do Resend no Supabase está errada.
- Confirmação de email ligada a 12-12-2026 (Authentication → Sign In / Providers → «Confirm email»). Antes estava desligada e as contas ficavam confirmadas sozinhas. As contas que já existiam continuam confirmadas. Quem tenta entrar sem confirmar vê «Ainda não confirmaste o email» (`sb.js`). O link do email leva a `minkriger.com/` (`emailRedirectTo: GAME_URL`).

## Botas do Regresso e ficha de 12-12-2026 (reabertura em minkriger.com)
- `UNIQ.regresso` (botas lendárias, `ev:1`: qualquer nível as usa e não caem ao acaso; imagem `img/it/u_regresso_botas.webp`, feita no ChatGPT com `u_lobo_botas`, `u_ferro_elmo` e `botas4` como referência; original em `mk/art/regresso/raw.jpg`).
- Oferta (`regGift`, `G.rgV`, em `giftTick`): cada kriger criado antes da reabertura (`G.created < REG_T`, 12-12 às 12h30) recebe umas, feitas ao seu nível (`mkLegend(G.lvl,"regresso")`), com a mensagem «Um presente pela espera». Com o armazém cheio tenta mais tarde.
- Ficha de novidades `NOTES_V="2026-12-12c"`: casa nova, Botas do Regresso, missões sem derrotas, emails, obrigado ao Chefe Vinagre.
- O Mestre (Ellonson) partiu as dele na forja: recebe um par novo já +3 (`GIFTS`, `regresso3`).

## Correções de 12-12-2026 à tarde (publicadas às 14h15 com a ficha `NOTES_V="2026-12-12d"`)
- `misComp` mostrava meio em inglês quando eram 2 ou mais missões (o texto do plural em PT era o inglês); corrigido, e `misMsgFix` (`G.mmfV`) traduz as mensagens já entregues.
- Guia: «Como ganho pontos?» fala das SS (+3 pontos); pergunta nova «As missões SS?»; «E depois da missão?» diz que só a Sombra pode vencer.
- «Chefes derrotados» saiu da ficha do Kriger e do perfil do ranking (é só sorte, pedido do Mestre). O campo `chefes` continua no ranking, sem uso.

## Poções de efeito (12-12-2026, publicado às 14h15 com a ficha `NOTES_V="2026-12-12d"`, pedido do Mestre)
- 3 poções em `POTS` (campo 4 = efeito, 5 = texto): Hidromel de Thor (`thor`, +10% dano, amarela), Elixir de Freyja (`freyja`, +10% vida, vermelha), Unguento de Tyr (`tyr`, +10% defesa, roxa); 12 horas (`BUF_MS`, o Mestre achou 2 h pouco), `BUF_X=.1`. Imagens `img/it/pot_{thor,freyja,tyr}.webp` = o frasco `pot_p2` com o líquido recolorido. O Mestre tirou a Poção de Odin e a Seiva.
- Beber no armazém (`drink`): `G.buf[efeito]` = fim; outra igual soma tempo; as 3 juntam-se. Entram em `heroStats` (dano, vida, defesa). `NOBUF` desliga-as no Holmgang (`doHolm`) e na ficha do ranking (`rankPush`). Bolinhas ao lado do retrato (`bufChips` no `main`.
- Não estão sempre à venda: em cada banca (`shop().pot` prata, preço `potPrice()` = 150 + 15×nível; `shop().spot` Banca do Sol, 3 Pedras, muda com «Outras peças») `potRoll()` dá 0, 1 ou 2 poções (50% de haver; 35% dessas têm uma segunda), iguais ou diferentes, cada uma no seu quadrado e vendida uma vez (o Mestre não quer «Restam 2»). As lojas antigas `{k,n}` passam a lista (`potList`). Ações `buypot`/`solpot`. Guia: pergunta «As poções?» depois de «O Mercador?».
- `potGone` só tira poções a contas criadas antes de 11-12 às 23h (as novas podem ter poções de efeito).
- As lojas do dia que já existiam sorteiam a poção ao abrir o Mercador (`shop().pot`/`spot` ficam `null` até lá), sem mudar as peças à venda.

## Prémios da honra semanal (12-12-2026, publicado sem aviso, pedido do Mestre)
- Servidor (`supabase/semana.sql`, já aplicado): função `public.fechar_semana()` e pg_cron `fechar_semana` aos domingos às 23h59 UTC. Grava `docs` `semana/<wk>` = `{wk,t,top:[{u,nm,hw}]}` com os 3 primeiros da honra da semana (`ranking.data.wk = wk` e `hw > 0`). Política `semana_ler` (todos leem). `wk` igual a `wkId` (semanas desde 5-1-2026, UTC).
- Jogo (`wkTick`, em `giftTick` depois de `refTick`, de 30 em 30 min): lê `semana/<wk-1>`; `WK.champ` = o 1.º (🏆 ao lado do nome no ranking); quem está no top recebe `WK_PR=[5,3,1]` Pedras do Sol com mensagem (`G.wkp[wk]` evita repetir). Separador «Semana» do ranking mostra os prémios e o tempo que falta (`wkEnd`, `.wkbox`). Guia: «Prémios da semana?» depois de «O que é o Holmgang?».
- Mais uma bênção dos erros ao Chefe Vinagre (`erros8`).

## Ficha do ranking (14-12-2026, pedido do Mestre)
- O Mestre viu o Zack com 712 de poder no ranking quando tinha ~5774. Causa: `cloudSave` chamava `rankPush` sempre, mesmo quando `pull()` trazia uma gravação mais recente da nuvem, por isso um telemóvel/separador desatualizado podia pôr no ranking uma ficha `snap` antiga. Agora `rankPush` só corre depois de `pull()` confirmar que a gravação local é a mais recente.
- A ficha `snap` do `rankPush` não guardava o bloqueio do escudo (`blk`), por isso quem tem escudo aparecia com menos poder no ranking do que no próprio perfil. Passou a guardar.
- Bênção dos erros ao Ellonson (o Mestre) por ter reportado o problema (`erros13`).

## Peças que ainda não se podem usar (14-12-2026, pedido do Mestre)
- Pode-se comprar/guardar uma peça acima do nível (ex.: nível 36 com o kriger no 35), mas o jogo tem de mostrar que não se pode usar. Há dois bloqueios: nível da peça (`lvlOk`) e nível da raridade (`tierOk`, `QLV`).
- REGRA ÚNICA (não criar outras verificações): `lockMsgs(it)` dá as razões (nível da peça e/ou da raridade, texto da raridade em `QNP`, no feminino); `canUse(it)` e `lockWarn(it)` vêm dela. Usam-na: o cadeado do armazém (`.lkb` em `tokHtml`), a janela da peça (`openItem`: aviso e botão «🔒 Equipar» desativado), o mercado antes de comprar e o `equip`. O antigo `mkWarn` saiu (era uma cópia). `lvTag` só mostra o nível a vermelho.
- Bênção dos erros ao RDSA (`erros14`), a pedido do Mestre.

## SS perdida sem relatório (19-12-2026, publicado sem aviso)
- Desde 18-12 às 20h45 faltava `SS_CONS` (definido agora junto de `SS_PTS`): perder a SS rebentava `finishAct`, a missão desaparecia e não ficava relatório. Reportado pelo RDSA (Rui Antunes); recebeu bênção dos erros (`erros15`) e o prémio de consolação de uma SS (`ssc1`).
- Teste: carregar as gravações reais (`docs` `data/users/%`) no jogo e correr `finishAct` com uma SS (`mkMission(5)`).

## Arca do Titã logo a seguir à queda (19-12-2026, publicado sem aviso)
- `titaTick` só via o Titã de 30 em 30 min (`TT.chk`); quem atacou o Titã do dia e ainda não tem a arca (`G.tita.n>0` e sem `G.titaC[dk].a`) passa a ver de minuto a minuto.
- O título «Caçador de Bergrisi» para quem faz mais dano no Titã fica (decisão do Mestre, 19-12-2026), ao contrário do herói da guerra do clã.

## Pacote de 20-12-2026 (publicado sem aviso)
- Mercado negro: o +forja aparece separado do nome (`.mkfg`), sempre à vista; tocar no nome (`.mkn`) abre a peça como o ícone (`mkinfo`).
- Vender no mercado negro a partir da janela da peça (`mkQuick` no fim de `openItem`, só peças do armazém com `mkOk`, `unl("negro")` e `mkOn()`): «⚖ Vender no mercado negro» abre (details) prata/Pedras do Sol/quantidade com ids `mkp_w`/`mks_w`/`mkn_w`; ação `mksellw` usa o mesmo `mkSell(sf)` (sufixo dos campos), com a mesma confirmação.
- Aviso «Armazém cheio: perdeste …» (`lostTxt`, classe `.lost`) quando um Selo, Pedra do Ferreiro, Cinzel, runa (`rune()`) ou parte dos recursos (`dropMats`) não cabe.
- Cabeçalho em duas linhas entre 761 e 1365 px (iPad na vertical e na horizontal): kriger, prata/Pedras/energia e botões em cima; «Na aldeia» e o botão do evento em baixo.
- Herói da guerra do clã sem prémio (ver Página do clã).

## Nível das peças que caem (20-12-2026, pedido do Mestre, publicado sem aviso)
- O Mestre (nível 47) recebeu um Mítico de nível 71: o `tierCap` dava 5% (`TIER_NEXT`) de a peça ficar uma raridade acima e subia o nível para `QLV`. Saiu.
- `dropL(l)`: a peça cai entre 10 níveis abaixo (`DROP_DN`) e 5 acima (`DROP_UP`) do kriger, sem passar o nível do sítio (monstros/missões mais baixos dão peças do nível deles). Ex.: nível 47 → 37 a 52.
- `tierCap` (único sítio desta regra): se a raridade não cabe no nível da peça, a peça sobe até ao kriger + `DROP_UP` e só depois baixa de raridade, o mínimo possível (pedido do Mestre). Ex.: mítico de um chefe a um nível 47 → lendário de nível 52; lendário a um nível 32 → lendário de nível 37; a um nível 28 → épico de nível 33. As peças que já existem não mudam. `TIER_NEXT` sem uso.
- Bênção dos erros ×3 ao Ellonson (o Mestre), `erros16`: cabeçalho do iPad, arca do Titã atrasada, mítico de nível 71 (publicado a 20-12-2026).

## Animações das lutas (20-12-2026, pedido do Mestre, publicado a 20-12-2026 com a ficha `NOTES_V="2026-12-20"`)
- `btAnim(att,e,b)` em `btStep`: a arma equipada (`bt.wi`, recortada em `img/fx/cut/`, `fxCut`) faz o arco e bate no adversário; corte (`.bslash`), clarão (`.bflash`); crítico com corte duplo dourado, faíscas (`btSpark`) e o ecrã a tremer; falha = o adversário desvia-se; bloqueio = escudo (`bt.si` ou `escudo1`) com faíscas; monstros = três garras vermelhas; Holmgang = espada genérica. Relatórios antigos sem `wi` usam a arma pelo som (`WS_IMG`). Respeita `prefers-reduced-motion`.
- Recortes feitos com `/home/claude/mk/tools/cutout.py` (GrabCut; `FLOOD=1` para fundos escuros que ficam com restos). Ao criar armas ou escudos novos, recortá-los e acrescentar o nome a `FXCUT`.

## Ícones pintados (20-12-2026, pedido do Mestre, publicado a 20-12-2026 com a ficha `NOTES_V="2026-12-20"`)
- 27 ícones em `img/ic/*.webp` (128 px, transparência) feitos no ChatGPT em 3 grelhas 3×3 com os ícones `img/ui/nav_ranking`, `prata`, `energia`, `corvo_msg` como referência de estilo (originais `mk/art/icons/g1-3.jpg`, corte `mk/tools/cut9i.py grelha.jpg nome1..nome9`): trofeu, coroa, estrela, hersir, tita, astro, cadeado, balanca, campeao · luta, caveira, drakkar, cla, pocao, pergaminho, fogo, arvore, critico · carta, aviso, pena, tintas, som, visto, cruz, arca, natal.
- `ICO(nome,classe)` dá o `<img class="ici">`; `icoH(emoji)` troca o emoji pelo ícone segundo `ICM` (usado no `m.ic` das mensagens, relatórios, cabeçalho da luta e ficha de novidades, por isso as mensagens antigas também ficam com ícone). Trocados à mão: 🏆 campeão da semana, 👑 campeão da temporada/Jarl/títulos, ★ ligas (classe `lg1`–`lg4` muda a cor por filtro), 🛡 Hersir, ⛰ clã do Titã, 🔒 bloqueios, ✓/⚔/🔒 tabela dos deuses, ⭐ prémio da Árvore, som e suporte no topo.
- Ficaram em texto (de propósito): nomes e legendas de `card()` (são escapados), `toast`, `title=`, emojis dos monstros das missões, runas.

## Sons gravados (20-12-2026, pedido do Mestre, publicado a 20-12-2026 com a ficha `NOTES_V="2026-12-20"`)
- O Mestre não gostou dos sons sintetizados (vitória com «multidão»). Agora `sfx(k)` toca ficheiros de `snd/` quando `SNDF[k]` existe (`sndLoad`/`sndPlay`, WebAudio `decodeAudioData`, cache `SNDB`).
- «War Horn and Drums» (Pixabay, soundmarker33, licença do Pixabay: uso livre sem créditos), original em `mk/art/snd/warhorn_drums.mp3`: `snd/vitoria.mp3` (0–5,9 s, fim de qualquer luta ganha) e `snd/batalha.mp3` (5,95–10,5 s, ao abrir a luta da guerra do clã e do Titã). Escolhidos pelo Mestre.
- Também: `snd/partida.mp3` («Low Horn», Trading_Nation, 0,5–4,9 s) na partida do drakkar; `snd/critico.mp3` («Men Shouting Hey») nos críticos do kriger (os do inimigo ficam com o som antigo); `snd/derrota.mp3` («Dramatic Death Collapse», Universfield, seguido 0,55 s depois de «Sword Clattering to the Ground», DRAGON-STUDIO) no fim de qualquer luta perdida. Escolhas do Mestre.
- Sons sintetizados rejeitados (não voltar a propor): vitória com tambores/escudos/cornos feitos em WebAudio. «Fiasco» do Pixabay rejeitado para a derrota.

## Ataques dos inimigos e sons dos golpes (20-12-2026, pedido do Mestre, publicado sem aviso; os sons ficaram aprovados)
- Cada inimigo ataca à sua maneira: `atkOf(nome,et)` com as regras `ATK` (palavras do nome; as regras com 3.º campo não se aplicam a animais). Estilos: `sw` espada, `ax` machado, `sp` lança (estocada), `cl` moca (trolls, gigantes, golems, Thor, Bergrisi), `ar` flecha, `bi` mordida (mandíbulas que fecham), `cw` garras, `mg` magia (bola verde), `ch` investida (o cartão carrega), `fi` punho. Sem regra: humanos espada, o resto garras. O kriger sem arma usa o punho.
- A Sombra (SS, `b.sh`) ataca com a arma do kriger e o mesmo som (`mw` em `btAnim`, `ak` em `btStep`), por ser o espelho dele (22-12-2026, reportado pelo Mestre: aparecia com espada).
- Imagens novas em `img/fx/cut/`: `moca_t`, `flecha_t`, `mordida_c`/`mordida_b` (de cima/de baixo), `magia_t` (feitas no ChatGPT, originais `mk/art/fx2/raw.jpg`). `ATK_W` diz a imagem de cada estilo; `ATK_S` o som.
- `btAnim` devolve quando o golpe acerta e `btStep` toca o som nessa hora. Sons gravados (Pixabay) em `snd/g_*.mp3`: espada, machado, lança, faca, moca, punho, mordida, garras, magia, investida, flecha, bloqueio, esquiva (`SNDF`; originais em `mk/art/snd/hits/`). Os sons da luta carregam ao abrir a luta.

## Peças dos outros e cruz nas janelas (21-12-2026, pedido do Mestre, publicado sem aviso)
- Ranking: no perfil (`openProf`) as peças são botões (`data-a="pit"`) que abrem a peça (`openPItem`): ícone, nome, peça · raridade · nível, `idesc`, encaixes de runa, «← Voltar ao perfil». O `rankPush` (e os bots) mandam `eqf` = cópia pública de cada peça equipada (`eqPub`, ~1,3 KB); ao ler, `eqSan` valida tudo (só chaves conhecidas, `hOwn`). Quem ainda não voltou a jogar só tem o `eq` antigo: as peças aparecem sem se poder abrir e uma nota diz que os detalhes chegam quando o kriger voltar.
- Todas as janelas (`modal(html,xa)`) têm a cruz ✕ (`mxBtn`, classe `evx mx`, fica presa no topo ao rolar). A da ficha de novidades conta como «Li tudo» (`notesok`); as que já tinham `.evx` (Natal, evento) não ficam com duas; o `shipLookBox` repõe a cruz ao redesenhar. As lutas (`#battle`) não têm cruz (o Mestre achou que não fazia sentido): fecham com «Saltar»/«OK».

## Pendentes e notas (revisão da conversa de 19–20-12-2026)
- Ramo `loja` (pagamentos Paddle): perdeu-se quando o contentor foi reiniciado (só existia cá). Refazer só se o Mestre pedir.
- Atividade nas Finanças (20-12-2026): o Mestre abriu atividade como empresário em nome individual, início a 1-1-2027, CAE 58210, regime simplificado, IVA isento art. 53.º. A acumulação de funções já foi autorizada (dito pelo Mestre a 23-12-2026). `registo.html` já tem o nome dele como responsável (publicado a 20-12, com o `.nojekyll`).
- Play Store (20-12-2026): conta de programador pessoal «Min Kriger» criada (dona: a conta Google pessoal do Mestre). Identidade validada e estatuto de comerciante tratado (21-12). Pendentes: login uma vez na app Play Console num Android verdadeiro (emuladores não servem) e, só depois disso, validar os 2 telefones (contacto e público) em Detalhes da conta. Depois: criar a app, gerar o pacote TWA no PWABuilder (o PWA já existe: `manifest.webmanifest`, `sw.js`, `img/app/`), pôr `.well-known/assetlinks.json` com a impressão digital SHA-256 da chave (o `.nojekyll` já está publicado), teste fechado com ≥12 testadores Android durante 14 dias. Email público da Play: por agora o pessoal; depois mudar para suporte@minkriger.com, que já reencaminha para o email pessoal do Mestre (Cloudflare Email Routing, regra ativa). Na app, as Pedras do Sol terão de ir pelo Google Play Billing (não o Paddle).
- Drakkar de 8 h do Ricardo sem relatório: falta o nome dele no jogo para investigar.
- Ideias oferecidas e ainda não feitas: molduras de raridade no armazém, ecrã do fim da luta, barra do Titã, botões dos separadores.
- Guerras do clã: todos os membros que aceitaram recebem o mesmo prémio, ataquem ou não (o combate é automático, do mais fraco para o mais forte); o primeiro triunfo contra um deus (`fw`) dá o dobro.
- `simulador/verificar.js`: verifica constantes por definir; o fim de missões 0–5 (SS com `m.sh`), masmorra, chefe, Árvore, Yule, saque de 8 h, treino e gruta, a ganhar e a perder (tem de ficar relatório ou mensagem e nenhuma atividade presa); e todos os separadores no PC e no telemóvel. `HTML=` escolhe outro ficheiro.
- Ferramentas que sobreviveram ao reinício: `mk/tools/cutout.py`, `cut9i.py`, `grab.py`. As outras referidas acima (`buildyule.py`, `buildnew.py`, `shipmask.py`, `cut9.py`, `buildn*.py`, `buildln*.py`) já não existem e têm de ser refeitas se forem precisas.
- Som do Pixabay a partir do browser integrado: ler o HTML da página, apanhar o endereço `cdn.pixabay.com/download/audio/...mp3`, buscar os bytes, devolver em base64 (por blocos de ~250 mil letras, senão o resultado corta).
- Guia, separador «Atualizações» (20-12-2026, pedido do Mestre): último botão da fila das secções do Guia (`FAQOPEN=-1`, `updHist`). Mostra todas as fichas de novidades, da mais recente para a mais antiga, numeradas (n.º 1 = 4-12-2026); a mais recente aberta. As antigas estão em `NOTES_H` (tiradas do histórico do git; a 10-12 «b» ficou de fora porque a de 11-12 a repete). A data da ficha atual está em `NOTES_D`. **Na próxima atualização:** passar `[NOTES_D[0],NOTES_D[1],NOTES]` para o fim de `NOTES_H` e só depois mudar `NOTES`, `NOTES_D` e `NOTES_V`.
- Bloquear e esquivar (20-12-2026, pedido do Mestre): só bloqueia quem tem escudo. Os monstros e os deuses nunca tiveram `blk`, por isso só os krigers (o jogador, os adversários do Holmgang e a Sombra) bloqueiam. Todos se podem esquivar, menos o Titã (`nodg:1` em `titaFoe`; `fight` dá esquiva 0 a quem tem `nodg`). Para o dano por ataque ao Titã ficar igual, a armadura dele subiu ×1,12 (simulado com as gravações reais: sem esquiva dava +3,4% de dano).
- Míticos antes do nível 71 (20-12-2026, pedido do Mestre): abaixo do 71, cada chefe de masmorra (qualquer masmorra) tem `MYTH_LO`=2% de dar um mítico de nível 71 (`rndMythic(QLV[5])`; como o nível da peça já é 71, o `tierCap` deixa-o mítico). Fica no armazém com o cadeado e pode ir ao mercado negro. Os míticos dos eventos (Yule, `ev:1`) já se usavam a qualquer nível. Guia «Onde saem os míticos?» atualizado.
- Deuses do clã mais duros (20-12-2026, pedido do Mestre): simulação com os 16 do Ragnarök (`simulador/kraken.js`, `GOD=<n>`, gravações em `/tmp/rgnk.json`): Kraken 80%, Valquírias 87% (eram mais fracas que o Kraken), Sif 0%. `CLGK` das Valquírias em diante ×1,14: Valquírias ~21%, Sif 0% (o clã tira ~24% da vida dela), Kraken igual.
- Titã com vida ao acaso (20-12-2026, pedido do Mestre: «nunca se sabe se ganhamos»): em `tita_atacar` (`supabase/tita.sql`, aplicado no Supabase) a vida máxima, ao primeiro ataque do dia, é `cap × 2,8 × (0,7 a 1,3 ao acaso)`, com `cap` = Σ 0,64·nível^2,9 dos jogadores do ranking ativos nos últimos 7 dias (≈ dano de um ataque de cada; afinado com o Titã de 19-12, que levou 1 020 000 em 45 ataques). Hoje dá ~0,7 M a 1,33 M. Guia «O Titã?» diz que a força muda de cada vez.
- Escada dos deuses (20-12-2026, pedido do Mestre): depois do ×1,14, cada deus a seguir às Valquírias leva mais 5% do que o anterior em `CLGK` (vida e dano): Sif +5%, Ullr +10%, Vidar +15% … Odin +60%.
- Correção (20-12-2026): afinal os inimigos humanos tinham bloqueio de 6% (`E.blk=.06` em `misFoe`, `dgFoe` e `ygFoe`), e eu tinha dito ao Mestre que não. Agora só bloqueia quem tem escudo na imagem (`SHN`, `hasShield`): Pirata do Fiorde, Guerreiro Jomsviking, Cavaleiro Saxão, Fantasma do Escudo, Draugr Capitão, Draugr, Ulfrik Mão-Fria (chefe da 1.ª masmorra, que passa a bloquear com −6% de vida). Os humanos que perderam o bloqueio ganham a mesma proporção em vida (`noShieldHp`), para a dificuldade não mudar.
- Elmo do Berserker (20-12-2026, pedido do Mestre, primeiro trabalho feito a partir do MacBook Air): `UNIQ.bers_elmo`, lendário como o Elmo de Ferro Negro (entra sozinho no sorteio dos lendários e na Banca do Sol). Ícone `img/it/u_bers_elmo.webp` (ChatGPT, original `mk/art/berserk/v2.jpg`). Retrato: código `b` em `gcode` (`/^bers_/`) e em `avSrc`; camadas `img/av/{id}_Hb.webp` para os 15 krigers, feitas com `mk/tools/buildh.py <id> <imagem> b` (alinha ao `{id}_00` com ECC e usa a máscara do `{id}_Hn` mais as zonas que mudaram). Como as camadas H estão no referencial do `{id}_00`, servem para todas as armaduras com as matrizes `AVM` que já existem.
- ChatGPT a partir do Mac: as mensagens antigas saem da página (só ficam ~3 imagens no DOM), por isso esperar pela imagem nova comparando o `src` da última; enviar com Enter no editor (o botão de enviar mudou). Imagens grandes trazem-se em blocos de 200 mil letras (`mk/tools/grab2.py saida.jpg ficheiros…`).
- Fichas de novidades antigas a voltar no telemóvel (20-12-2026, reportado pelo Mestre): o telemóvel abria cópias velhas do `index.html`; cada uma mostrava a sua ficha e o «Li tudo» gravava uma `notesV` mais antiga. Agora `notesTick` só mostra a ficha se `NOTES_V` for mais nova do que `G.notesV`, o «Li tudo» nunca baixa a `notesV`, e o `buildChk`/`BUILD`/`version.txt` tira o jogador de páginas velhas.

## Play Store: app enviada para revisão (22-12-2026)
- App «Min Kriger» (`com.minkriger.app`, app id 4975555844641212651), teste fechado «Testes fechados - Alpha» (faixa 4698984473833961434) com a versão 1 (1.0.0.0, AAB do PWABuilder; a chave de assinatura está no zip do PWABuilder nas Transferências do Mac do Mestre, guardá-la bem). Enviada para revisão da Google a 22-12-2026 às ~15h45 (até 7 dias).
- Feito: classificação IARC (PEGI 12, ESRB Adolescentes, USK 16), público-alvo 13+, segurança dos dados, detalhes de início de sessão (conta `suporte@minkriger.com`, kriger «Revisor» — não apagar nem mudar a palavra-passe), categoria RPG, contacto `suporte@minkriger.com` + `https://minkriger.com`, ficha da loja pt-PT (textos e imagens no ramo `arte`, pasta `play/`; assets etiquetados como feitos com IA), 178 países, lista de correio «Testadores Min Kriger» (os emails só estão na Play Console, nunca aqui: este ficheiro é público; feedback para suporte@minkriger.com).
- Falta: juntar ≥12 testadores Android (emails das contas Google) à lista e mantê-los 14 dias; candidatar à produção.
- Aprovada a 22-12-2026 (no próprio dia). Links para os testadores: Android `https://play.google.com/store/apps/details?id=com.minkriger.app`, web (aderir) `https://play.google.com/apps/testing/com.minkriger.app`. `assetlinks.json` tem as duas impressões digitais: a chave de envio (38:81…) e a de assinatura da Google (B1:CB…, Play Console → Assinatura de apps).

## Avisos / notificações (22-12-2026, pedido do Mestre, publicado sem aviso)
- Web Push. Supabase (`supabase/push.sql`, aplicado; a chave privada VAPID está só em `push_cfg`, nunca no git): tabelas `push_subs` (subscrições por aparelho, RLS do dono), `push_fila` (avisos marcados), `push_cfg` (chaves). Atenção: neste projeto as tabelas novas não recebem permissões sozinhas — dar `grant` explícito (migração `push_permissoes`).
- `push_marcar(itens)`: o jogo, depois de cada gravação na nuvem (`pushSync` em `cloudSave`), manda a hora do fim da atividade (`G.act`: mis, saq, train, raid, tomb; textos em `PUSHTX`); substitui os avisos pessoais anteriores. Só se `G.pushOn`.
- `push_cla` (gatilho em `docs` dos clãs): guerra nova (`x.war.id`, com `gn`=[pt,en] do deus) avisa os membros que ainda não aceitaram; fim (`x.last`) avisa quem participou. Guerras de teste e bots ignorados.
- `push_tick` (pg_cron, cada minuto) chama a função `push` (Edge Function, `supabase/functions/push/index.ts`, web-push, sem JWT), que envia e apaga subscrições mortas (404/410).
- Jogo: caixa no topo das Mensagens (`pushBox`, ações `pushon`/`pushoff`, `localStorage mk_push`); no iPhone sem ecrã principal explica como adicionar; `sw.js` mostra o aviso e abre o jogo ao tocar.

## Holmgang a sério (22-12-2026, pedido do Mestre: «quem perde tem de perder coisas»)
- A honra passa de um para o outro nos desafios a jogadores reais (uid): ganhar tira `pt.w` de honra ao adversário; perder dá-lhe `pt.l` (`hgPts`). Os bots («Sombra da aldeia») continuam como antes.
- Servidor (`supabase/holmgang.sql`, aplicado): `hg_golpes` (cada desafio, com o relatório em `rel`: log, bt, vs, temporada `hs`), `hg_prot` (proteção), `hg_atacar(alvo,ganhou,pts,nm,rel)` (recusa se o alvo estiver protegido; tira a proteção a quem ataca; dá 1 hora de proteção ao alvo só se ele perder (22-12-2026, Mestre: quem se defende bem continua desafiável; migração `holmgang_protecao_so_derrota`); aviso no telemóvel), `hg_aplicar(ids)`, pg_cron `hg_limpar` às 4h47 (golpes com mais de 30 dias).
- Jogo: `doHolm` (embrulha o antigo `doHolm0`) regista o golpe depois da luta; `hgSettle` (em `giftTick`, de 2 em 2 min) acerta a honra e a honra da semana do atacado (nunca abaixo de 0; golpes de outra temporada não mexem na honra), põe o relatório em `G.bats` por ler (`def:1`) e marca como aplicado (`G.hgAp` evita duas vezes). `hgProtLoad` (de minuto a minuto no Holmgang): os protegidos não entram na lista (decisão de 22-12: assim os 3 cartões são sempre desafiáveis); se um adversário já mostrado ficar protegido entretanto, o cartão fica a cinzento com a placa «Protegido · até HH:MM» (`.hgpc`, `.hgbadge`, direita, pedido do Mestre) e o botão desligado; o próprio vê «Estás protegido até HH:MM». O Mestre não quis roubo de prata (por agora).
- Publicado a 22-12-2026 à noite com a ficha `NOTES_V="2026-12-22"` (só Holmgang e proteção; o Mestre não quis anunciar os avisos nem a arma da Sombra). A ficha de 20-12 está em `NOTES_20`, empurrada para `NOTES_H`.
- Fichas antigas ao entrar (22-12-2026): `notesTick` só mostra a ficha depois de `VEROK` (o `buildChk` confirmou que a página é a versão atual) e, com nuvem, depois de `SYNCED`.
- Contra a batota (22-12-2026, Mestre): quem se defende ganha metade do que o atacante perde (`hg_atacar` guarda `ceil(pts/2)` quando o atacante perde); 3 derrotas do mesmo atacante contra o mesmo alvo no mesmo dia (Lisboa) e o servidor recusa (`err:"limite"`). No jogo, `G.hgDay={d,m:{uid:n}}`, `hgLossN`, `HG_LOSS_MAX=3`: esse adversário deixa de aparecer na lista até ao dia seguinte. Migração `holmgang_anti_batota`.

## Peças nos combates ⭐ da Árvore (22-12-2026, pedido do Mestre, publicado às ~23h com a ficha `NOTES_V="2026-12-22b"`)
- `ygGear(n)`: os combates com prémio (`ygK(n)%10===0`, 15% mais fortes) dão sempre uma peça ao nível atual do kriger, na melhor raridade que ele pode usar (no máximo lendária); 50 e 100 lendária ou mítica com 10% (abaixo do 36/71 fica com cadeado); Guardião lendária ou mítica com 5% + 5% por mundo (abaixo do 71 fica com cadeado). Entra no início de `ygPrize` (`giveItem(gi,1)`). Guia «A Árvore de Yggdrasil?» atualizado.
- Compensação `ygComp` (em `giftTick` depois de `regGift`; `G.ygcM` = último combate a compensar, fixado na 1.ª vez; `G.ygcN` = último entregue; `G.ygcV` = feito): uma peça por cada combate ⭐ já vencido, ao nível de agora, mensagem «Os prémios da Árvore»; mais 1 Selo de Thor e 2 refinados ao acaso para todos do nível 15 para cima (`G.yc2V`); com o armazém cheio continua mais tarde. A 22-12: 56 peças (Bejnardo 9, Ellonson 10, RDSA 8, Calas 5, Fringer 5, Zack 4, PetardoEG/HURGAN/Nobreza/Chefe Vinagre 3, vou-te montar 2, Anjinho 1).
- Ficha `NOTES_V="2026-12-22b"` («Os tesouros de Yggdrasil», «O que a Árvore te devia»); a ficha anterior de 22-12 está em `NOTES_22`, empurrada para `NOTES_H`.
- Guia revisto a 22-12-2026 (publicado a 23-12-2026 às 00h10, sem aviso): Vigor sem «recuperas mais depressa»; «Os monstros ficam mais fortes?» (missões acompanham o nível, masmorras/Árvore/eventos têm nível fixo); conjuntos (Lobo Negro, Ferro Negro, Racha-Crânios, Berserker; míticos Valquíria e Fende-Montanhas; peças de evento); míticos também nas SS e na Árvore; onde se ganham e para que servem as Pedras do Sol.
- Sem repetidos (22-12-2026, pedido do Mestre; publicado a 23-12-2026 às 00h10, sem aviso): `ownN(u)` conta as cópias no armazém e no corpo; `fewOwned(ks)` escolhe entre as que o kriger tem menos. `nextLegend`, quando o kriger já teve todos os lendários, e `rndMythic` usam-no; nas peças raras/épicas da Árvore (`ygGear`) a peça sai no espaço onde o kriger tem menos peças dessa raridade. A compensação já tinha sido dada a Ellonson, Chefe Vinagre, PetardoEG, Anjinho e Toscany; só o Ellonson (todos os lendários já tidos) ficou com repetidos (3 Elmos do Berserker, 2 Elmos do Lobo de Sangue, Escudo de Ferro Negro igual ao vestido): `ygDupFix` (GIFTS `ygdup1`) troca as cópias novas (nível atual, +0) por outras.
- Nada se perde na Árvore (22-12-2026, pedido do Mestre; publicado a 23-12-2026 às 00h10, sem aviso): o que não cabe no armazém (peça de `ygPrize`, refinados/cinzéis/runas/selo em `ygStack`, extra da compensação) vai para `G.ygq` (`ygHold`) e `ygqTick` (em `giftTick`, antes de `ygComp`) entrega quando houver espaço, com a mensagem «A Árvore entregou o que guardava». A `ygComp` já parava e continuava mais tarde. Nas missões e masmorras, com o armazém cheio, as peças continuam a ser vendidas ao Mercador (`giveItem`) e o resto perde-se (`lostTxt`).
- Proteção e bots (23-12-2026, reportado pelo Mestre): o RDSA, protegido, desafiou duas Sombras da aldeia (Thordis, Sigmund Corvo) e ficou protegido, porque só os desafios a jogadores reais iam ao servidor. Agora qualquer desafio a um bot chama `hg_largar()` (migração `holmgang_largar_protecao`, em `supabase/holmgang.sql`), que apaga a proteção de quem desafia. Publicado a 23-12-2026 às 00h10, sem aviso.
- Bênção dos erros ao RDSA (`erros17`, 23-12-2026): foi ele que reportou o erro da proteção com as Sombras da aldeia.

## Holmgang equilibrado (23-12-2026, pedido do Mestre, ideia do RDSA; publicado sem aviso)
- Problema: as Sombras da aldeia eram `enemy()` do nível do kriger (×0,85/0,95/1,05), 5 a 15 vezes mais fracas do que um kriger equipado; quem estava no topo (poucos jogadores a ±5 níveis) só via Sombras de +2 a +4 de honra, e os do meio ganhavam 9–15 contra jogadores reais.
- Agora `hgList` dá sempre 3 lugares pelo poder (`power`): mais fraco (<0,92×), equilibrado (0,92–1,08×) e mais forte (>1,08×). Cada lugar leva um jogador real ao acaso dessa faixa; sem jogador, `hgGhost(k,i)` faz uma Sombra a partir dos números do próprio kriger (`hgMe`, sem poções), com vida, dano e armadura escalados (busca binária) até o poder ser `HG_K=[.8,1,1.2]` × o dele. Pontos: ~+7/+10/+13 (perder −14/−10/−7, como já era). Vitória simulada: ~86%, ~63%, ~19–37% (quem desafia tem alguma vantagem).
- Perder contra Sombras já tirava honra (`doHolm0` usa `pt.l` para todos). Guia «O que é o Holmgang?» atualizado.

## Cabelo de fora dos elmos (23-12-2026, reportado pelo Mestre no retrato do Zack; publicado sem aviso)
- Revi as 15 caras com os 10 elmos. O ChatGPT tinha deixado cabelo por cima/fora do elmo em 4 camadas: `m4_Hb` (carrapito do m4 com o Elmo do Berserker, o caso do Zack), `f4_Hb` e `f4_Hn` (carrapito da f4) e `f6_Hb` (trança branca por cima do corno direito). Tapado com o fundo por `mk/tools/hairfix.py <id> <código> <coluna do fundo> <polígono>` (originais em `mk/art/fixhair/*.orig.webp`). Verificado sobre o retrato base e sobre armaduras (`As`, `Au`, `Av`, `Ac`, `Ay`, `An`).

## Ataques do Titã (23-12-2026, pedido do Mestre: «um machado não faz sentido nele»; publicado sem aviso)
- O Bergrisi (Titã) já usava a moca; agora alterna ao acaso três ataques (estilo `ti`, regra `ATK` própria e `ATKI["npc/tita_b"]`; a moca ficou para os outros gigantes): punho de pedra (`tp`, som `w_fist`), pedregulho atirado em arco (`tr`, `w_heavy`) e pisadela (`ts`, o Titã salta, o cartão do kriger racha e treme, `charge`); os três levantam pó. O sorteio fica em `b._ts` para o som bater certo (`btStep`).
- Imagens `img/fx/cut/tita_{punho,pedra,rachas,po}.webp`, geradas no ChatGPT numa grelha 2×2 com fundo branco (referências `tita_b` e `moca_t`; original `mk/art/tita/raw.jpg`, recorte por fundo branco ligado às bordas).
- `verificar.js` (23-12-2026): «sem relatório nem mensagem» comparava só os primeiros 200 caracteres do relatório; dois relatórios da Árvore com o mesmo início davam falso alarme. Agora compara o relatório inteiro.

## Escolher os avisos (23-12-2026, pedido do Mestre: muitos avisos dos duelos)
- Na caixa dos avisos (Mensagens, `pushBox`), com os avisos ligados, há botões para escolher o que se quer receber (`PUSHK`, `pushKinds`, ação `pushk`, `pushKind`): Missões (`mis`), Drakkar (`saq`), Guerra marcada no clã (`w`), Fim da guerra (`r`), Desafios no Holmgang (`h`). Por defeito tudo ligado. Sem Treino nem Caçadas/grutas: já não se podem começar no jogo (só ficou o código antigo de `train`, `raid` e `tomb`; o Mestre lembrou-me a 23-12-2026).
- `G.pushOff` (na gravação, segue o kriger para todos os aparelhos) → `push_subs.off` (coluna nova, migração `push_escolher_avisos`) de todos os aparelhos do jogador (`MKSB.mk.poff`; o `psub` também o envia). A função `push` (versão 2, já no Supabase) salta os avisos cujo tipo está em `off`.

## Arrumação (23-12-2026, pedido do Mestre: gastar menos)
- O `CLAUDE.md` antigo (75 mil caracteres) passou a `HISTORICO.md`; o `CLAUDE.md` novo tem só regras e onde está cada coisa. Ferramentas de imagem copiadas para `ferramentas/`.

## Yule com o armazém cheio (23-12-2026, pedido do Mestre, publicado sem aviso)
- Na Masmorra de Yule, a peça e os materiais que não cabem no armazém já não se vendem nem se perdem: `yuleHold` põe-nos na fila `G.ygq` com `y:1` (`dropMats` tem um 5.º argumento `yu`) e o `ygqTick` entrega-os quando houver espaço, com a mensagem «Chegou o que estava guardado».
- As peças de Yule podem sair repetidas (decisão do Mestre, 23-12-2026): `yuleItem` fica ao acaso.

## Dados pessoais fora do histórico (23-12-2026, pedido do Mestre)
- Este ficheiro abre em minkriger.com/HISTORICO.md. Saíram os emails dos testadores e do Mestre, o nome completo e o número da declaração das Finanças. Nunca escrever aqui emails, nomes completos nem números de documentos. As versões antigas do git ainda os têm.

## Evento «O Jarl chama guerreiros» (23-12-2026, pedido do Mestre, publicado a 23-12-2026 sem aviso; botão à vista desde 23-12, com «Começa a 26 de dezembro»; os prémios só contam a partir de 26-12)
- De 26-12-2026 a 31-1-2027 (prolongado a 23-12, pedido do Mestre: juntar 12 testadores vai demorar; era até 9-1) (`REC_START`, `REC_END`): recruta e quem o trouxe ganham `REC_SOL`=10 Pedras do Sol (em vez de 5) quando o recruta chega ao nível 10 durante o evento; até `REC_MAX`=6 amigos no total (`refTick`, `refSol`, `recIn`). Com `REC_META`=10 recrutas de todos, 1 Selo de Thor para cada kriger criado até ao fim do evento (`recPrize`, `G.recSeal`; armazém cheio: espera), até 7 dias depois do fim.
- Botão «Recrutas» no topo (`evBan`, `openRec`), convite pronto com `minkriger.com/?de=Nome` (`recText`, `recShare`), que preenche «Quem te recomendou?» (`localStorage mk_de`).
- Testadores Android (pedido do Mestre): 10 Pedras do Sol ao testador e 10 a quem o trouxe, quando o teste acabar, se ficar até ao fim (o Mestre não quer falar em 14 dias aos jogadores: pode ter de ser mais); os que já lá estavam também contam. **Dar à mão por `GIFTS`**, depois de o Mestre confirmar; os nomes dos krigers vêm nos emails para suporte@. Nunca premiar avaliações (regra da Google).
- Servidor: `supabase/recrutas.sql`, aplicado (função `recrutas_evento`, só devolve o número). Testes: `simulador/recrutas.js`; `verificar.js` abre a janela.
- Aviso a pedir testadores Android posto em `avisos/geral` a 23-12-2026 (id `a-testers1`, até 31-1-2027). As respostas vão para suporte@minkriger.com.
- Testadores da app, todos os dias (pedido do Mestre, 23-12-2026): +1 Pedra do Sol ao acabarem as 3 missões do dia (`tstTick`, `G.appD` = último dia em que o kriger abriu a app, `G.appN` = quantos dias, `G.dq.tst`), de 26-12 até `TST_END` (1-3-2027). A app reconhece-se por `document.referrer` = `android-app://com.minkriger.app` (`APPIN`, guardado em `sessionStorage mk_app`). **Antes de a app passar à produção, baixar `TST_END`**, senão todos os que a instalarem recebem. `G.appN` ajuda a confirmar quem testou mesmo, para o prémio final.

## Partida do drakkar gravada logo (23-12-2026, publicado sem aviso)
- Saque de 8 h do Ricardo (Chefe Vinagre) sem relatório: há relatório em todas as manhãs de 15 a 23-12 menos a de 17-12; não se provou que se tenha perdido um saque (falta ele dizer o dia e se joga em dois aparelhos). `finishSaq` dá os prémios e o relatório no mesmo passo.
- Hipótese corrigida: `startSaq` chama `cloudSave()` logo a seguir ao `save()` (antes esperava 2,5 s; ao fechar o jogo e jogar noutro aparelho, a partida podia perder-se).
- Compensação ao Chefe Vinagre, a pedido do Mestre (sem provas de perda; assunto fechado): `saqComp` (`GIFTS`, `saq8r`) dá o valor de um saque de 8 h (prata, XP, recursos, 1 runa comum, 1 Pedra do Sol, sem peça), com mensagem. Com o armazém cheio não se perde nada: tenta outra vez.

## Botões do clã fora da moldura (23-12-2026, reportado pelo Mestre na app, kriger Jonvald; publicado sem aviso)
- No telemóvel, o «Candidatar-me» da lista de clãs saía da moldura e alargava a página (430 px num ecrã de 390). As tabelas `table.rk.clls` (lista de clãs e, com `.ap`, as candidaturas que o Jarl vê) passam a grelha até 760 px, com os botões numa linha própria. «Candidatura enviada» (`.clapp`) mostra o nome do clã a partir de `CLAN.list` enquanto o `appDoc` não chega (antes ficava «…»).

## Cabeçalho arrumado (23-12-2026, pedido do Mestre; publicado sem aviso)
- A barra de vida saiu do cabeçalho (a vida continua na página do Kriger). As poções ativas passaram do retrato para uma linha por baixo do XP (`bufChips`, `.hpot`/`.hpt`), com o tempo que falta; tocar diz o que fazem (`bufi`).
- Eventos (`evBan`, `.evs`): pensados para 3 no máximo. No telemóvel têm uma fila própria, com nomes inteiros; no PC largo ficam numa linha cada um; em ecrãs médios ao lado da atividade.
- No telemóvel, língua, som, suporte e conta passaram para o botão ⚙ (`openCfg`, ação `cfg`). No PC ficam à vista como antes.
- Segunda volta (23-12-2026, o Mestre achou-o vazio; publicado sem aviso): no telemóvel o logótipo sai do cabeçalho; retrato maior à esquerda e, ao lado, nome + ⚙, XP, poções e a prata, Pedras do Sol e energia a toda a largura (grelha em `.hrow`, `.hwho{display:contents}`). No PC fica igual. O logótipo fica no canto inferior direito da imagem da aldeia, só no telemóvel (`.vlogo`, não apanha toques).
- Nomes da aldeia (`.vlab[data-h]`): «A tua casa» desceu (tapava «O teu drakkar», também no PC); no telemóvel «Forja» desceu e «Fogueira do holmgang» ficou dentro da imagem. Até 380 px o widget parado não mostra a casinha, para «Na aldeia» caber.

## Convite para testar a app (23-12-2026, pedido do Mestre)
- `tstInv`: mensagem única a quem joga em Android, a partir do nível 3, e nunca abriu a app (`G.tstInv`, `G.appN`). Pede o email da conta Google pelo Suporte ou para suporte@. Confirmado em telemóveis reais: `APPIN` funciona (três krigers já abriram pela app). A 23-12 à noite: 7 a participar na Play Console.
- As respostas chegam ao Suporte (`docs`, `col='suporte'`) ou ao Gmail do Mestre; juntar o email à lista «Testadores Min Kriger» e responder com o link de adesão.

## Letra nova (23-12-2026, pedido do Mestre: «farto da font do jogo»; publicado sem aviso)
- Cinzel → **Grenze** (títulos, botões, números) e Alegreya → **Alegreya Sans** (textos). Escolha do Mestre entre Grenze, Germania One e Almendra.
- As letras deixaram de vir do Google: estão em `fontes/` (woff2 e licenças OFL) e declaram-se em `fontes/letras.css`, usado por `index.html`, `registo.html` e `apagar-conta.html`. O tamanho e a altura acertam-se aí (`size-adjust`, `ascent-override`), sem mexer nos `font-size` do jogo.
- `teste-loja.html` ficou com as letras antigas. Por resolver, já vinha de antes: a 1280 px a grelha do armazém (`vKriger`) sai ~28 px da moldura à direita.

## «Grenze do Eremita» (24-12-2026, reportado pelo Mestre; publicado sem aviso)
- A troca da letra Cinzel → Grenze (23-12) mudou também o nome do objeto Cinzel do Eremita nos textos em português (`CHIS`, Guia, avisos). Reposto; `grzMig` (em `migrate`) arranja os relatórios já gravados. Ao trocar uma letra, mudar só `font-family`/`font:`, nunca a palavra em todo o ficheiro.
- Bênção dos erros ×1 ao Ellonson (o Mestre), `erros18`, por este erro.

## Letra descaída no iPhone (24-12-2026, reportado pelo Mestre; publicado sem aviso)
- O Safari/iPhone não conhece `ascent-override`/`descent-override`: a Grenze ficava baixa (escudos da dificuldade `.grd`, XP, nível). As medidas (880/-270) passaram para dentro dos ficheiros `fontes/grenze-mk-*.woff2`; `letras.css?v=2` só guarda o `size-adjust`. Se se voltar a tirar a letra do original, repetir isto com fonttools (`hhea`, `OS/2` typo).
- Números alinhados (`lining-nums`) na barra de XP, no nível (`.hlv`) e nos contadores (`.nb`).

## Escudos da dificuldade novos (24-12-2026, pedido do Mestre)
- Seis escudos (D, C, B, A, S, SS) em `img/ui/dif0..5.webp` (192 px; os antigos `grade0..4` tinham 96 px, restos do escudo vizinho, e a SS era a S com a cor mudada). Feitos no ChatGPT numa grelha 3×2 com o umbo vazio; `ferramentas/escudos.py` recorta-os e desenha a letra **dentro da imagem**, centrada, por isso não depende da letra nem do telemóvel.
- `.grd` só mostra a imagem (o texto fica com `font-size:0`): 50 px na lista, 40 px na janela da missão (`askMis`), 64 px na missão em curso (`misAway`). Os `grade*.webp` ficam só para o `teste-loja.html`.
- Mesmo pacote: a janela da missão (`askMis`) deixou de mostrar a percentagem de sair uma peça; diz por palavras (`misItTx`: sempre, muitas vezes, às vezes, raramente, conforme `GITEM`).
- Mesmo pacote: no PC até ~1350 px a grelha do armazém saía da moldura; `fitH` encolhe também `--bcell` pela largura (mínimo 28 px) e a coluna da esquerda do Kriger pode descer até 420 px.

## Aviso do limite no mercado negro (24-12-2026, reportado pelo Mestre; publicado sem aviso)
- O limite de 10 itens à venda (`MKMAX`, e `limite` no `mk_vender`) funcionava, e o item não sai do armazém. A frase «Já tens 10 itens à venda.» lia-se como «já tens o item à venda»: `mkErr` diz agora que se chegou ao limite e o que fazer.

## Titã acompanha a evolução e 2.º Titã de 26-12 (26-12-2026, pedido do Mestre: «está a morrer muito facilmente»; publicado sem aviso)
- O Titã de 26-12 caiu às 10h31 com 28 ataques: a vida saiu quase no mínimo do sorteio (1 145 046) e a fórmula só via o nível, não o equipamento.
- `tita_atacar` (`supabase/tita.sql`, aplicado no Supabase): a força de cada jogador ativo é o maior entre `0,64·nível^2,9` e o seu melhor dano médio por ataque nos Titãs dos últimos 15 dias (até 3× a fórmula); vida = soma × 3,3 × (0,8 a 1,2 ao acaso). A 26-12 dá ~1,70 M a 2,55 M (antes 1,10 M a 2,03 M). Substitui a fórmula de 20-12.
- 2.º Titã do dia: o primeiro passou para `tita/2026-12-26a` (`TITA_ARQ`), os ataques recomeçam (`TITA_RV`) e a arca já recebida passa para o arquivo (`G.titaMig2`), para poder vir a segunda.

## Recompensa quando o Titã não cai (26-12-2026, pedido do Mestre)
- `titaCons` (chamada no `titaTick`, 5 min depois da meia-noite): quem atacou recebe ferro e madeira por ordem do dano, 75 de cada para o 1.º, a descer por igual até 25 para o último (sem contar o nível, para a ordem nunca falhar); o 1.º leva +2 Pedras do Sol e o 2.º +1. Mensagem «Bergrisi resistiu». O que não cabe no armazém fica guardado (`yuleHold`, fila `G.ygq`).
- Medida: um saque de 8 h dá ~20 de ferro e ~25 de madeira. A arca (3 Pedras do Sol, Selo de Thor e peça) vale sempre mais. Texto na página do Titã e no Guia, sem fórmulas.
- Arca do Titã com o armazém cheio (26-12-2026, publicado sem aviso com a recompensa acima): a peça já não se vende e o Selo de Thor já não se perde; ficam na fila `G.ygq` (`yuleHold`).

## Prémios de liga em falta (26-12-2026, pedido do Mestre; publicado a 26-12-2026 com a ficha `NOTES_V="2026-12-26"`)
- `seasonTick` (fim da temporada: prémio da liga e honra a descer) nunca era chamada: a 21-12 ninguém recebeu o prémio nem a honra mudou. `ST_DEV` + `stDev` (via `GIFTS`, chave `liga0`) entregam 83 Pedras do Sol a 14 krigers e a ★ da liga (`G.lgLast`); 1000 de prata devolvidos ao Bejnardo.
- Honra a 21-12 estimada: honra atual − honra da semana + derrotas a atacar. Calas e Toscany, a menos de 40 pontos, ficaram na liga de cima.

## Prenda de Natal (26-12-2026, pedido do Mestre; publicado a 26-12-2026 com a ficha `NOTES_V="2026-12-26"`)
- `natalTick` (em `giftTick`): 5 Pedras do Sol, 4 Pedras do Ferreiro, 3 Selos de Thor, 1 runa verde (nível 2) de cada tipo e uma peça mítica do conjunto da Aurora (`aur_*`, `ev:1`, qualquer nível a usa), ao nível do kriger, a +0 e sem runas (decisão do Mestre: cada um forja e encaixa). Uma vez por kriger (`G.natal26`), contas criadas até 6-1-2027 (`NATAL_END`). Armazém cheio: fila `G.ygq`.
- `NATAL="aur_escudo"` (Escudo de Eikþyrnir, escolhido pelo Mestre a 26-12). Ficha `NOTES_V="2026-12-26"` (prenda, prémios das ligas, atributos, missões SS e Titã, e anúncio dos duelos novos «nos próximos dias»). Guia: o escudo entrou em «Que conjuntos existem?»; o texto dos avisos deixou de falar do treino. Vende-se no mercado negro e parte-se na forja como qualquer mítico.
- Testado com 24 gravações, 9 lugares, armazém normal e cheio, sem falhas.

## Missões SS com mais prémio (26-12-2026, pedido do Mestre; publicado sem aviso)
- Vencer a Sombra dá sempre uma peça: épica (`lootItem` só com épica; abaixo do nível das épicas o `tierCap` baixa-a) ou, com `SS_ITEM` (50%, antes 20%), lendária/mítica. Pedra do Ferreiro e Selo de Thor com o dobro da hipótese só nas SS (`SS_RARE`, 2.º argumento de `extraDrops`). Textos da missão e do Guia acertados.

## Atributos: um só número e um só botão (26-12-2026, pedido do Mestre depois de o Bernardo reportar valores «errados»; publicado sem aviso)
- Não havia erro nas contas: nos 20 krigers a partir do nível 10, `attr`+`pts` = 25 iniciais + 20 da beta + 3 por nível + 3 por Sombra vencida. O número branco juntava pontos livres e treinados, e o preço só depende dos treinados e do nível: por isso o Bernardo (56 livres + 99 treinados = 155 de Força) pagava mais do que o Mestre (76 + 91 = 167).
- Painel novo, igual no PC e no telemóvel (`atrHtml`): um número por atributo (pontos do jogador: livres usados + treinados) e um só botão (`atup`, `atrUp`). Com pontos livres, «+1» gasta-os e não mostra prata; sem eles mostra o preço. `PTW`: depois do último ponto livre a prata só é aceite 1,2 s depois. Tocar no nome mostra livres/treinados/equipamento/total (`atrInfo`). Saíram as ações `pt` e `trbuy`.
- `touch-action:manipulation` em todos os botões: no iPhone dois toques seguidos faziam zoom.
- Houve uma versão com escolher e confirmar, que não se publicou: o Mestre achou-a confusa.
- Preço do treino (`trPt`) igual para todos: `25 + 8k + 0,18k²` para o k-ésimo ponto comprado nesse atributo; antes `(10+3×nível)×(1+0,15(k−1))`. Curva ajustada aos preços que os jogadores pagavam a 26-12. A janela do atributo e o Guia explicam-no, sem mostrar a fórmula.

## Conjunto da Aurora (26-12-2026, pedido do Mestre: prenda de Natal; publicado a 26-12-2026 sem aviso, sem ninguém o receber)
- Nove peças violeta e prata com o veado Eikþyrnir: `aur_elmo`, `aur_armadura`, `aur_luvas`, `aur_botas`, `aur_arma` (machado), `aur_escudo`, `aur_colar`, `aur_anel`, `aur_pulseira` em `UNIQ`, com `ev:1,my:1` (míticas, decisão do Mestre; não caem em lado nenhum; dão-se com `mkMythic(l,k)`). O Mestre disse que ninguém as recebe todas de uma vez. Imagens `img/it/st_aur_*.webp` e recortes das lutas em `img/fx/cut/`.
- Escudo e armadura refeitos a pedido do Mestre: escudo de tábuas sem céu atrás («fantasioso»), armadura curta com calças em vez de saia (já havia muitas com saia).
- Feitas no ChatGPT em 4 imagens (2×2, 1×2, 1×3 e a dos dois refeitos) e montadas com `ferramentas/conjunto.py`.
- **Falta:** a entrega da prenda, que se trata na conversa dos duelos (ninguém recebe o conjunto todo de uma vez).
- Retratos (26-12-2026): código `a` em `gcode` (`/^aur_/`), nos 15 krigers. `{id}_Aa.webp` é a armadura com a cabeça descoberta; tudo o resto vem **já montado** em `{id}_x{elmo}{armadura}.webp` (elmo da Aurora com qualquer armadura e qualquer elmo com a armadura da Aurora) e `avSrc` devolve o ficheiro direto, sem canvas. O «x» evita nomes que só diferem na maiúscula. Feitos no ChatGPT com uma grelha 2×2 por kriger (só armadura | os dois / só elmo | original) e montados por `ferramentas/retratos.py`, que apaga o cabelo antigo sem comer a armadura. **Elmo ou armadura novos noutros conjuntos: fazer também a combinação com a Aurora.**
- Machado nas lutas: `btAnim` com `aur` (rasto `.baur`, corte `.bslash.aur`, faíscas violeta), só quando a arma é `st_aur_arma_t`. Som `w_axe`.

## Bênção dos erros ao Bejnardo (26-12-2026, pedido do Mestre, publicado sem aviso)
- `erros19`, por ter reportado a confusão nos números dos atributos.

## Compensação pelo preço do treino (26-12-2026, pedido do Mestre; publicado sem ficha)
- `TRC` (uid → [prata, tipo]) e `trComp`, em `giftTick`, uma só vez (`G.gifts.trp1`), com mensagem. O nível de cada compra não está gravado: estimou-se simulando as compras ao ritmo da prata ganha a cada nível (a fórmula antiga foi sempre a mesma). Gastaram a mais: RDSA 30 000, Bernardo 27 000, Ellonson 11 000, Chefe Vinagre 7000, Toscany, Anjinho e XELUX 5000 (estimativa menor, subidos para não receberem menos do que os outros). Os outros que treinaram: 5000 (ou 1000 abaixo do nível 20). De fora: quem só treinou 1 ponto (Revisor, LOKI).

## Duelos novos (26-12-2026, pedido do Mestre com ideias do Bejnardo e do RDSA; por publicar, ramo `duelos`)
- **Cartões** (`hgList`, `hgCards`, nomes em `HGT_`): Fácil, Médio e Difícil (o Mestre não quis «mais fraco»). A dificuldade mede-se a simular lutas (`hgChance`, `HG_BAND`), não pelo poder. Entra primeiro um jogador, depois um dos `BOTS`, e só no fim uma Sombra afinada (`hgGhost`). Honra `HG_W`/`HG_L`; prata e XP ×1,2 / ×1,75 / ×3 (`hgStake`, `hgGain`), para em média ninguém ganhar menos do que antes. A lista refaz-se se o equipamento mudar (`HGSIG`).
- **Rivais** (`hgRival`, `ligRows`): qualquer um da mesma liga. Quem cabe num cartão (`hgSlot`) vale o mesmo que lá; os outros seguem a curva `HG_CURVE`. `HG_PAIR` = 3 duelos por dia a valer honra contra a mesma pessoa; depois de `HG_FULL` = 20 duelos no dia a honra vale metade. Série +3 à 3.ª e +6 à 5.ª (`G.hgS`); vencer o líder +5 (`ligLead`).
- **Ligas** (`LIG`, `ligTick`, docs `liga/<semana>`): o servidor refá-las à segunda-feira pela honra da temporada (`fazer_ligas`, `liga_de`: 3 ligas até 39 krigers, 5 a partir de 40). Prémios por liga em `WK_PR` (`fechar_semana` grava `lig`).
- **Recomeço** (`hgStart`, `G.hgv=2`): honra 1000 e contas a zero; recorde em `G.hgRec`. `seasonTick` passou a ser chamada (não era, por isso a temporada de 21-12 falhou) e põe a honra a 1000 em cada estação.
- **Prémio de encerramento** (`HG_FIM`, dentro de `hgStart`): 10/7/4/2/1 Pedras do Sol pela honra antiga (Valhalla a Bronze), só para quem já duelou.
- **Atacado** (`supabase/duelos.sql`): perde metade, no máximo 3 vezes por dia. Frasco de proteção no Mercador (`buyFrasco`, `hg_frasco`): 4 h, um por dia.
- **Estreia, por esta ordem:** 1) aplicar `supabase/duelos.sql`; 2) `select public.fazer_ligas(true);` (usa a honra antiga); 3) publicar o `index.html`. Fazer numa segunda-feira, depois de fechada a semana.
- `ensaio.html` (feito por `ferramentas/ensaio.py`): a mesma página com a conta de quem entra, mas sem gravar nada (bloqueia as escritas na rede). Apagar depois da estreia.

## Inglês para quem vem de fora (26-12-2026, pedido do Mestre: divulgar o jogo em sítios estrangeiros; publicado a 26-12-2026 sem aviso)
- Arranque: sem língua guardada, quem já tem jogo no aparelho fica em português; numa primeira visita com `navigator.language` que não comece por `pt`, o jogo abre em inglês. Fica gravado em `minkriger-v1-lang`.
- `registo.html`: PT e EN (`.pt`/`.en`, botões `#lgpt`/`#lgen`, `L(pt,en)` nas mensagens), com Termos e Privacidade traduzidos (vale a versão portuguesa).
- `index.html`: descrição e imagem de partilha (`img/app/partilha.jpg`, a da Play Store) para os links em Reddit, Discord e WhatsApp.
- Emails da conta (confirmar, palavra-passe, mudar email) em PT e EN no mesmo email, assunto incluído; já ativos no Supabase desde 26-12-2026, cópia em `supabase/emails/`.
- Candidaturas a 26-12-2026: pbbg.com (conta do Mestre, à espera de revisão) e browsergames.top (por email). O Reddit fica a cargo do Mestre.
- Falta: `apagar-conta.html` continua só em português.

## Caixas dos eventos a piscar (26-12-2026, pedido do Mestre: passavam despercebidas; publicado sem aviso)
- A caixa de um evento que o jogador ainda não abriu pisca (`.evnew`, `evblk`); para quando a abre. `evNew`/`evSee`/`evKey` com `G.evSeen` (segue a conta). O do Titã volta a piscar em cada quarta e sábado, até ser aberto ou o Titã cair. Com «reduzir movimento» fica acesa sem piscar. Evento novo: juntar `evNew("nome")` à caixa em `evBan`, `evSee("nome")` à ação e a chave em `evKey`.

## O Titã passa a chamar-se Jötunn (26-12-2026, pedido do Mestre: há outro jogo que usa o termo «Titã»; publicado sem aviso)
- «Bergrisi, o Jötunn da Montanha» / «the Mountain Jötunn» em todos os textos (caixa do evento, página, mensagens, relatórios, Guia e fichas antigas). `Bergrisi`, o título «Caçador de Bergrisi» e o «Jötunn do Solstício» (Yule) não mudaram. Os nomes no código e no servidor continuam `tita*`. Mensagens já recebidas ficam com o texto antigo.

## Árvore: monstros novos com os pés na terra e ataques novos (26-12-2026, pedido do Mestre; publicado sem aviso)
- **Estilo dos monstros da Árvore:** sombrio e realista, como Midgard (referência no ChatGPT: `ygg/m/10, 19, 56, 11`). Nada de divindades, brilhos, cristais, robôs nem armas de luz; armas direitas e mãos certas. O que sair deformado refaz-se.
- Trocados por parecerem divindades: 91 «Gigante da Tempestade» → «Carrasco do Thing»; 333 «Guardiã de Alfheim» → «Caçador-Mor de Alfheim». Tiradas riscas claras das bordas de algumas imagens antigas.
- `ferramentas/arvore.py` (tira do browser e junta a `YGD`/`ATKI`), `ferramentas/arvore.json` (monstros de Svartalfheim já aceites, ainda fora do jogo), `ferramentas/ataques.py` (corta folhas de armas em fundo magenta).
- **Ataques novos** em `btAnim`: martelo `ma`, tronco `to`, picareta `pi`, remo `re`, pedregulho `rk`, punho de pedra `gp`, corrente `co`, tentáculo `te`, veneno `ve`, fogo `fo`. Imagens em `img/fx/cut/` (`martelo_t`, `tronco_t`, `picareta_t`, `remo_t`, `corrente_t`, `tentaculo_t`, `veneno_t`, `fogo_t`); a `moca_t` foi refeita (tinha o cabo partido). Os 117 da Árvore foram vistos um a um e acertados em `ATKI`.
- **Svartalfheim (112–221) feito menos 212–214, 216–218 e 220** (esses mostram o monstro de reserva até haver imagem). Arrumado por zonas: galerias, túneis das raízes, lago subterrâneo, forjas, grutas dos trolls, cidade dos anões. Cada mundo tem o seu cenário e a sua gente (Alfheim floresta, Vanaheim pântano, Jötunheim montanha, Niflheim costa gelada, Muspelheim lava e cinza, Helheim campas, Asgard fortaleza nas alturas).
- `ferramentas/arvore_ordem.py`: `arrumar(ordem)` por zonas e `espelhar(números)`; o que já está espelhado fica em `ferramentas/arvore_espelho.json` (também se espelhou parte de Midgard).
- Mais armas: foice `fc`, pá `pa`, mangual `mn`, tocha `tc`, alabarda `al`, cajado `ca`, tridente `td`, chicote `cc`, rede `rd`. As armas compridas dos inimigos acertam agora no meio do cartão do kriger.
- A fila das grelhas por fazer (89) está no separador do ChatGPT do Mac: `localStorage.mk_g`.

## Barra de vida do Jötunn a piscar cheia (26-12-2026, erro visto pelo Mestre; publicado sem aviso)
- `vTita`: até o servidor responder (`TT.dk!==dk`) a barra fica vazia com «A ver como ele está…» e o botão de atacar não aparece; antes mostrava-se cheia com «Ninguém o atacou ainda hoje». `titaLoad`: se a leitura falhar, tenta outra vez 5 s depois.

## Árvore: Svartalfheim completo e mais 9 de Alfheim (27-12-2026, publicado sem aviso)
- Feitos os 7 que faltavam (212–214, 216–218, 220). O ChatGPT bloqueou a fila automática («Unusual activity»): **não voltar a pôr pedidos em fila**. O Mestre cola e envia cada pedido; a Claude vai buscar a grelha, corta, revê e junta. Pedidos por ordem em `ferramentas/arvore_fila.json` (grelhas 1 e 2 feitas; 3 a 11 fecham Alfheim).

## Símbolos dos separadores a desaparecer no Mac (27-12-2026, erro visto pelo Mestre; publicado sem aviso)
- Na app do Safari no Mac, 7 dos 10 símbolos do menu (`.nv .ni img`) só apareciam com o rato por cima ou no separador aberto. Causa: `filter` no `.ni` e outra vez na imagem, que o Safari deixa por desenhar quando o `render()` refaz o menu. No telemóvel já estavam desligados; agora saíram em todos os ecrãs, e as imagens levam `decoding="sync"`. Não voltar a pôr `filter` nesses símbolos.

## Títulos à escolha (27-12-2026, pedido do Mestre; publicado sem aviso)
- Cada kriger escolhe um título na página do Kriger (`ttPick`, `#ttsel`, `G.tsel`; "" = nenhum; por escolher = o mais recente). Os outros veem só esse, por baixo do retrato no perfil (`ttHtml`, campo `ts` no documento do ranking); saiu a lista de títulos do perfil. Na tabela do ranking não aparece. `ttN` traduz os títulos PT/EN.

## As Doze Sombras (27-12-2026, ideia do Mestre; publicado a 27-12-2026 sem aviso)
- Anúncio com data marcada (27-12-2026, pedido do Mestre): a ficha `NOTES_N` abre sozinha a 30-12 às 8h (`notesSched`) e, depois de o evento acabar, fica só no histórico das Atualizações. **Quem publicar uma ficha nova a partir de 30-12:** passar esta para `NOTES_H` e apagar `NOTES_N`. Uma ficha nova antes de 30-12 com `NOTES_V` menor do que "2026-12-30" não a estraga.
- Evento das 15h de 31-12 às 10h de 1-1 (`NY_START`, `NY_END`; a caixa aparece às 0h de 31 com contagem, `NY_SHOW`). Página `vSombras` (TAB `sombras`), estado `G.ny26` {f: mês, cd, n}. Doze lutas contra a própria Sombra, uma por mês; a força (`nyK`) é procurada por simulação para cada kriger ter a hipótese `NYP` (97% em janeiro … 50% em dezembro, que é igual a ele). Testado com 21 gravações: a mesma hipótese a ±8 pontos.
- Espera de 30 min ganhe ou perca (`NY_CD`), sem Pedras do Sol para a saltar, sem energia e sem prender o kriger. Perder não dá nada e repete o mês.
- Prémios do Mestre: prata e XP em missões S (`NYM`), 1 Pedra do Sol por mês; junho runa verde, agosto 1 cinzel, setembro 1 Pedra do Ferreiro, outubro 2 cinzéis, novembro e dezembro o prémio das SS com peça (`nyItem`, sem pontos de atributo) + Pedra do Ferreiro / Selo de Thor; dezembro dá o título «Vencedor das Doze Sombras 2026». Recursos (ferro, madeira, peles, dentes, âmbar) de uma missão S: o triplo de janeiro a agosto, o dobro de setembro a dezembro (`NYR`, `nyMul`, `nyMats`). A madeira iguala o ferro (27-12-2026). Armazém cheio: `yuleHold`.
- Cenários por mês em `img/ny/01..11.webp` e `sol.webp` (`nyImg`), pintados no ChatGPT em 3 grelhas 2×2 (27-12-2026, a pedido do Mestre, enviados um a um pela Claude no browser do Mac, sem fila e sem bloqueio); cor em `NYC`. O `sol` é o primeiro nascer do sol de 2027: quem vence as doze vê lá o seu retrato a cores. A figura respira, o cenário desliza e sai fumo dos ombros (`nySmoke`). A Sombra é tingida com a cor do mês na página (`.nyw.sh`) e na luta (`b.nc`, `.bsh.nys`); dezembro fica como nas SS (`.dz`). Por cima pinta-se um canvas (`nyPaint`, `nyBase`, `nyFx`, `nyLoop`): o kriger é separado do fundo do retrato (`nyCut`, testado nos 15 krigers) e fica em silhueta no cenário do mês, com efeitos a mexer (neve, cristais, degelo, chuva, pétalas, raios de sol, pirilampos, brasas, folhas, corvos, relâmpago). Com «reduzir movimento» fica parado. `verificar.js` testa as doze lutas a ganhar e a perder e a página.

## Arma do adversário nos duelos (27-12-2026, erro visto pelo Mestre; publicado sem aviso)
- O kriger do lado direito aparecia sempre com uma espada (`atkB`: retratos `img/av` = `sw`), por isso quem era desafiado via-se no relatório com a arma errada. As contas da luta estavam certas. Agora `doHolm0` guarda em `bt.ow` a arma, o som e o escudo do adversário (`foeGear`, do `eqf` do ranking); `owOf` valida. Sem arma, luta de punhos.
- Relatórios antigos de quem foi desafiado (`m.def`, sem `ow`): mostra-se a arma que o jogador tem agora. As Sombras continuam com a espada.

## Calendário de festas para eventos em 2027 (pesquisa de 27-12-2026, pedido do Mestre)
Para que serve: quando uma destas datas se aproximar (3 semanas antes), lembrar o Mestre e pensar com ele num evento. Nada disto está decidido. O Jötunn vem às quartas e sábados: (J) = a data calha num desses dias.
**Festas nórdicas e vikings**
- 22-1 (sex) Þorrablót / bóndadagur, começo do mês de Þorri; lua cheia no mesmo dia (blót do meio do inverno pela regra da lua, 22 a 24-1).
- 26-1 (ter) Up Helly Aa, em Lerwick (Shetland): procissão de tochas e queima de um drakkar.
- 8 a 14-2 Festival Viking de Jorvik (York). 21-2 (dom) konudagur, começo do mês de Góa.
- 20-3 (sáb, J) equinócio da primavera. 22-3 (seg) Dísablót pela regra da lua cheia (dísir e valquírias).
- 20 a 22-4 Sigrblót, o blót da vitória (lua cheia 20-4); 22-4 (qui) primeiro dia de verão na Islândia.
- 30-4 (sex) Noite de Valpúrgis: fogueiras. 3 a 9-5 mercado viking de Ribe.
- 8-6 (ter) saque de Lindisfarne (793), início tradicional da Era Viking.
- 21-6 (seg) solstício de verão; 25 e 26-6 Midsommar na Suécia e Finlândia; 23-6 Sankt Hans na Noruega e Dinamarca.
- 28 e 29-7 Olsok / Ólavsøka: batalha de Stiklestad (1030). 29-7 a 1-8 Moesgaard. 1-8 (dom) Romaria Viking de Catoira (Galiza).
- 2-8 (seg) eclipse do sol, 92% em Lisboa às 9h44 (8h40 a 10h54): Sköll, o lobo que persegue o sol.
- 23-9 (qui) equinócio do outono. 25-9 (sáb, J) batalha de Stamford Bridge (1066), fim tradicional da Era Viking.
- 9-10 (sáb, J) Dia de Leif Erikson. 15 a 17-10 Vetrnætr (Noites de Inverno) pela lua; 23-10 (sáb, J) primeiro dia de inverno na Islândia. 14-11 (dom) Álfablót pela lua.
- 13-12 (seg) Lussinatt (Noite de Lussi, folclore nórdico; não usar a Santa Lúcia). 22-12 (qua, J) solstício de inverno e Yule.
**Resto do mundo**
- 6-2 Ano Novo Lunar (Cabra). 9-2 Carnaval. 22-3 Holi. 1-4 Dia das Mentiras. 1-5 Dia do Trabalhador. 15-9 festa da Lua (meio do outono, calculada; há sites com 25-9, errado). 18-9 Oktoberfest (por confirmar). 29-10 Diwali. 31-10 Halloween. 1-2-11 Dia dos Mortos. 31-12 Ano Novo.
- **Sem festas cristãs** (decisão do Mestre, 27-12-2026: o jogo é viking): saíram a Páscoa, Reis, São Valentim, São Patrício, Santo António, São João e São Martinho. O Olsok fica só como a batalha de Stiklestad. O Mestre também acha que o Natal talvez não devesse ter entrado; sugestão da Claude, por decidir: em 2027 chamar-lhe só Yule.
- **Eventos não gastam madeira** (o Mestre, 27-12-2026): já faz falta para o drakkar do clã, as armas e os escudos. A 27-12, 4 dos 10 krigers de nível 40 ou mais tinham menos de 80; sobram peles, dentes e ferro. O evento deve dar madeira em vez de a pedir.
- **Ideia do Mestre para o Up Helly Aa (27-12-2026, a fechar a 4-1):** o Rei mandou construir um drakkar gigante. Durante o evento, cada missão pode deixar cair, além dos espólios normais, uma madeira especial só do evento (não é a do armazém). Os krigers doam-na para construir o barco, e quem doar mais recebe recompensas maiores. A quantidade de madeira especial depende só da dificuldade da missão, nunca do nível: uma missão A dá o mesmo a um kriger de nível 10 e a um de nível 100 (o Mestre, 27-12-2026). O Carvalho do Rei (nome provisório) cai sempre nas missões durante o evento. O barco constrói-se por fases, uma de cada vez: o casco é a que pede mais; os mastros, a seguir, também pedem muito, mas menos do que o casco. A classificação é de quem doar mais no total. Proposta por missão, ainda por confirmar: D 1, C 2, B 4, A 6, S 8, SS 10. Sem limite de doação por dia (a energia já trava). Fases propostas para cerca de 20 krigers ativos: casco 1400, mastros 900, convés 500, escudos 400 (acertar em janeiro com os krigers ativos; o que passar de uma fase entra na seguinte). **Com o barco pronto continua-se a doar, sem limite, até ao fim:** é lenha para a fogueira da última noite, conta para a classificação, e quanto mais lenha, maior a fogueira (o Mestre, 27-12-2026). A pilha de lenha vê-se ao lado do barco desde o primeiro dia e cresce ao mesmo tempo que ele, com cada doação, sem limite (aprovado pelo Mestre). **Feito e publicado a 1-1-2027**; ver «O Drakkar do Rei» no fim.
- 9-3 fim do Ramadão e 16-17-5 Eid al-Adha: festas religiosas, melhor não fazer jogo com elas.
**As mais fortes para eventos (sugestão da Claude):** Up Helly Aa/Þorrablót (22 a 26-1), Sigrblót (20 a 22-4), Lindisfarne (8-6), solstício (21 a 26-6), eclipse (2-8), Stamford Bridge (25-9), Noites de Inverno até Halloween (15 a 31-10), Lussinatt e Yule (13 a 22-12).
**Certeza das datas:** as dos blóts antigos variam conforme a fonte; as «pela lua» seguem a regra da Nordic Asa-Community (asa-samfundet.se) com luas cheias calculadas. Confirmar outra vez antes de anunciar.

## Poder atrasado na lista do clã (27-12-2026, erro visto pelo Mestre; publicado sem aviso)
- A ficha de cada membro (`mem[u].pw`, e a de quem aceitou a guerra, `war.acc[u].s`) só se atualizava com mais de 5% de diferença (`clAfter`): o Ellonson tinha 29 mil e a lista dizia 27 979. Agora basta 1%, e a lista mostra o poder ao momento (`clPwOf`: o próprio por `clPw`, os outros por `rkPw`).
- Bênção dos erros ×1 ao Ellonson (o Mestre), `erros20`, por este erro e pelos outros que encontrou hoje.

## Elmo devolvido ao Mestre (27-12-2026, a pedido dele; publicado sem aviso)
- `elmoBack` (`GIFTS`, `elmo27`): Elmo de Ferro Negro de nível 54, +3, ganho ao Guardião de Midgard às 21h53 e partido na forja logo a seguir. Os valores dos bónus foram sorteados de novo, porque só existe a última gravação, mas nos atributos que o Mestre disse que tinha: força, destreza e vigor (`elmoAtr`; `elmo27b`/`elmoFix` acerta-o se já o tiver recebido). A arma do Zack (partida entre 24 e 26-12) não foi devolvida; a decisão é do Mestre.

## Mercado negro só a prata (28-12-2026, decisão do Mestre, publicado a 28-12; muda a 1-1-2027)
- Porquê: o Paddle só aceita vender Pedras do Sol se não passarem entre jogadores.
- Muda sozinho a 1-1-2027 (`MKP_T`; a mesma data em `supabase/mercado_prata.sql`): `mkPrata`, `mkEnd`. Os anúncios com preço em Pedras acabam e o jogo do dono recolhe o item (`mkSettle`, com 5 min de folga; armazém cheio: espera). As vendas em Pedras já feitas pagam-se na mesma.
- Anúncio único a todos nas Mensagens (`mkAnun`, `G.mkAnV`). Guia e texto de desbloqueio atualizados.
- +3% de prata desde o mesmo dia (saiu primeiro com 10%; o Mestre baixou minutos depois, `mkAnun` corrige as mensagens já entregues) (`PRATA_X`, `prataUp`, pedido do Mestre): no bónus `ouro` de `heroStats` (`goldFor`, `saqGold`, `nyPay`: missões, masmorras, saques, duelos, Jötunn, Árvore, eventos) e em `dqClaim`. Não mexe na venda de itens, no prémio das guerras do clã nem no mercado. Antes da mudança: 133 de 184 vendas eram só a prata; lendário ~2500, épico ~500. Rever em meados de janeiro.
- Corrigido: um item já vendido dizia «Precisas do nível 20» (`mkErr`: «indisponivel» contém «nivel»).
- `supabase/mercado_prata.sql` aplicado no Supabase. Teste: `simulador/mercado.js`.

## 20 Pedras do Sol ao Calas (28-12-2026, pedido do Mestre)
- `GIFTS`, `refjs1`: o Joca e o Sapas chegaram ao nível 10 a 23-12, antes de o evento dos recrutas começar, e o limite antigo de 3 amigos já estava gasto (`refGot` = -1). Não voltar a pagar estas duas recomendações.
- 28-12-2026, pedido do Mestre: o Myushi (nível 1, criado a 23-12) ficou como recruta do Ellonson. Posto à mão na gravação dele (`ref`, `refT`, com `t` e `pt` mais 1 s para o aparelho adotar a nuvem). Os prémios saem sozinhos por `refTick` quando chegar ao nível 10; não pagar à mão.

## Mais vida por ponto de Vigor (27-12-2026, pedido do Mestre: o dano estava alto para a vida; publicado a 28-12-2026 com os duelos novos)
- `VIG_HP`=15 (antes 10) em `heroStats`. Os monstros batem mais na mesma medida: `vgK(nível)` dentro de `enemy()` (também vale para os deuses, por `clBoss`). Os adversários de referência do poder (`fixed===2`) não mudaram, por isso o poder dos krigers sobe. O Jötunn não precisou de nada (`titaFoe` usa a vida do próprio).
- Fichas guardadas: `rankPush` e `clSnap` gravam `v`=15; as que não têm `v` passam por `vgSnap` ao ler o ranking e em `clFight`. Guerra só com fichas antigas: o deus luta como antes, para os relatórios antigos não mudarem.
- Medido com as gravações reais: do nível 26 para cima, os duelos passam de 5 para 7 golpes; masmorras, Árvore e guerras do clã ficam iguais (menos de 1 ponto de diferença). Anunciado como ajuste da vida e do dano, na ficha `NOTES` e no aviso do WhatsApp dos duelos.

## Título escolhido visível aos outros (28-12-2026, com a estreia dos duelos)
- No documento do ranking o título ia no campo `ts`, que também leva a hora da gravação e a gravava por cima: os outros viam sempre o título mais recente. Passou para o campo `tl` (`rankPush`, `rankLoad`).

## Estreia dos duelos novos (28-12-2026, publicado a 28-12 de manhã, com ficha de novidades)
- `supabase/duelos.sql` aplicado (migração `duelos_novos`), `fazer_ligas(true)` corrido uma vez: `liga/51` com 23 krigers (8 Valhalla, 7 Ouro, 8 Bronze). A semana 50 paga-se pelas regras antigas (`WK_OLD`).
- `ensaio.html` ficou só como atalho para o jogo.

## Frasco de proteção que não se podia comprar (28-12-2026, erro visto pelo Mestre; publicado sem aviso)
- `buyFrasco` chamava `ask` sem o texto do botão: aparecia código no botão e carregar nele não fazia nada (nem cobrava). Agora diz «Beber». `verificar.js` passa a recusar qualquer `ask` sem botão.
- **Passou a guardar-se** (28-12-2026, pedido do Mestre; publicado sem aviso): compra-se no Mercador (um por dia, `G.frB`), fica no armazém como poção `prot` (`POTS`, `img/it/pot_prot.webp`) e bebe-se quando se quiser (`drinkFrasco`), sem limite por dia; cada um soma 4 horas (`hg_frasco` em `supabase/duelos.sql`; a tabela `hg_frascos` deixou de ser usada). Se o servidor falhar, o frasco não se gasta.

## Estrelas das ligas fora da lista do ranking (28-12-2026, pedido do Mestre; publicado sem aviso)
- As estrelas (`r.lt`) eram da liga da temporada passada e, ao lado da liga desta semana (`lgTag`), pareciam um erro. Saíram da lista e a informação passou para o perfil: «Liga da temporada passada», com a estrela e o nome.

## Botão «Ligas» no ranking (28-12-2026, pedido do Mestre; publicado sem aviso)
- Ranking → Jogadores → «Ligas» (`RKMODE` "ligas", `rkLigas`, `ligKs`): os 3 primeiros de cada liga pela honra da semana, o prémio de cada uma e um botão para a ver toda (`RKLG`, ação `rklg`). Página acrescentada ao `verificar.js`.

## Subir e descer uma liga por semana (28-12-2026, pedido do Mestre; publicado sem aviso)
- Só se sobe ou desce uma liga de cada vez, pela honra da semana. Em cada fronteira sobem e descem cerca de 20% da liga mais pequena (mínimo 1); se uma liga estiver cheia ou vazia demais, mais alguns. Simulado com 23, 45 e 200 krigers: com 25% ou mais, muitos andavam a subir e a descer todas as semanas.
- Servidor (`supabase/ligas.sql`): `fazer_ligas(alvo)`, `liga_contas`, `liga_chaves`; `fechar_semana` faz logo as ligas da semana seguinte com as contas do fecho (a tarefa das 0h01 é só rede de segurança). `liga/<wk>.s` = {liga:{up,dn}}, certo desde segunda-feira. Para subir é preciso ter ganho honra; sai da lista quem está na mais baixa sem duelar há 14 dias.
- Jogo: `ligCut`, `ligLn` (linha verde e vermelha, no Holmgang e em Ranking → Ligas com a liga aberta), `ligSt` («Se a semana acabasse agora…»), `ligMsg` (mensagem a quem muda de liga). Guia e ficha de 28-12 corrigidos. Aos jogadores não se diz a percentagem.

## Poções: a ficha avisa que não contam no Holmgang (28-12-2026, pedido do Mestre; publicado sem aviso)
- Com poções ativas, os números que elas aumentam ficam a verde na ficha do kriger (`potVal`) e uma nota diz com que vida, dano, defesa e poder se luta no Holmgang (`potNote`, no Kriger e no Holmgang). Sem poções não aparece nada. As contas dos duelos não mudaram (`hgMe`, `NOBUF`).

## Fundo parado e janelas que não arrastam a página (28-12-2026, pedido do Mestre; publicado sem aviso)
- **Imagem de fundo:** até 600 px andava com a página e esticava-se à altura dela (`background-attachment:scroll`, porque o iPhone não faz `fixed`). Agora vive em `body[data-bg]::before`, uma camada fixa em todos os ecrãs. O `body[data-bg]` tem de ficar sem fundo próprio, senão tapa-a.
- **Janelas** (`#modal`, `#battle`, `#mksb`): enquanto há uma aberta, o dedo e a roda só deslizam o que está dentro dela (função anónima a seguir a `fitH`, com `MutationObserver`). O chat do clã (`.alpbox`) também não puxa a página quando chega ao fim. As listas dentro das páginas (Aldeia, Forja, Taberna no PC) continuam a passar o deslize à página.

## Poder do ranking sem poções (28-12-2026, erro visto pelo Mestre; publicado sem aviso)
- `rankPush` já gravava o poder sem poções, mas a própria linha (`rkPw`) e o poder do clã (`clPw`: lista, ranking de clãs, candidaturas) contavam-nas. Passam a usar `hgMe()`. Nas guerras do clã (`clSnap`) as poções continuam a contar.
- Os adversários do Holmgang não eram afetados: as Sombras (`hgGhost`) saem de `hgMe()` e os krigers da aldeia (`botBuild`) só dependem do nível.

## Prémios do clã sem sorte (28-12-2026, pedido do Mestre: «não pode haver diferenças»; publicado a 28-12-2026 sem anúncio)
- Antes, a peça, o mítico e o Selo de Thor eram sorteados a cada membro e a prata dependia do nível. Agora todos os que foram à guerra recebem o mesmo (`clPay`): prata `CLPRATA`, Pedras do Sol `clSun` (repetições sempre 5, `CLSOLR`; primeira vitória o dobro de `CLSOL`, no mínimo 10), Selos de Thor `CLSELO`, Pedras do Ferreiro `CLEMB`. Primeira vitória do clã (`fw`): tudo a dobrar e uma peça; repetições sem peça.
- Peça (`clPiece`, tipo por adversário em `CLPC`): do nível do kriger e na melhor raridade que ele já pode usar (`qMax`): lendária nos 6 primeiros, Valquíria mítica do Njörðr ao Odin; quem não tem nível recebe a raridade abaixo, e assim por diante. Abaixo do 71, do Njörðr em diante sai o conjunto lendário de Jörmungandr (`serp_`), para não repetir as peças do Lobo; abaixo do 36, desenho do Corvo (6 primeiros) ou do Urso. Atributos fixos, no máximo da raridade.
- Armazém cheio: fica guardado (`yuleHold`). Guerras acabadas antes de `CL_FIX` (28-12-2026, 12h) seguem a regra antiga, para quem ainda não abriu o jogo receber como os outros.
- Na página do Clã há dois quadros (`clPrizes`): «Prémios da primeira vitória» (já a dobrar, com a peça ao nível de quem vê) e «Prémios das repetições»; sem probabilidades. Guia atualizado. `verificar.js` testa os prémios dos 15 adversários.
- Compensação (`clComp`, em `giftTick` depois de `SYNCED`; uma vez, `G.clcV`): por cada uma das 4 vitórias anteriores (`CLCOMP`, lidas de `G.clw`), metade da prata do prémio novo, os Selos, as Pedras do Ferreiro e, nas primeiras vitórias, a peça ao nível de agora. Quem já tem a peça lendária recebe outra do Lobo de Sangue (ou de Jörmungandr) que lhe falte. Mensagem própria a cada um: «O clã luta junto, o clã recebe igual».
- Guerras de 72 em 72 horas em vez de 4 dias (`CL_CD`, `x.cdv=3`; `clCd` desconta 1 dia às marcadas com `cdv` 4). Com 60 horas a hora de marcar alternava entre a tarde e a madrugada.

## Cinzel à venda mais vezes (28-12-2026, pedido do Mestre; publicado sem aviso)
- Mercador: `CHIS_MERC` 6% por dia nos recursos do dia, por prata (antes 2%, `RARE_MERC`), e `CHIS_SHOP` 5% na Banca do Sol (antes 4%). Pedra do Ferreiro e Selo de Thor sem mudança.

## Recursos do Mercador conforme o nível (28-12-2026, pedido do Mestre; publicado sem aviso)
- Cada lote dos recursos do dia traz uma quantidade conforme o nível (`MERCQ`, `mercQ`): até ao 25, 3 a 10; 26 a 50, 10 a 25; 51 a 100, 20 a 50; acima de 100, 40 a 100 (antes 1 a 4 para todos). O âmbar, muito mais caro, vem em menos: 1 a 4, 3 a 8, 5 a 12, 10 a 25. Continuam 1 a 4 lotes por dia e o mesmo preço por unidade. As lojas de hoje refazem os recursos (`mv4`=4) sem perder os raros.

## Poder do perfil igual ao do ranking (28-12-2026, erro visto pelo Mestre; publicado sem aviso)
- O perfil de cada kriger no ranking (`openProf`) fazia a sua própria conta e esquecia o bloqueio do escudo: mostrava cerca de 6% a menos (RDSA: 27 672 em vez de 29 545). Passa a usar `rkPw`, a mesma conta da lista.
- `verificar.js`: a compensação do clã só se verifica quanto a peças repetidas em quem ainda não a recebeu (`G.clcV`); dava falso alarme no HURGAN, que já a tinha.
- Bênção dos erros ×1 ao RDSA, `erros21`, por ter reparado nisto. Conferido antes com 25 gravações: ficha sem poções, lista, perfil, clã e duelos dão o mesmo poder em 24; o XELUX difere 5 pontos por ter a ficha do ranking antiga.

## Holmgang: semana de testes (29-12-2026, pedido do Mestre; publicado com anúncio)
- Honra só entre jogadores e sem limites por dia (saíram `HG_PAIR`, `HG_FULL`, `HG_W`, `HG_L` e a `hgCurve`). O vencedor tira ao vencido exatamente o que ganha: `hgPart(honra de quem perde, chance que o vencedor tinha)`, de 1 a 60. Extras que não saem a ninguém: líder (`HG_LEAD`) e série.
- Bots (krigers da aldeia e Sombras): prata e XP como antes, contam para a série, sem honra (nem a ganhar nem a perder). O prémio da série (`HG_S3`, `HG_S5`) só se paga ao vencer um jogador; `G.hgSp` marca que o dos 3 já foi pago.
- Mantêm-se os 10 minutos entre desafios, a hora de proteção de quem perde ao ser atacado, os frascos e as ligas.
- Servidor (`hg_atacar`, em `supabase/duelos.sql`): com `rel.r=3` desconta o valor inteiro e sem limites; sem isso vale a regra antiga (páginas ainda abertas). Aplicado no Supabase a 29-12-2026 (migração hg_semana_de_testes).
- Anúncio: ficha `NOTES_V="2026-12-29"` e mensagem a cada kriger (`hgAnun`, uma vez, até `HG_TEST`), porque a ficha das Doze Sombras passa à frente a 30-12. Aviso na página do Holmgang até 5-1-2027 (`HG_TEST`). As regras não voltam atrás sozinhas nessa data: o Mestre decide.
- Simulado com 23 krigers reais, uma semana: a honra fica entre cerca de 700 e 1600.

## Duelos: combate mais justo (29-12-2026, pedido do Mestre; publicado com a semana de testes)
- Só no Holmgang (`fight(...,{duel:1})`, regras em `DUEL`): crítico ×1,5 (era ×2), a Inteligência anula no máximo 90% da defesa (`sab`), o golpe de abertura faz metade do dano (`ab`), a Destreza pesa mais no crítico e na esquiva (`dx`) e a luta pode ir a 30 rondas. O bloqueio ficou: tirá-lo só tornava as lutas mais curtas. Masmorras, missões, Árvore, clã e poder iguais.
- Vida do duelo (`duK`, `duP`): 70% da do kriger mais metade da vida típica do nível, e um fator igual para os dois (`duPace`) para um duelo renhido durar cerca de 9 rondas em qualquer nível.
- Porquê: com as gravações reais, um crítico tirava em média 42% da vida, quem dava o primeiro ganhava 70 a 75%, quem começava ganhava 59%, e 10% de pontos a mais rendiam 67% (Força), 77% (Destreza), 79% (Vigor) e 69% (Inteligência) de vitórias contra o mesmo kriger. Agora: 22%, 62%, 50% e 75 a 77% nos quatro.
- Não resolve diferenças grandes de nível ou de equipamento, nem é suposto: os pares equilibrados são os mesmos (33).

## Som de derrota das krigers (29-12-2026, pedido do Mestre; publicado sem aviso)
- `snd/derrota_f.mp3` (`SNDF.lose_f`): «Female Character Death Vocal 3», de freesound_gamestudio (Pixabay, licença livre, escolha do Mestre), com a mesma espada a cair do `derrota.mp3`. Toca em `btEnd` quando o retrato do kriger é de mulher (`G.av` começa por `f`). O grito dos críticos continua igual para todos.

## Combate novo em todo o jogo (29-12-2026, pedido do Mestre: «não era só nos duelos, era em tudo»; publicado sem aviso)
- As regras dos duelos passam a valer em todas as lutas (`fight`, `LUTA`; `DUEL` acabou): crítico ×1,5 (era ×2), golpe de abertura a metade, Destreza ×1,35 no crítico e na esquiva, até 30 rondas. A defesa que a Inteligência não fura (`luArm`, `df`) passou a depender da armadura para o nível: a regra anterior (90%) arrastava as lutas acima do nível 100. O ritmo pela vida (`duP`) continua só no Holmgang.
- Vida dos krigers (`heroStats`, `vgHp`): 70% da conta antiga mais metade da vida típica do nível. Sobe para quase todos. Fichas guardadas com `v`=16 (`VG_V`); `vgSnap` acerta as antigas e põe-lhes o nível.
- Monstros (`enemy`, `NVK`/`nvK`): força e ritmo por nível, afinados com as gravações reais para cada jogador ficar na mesma «parede» das masmorras e da Árvore. Médias de 23 jogadores nos combates em que estão agora: 39% antes, 38% depois; 78% e 80% nos mais fáceis; 13% e 11% nos mais difíceis. O crítico dos monstros tira 15% da vida (era 21%). Missões na mesma a 100%.
- Deuses do clã: acerto próprio (`CLNV`), sem `NVK`. Guerras só com fichas de antes desta versão usam as contas antigas (`ant`, `NVOFF`): os relatórios antigos não mudam. Jötunn: `TITA_R`=24 rondas, mesmo dano por ataque (±3%).
- Poder: usa as contas novas (`pwHit`=`luHit`), `PW_C` 161 para a mediana ficar igual; quem vive do dano desce até 10%, quem é equilibrado sobe até 7%.
- Sem anúncio, a pedido do Mestre: da ficha de 29-12 só saiu a frase que dizia que contra monstros ficava tudo igual. O Guia já descreve as regras novas.

## Duelos de 10 rondas e os mesmos números em todo o lado (29-12-2026, pedido do Mestre; publicado com mensagem no jogo)
- Duelo no Holmgang: até `HG_R`=10 rondas; se ninguém cair, perde quem tiver a menor percentagem de vida (o relatório mostra as duas, `fPct`). Golpe de abertura 0,75 só no duelo (`opt.ab`), para quem começa não sair prejudicado. As outras lutas ficam com 30.
- A vida do duelo já não é mudada (saiu `duP`): o ritmo vai aos golpes dos dois (`duPace`, 0,5 a 1; `duF`). Nunca aumenta os golpes. Medido com 23 krigers reais: entre fortes cerca de 8,6 rondas e crítico de 21% da vida; sem o ritmo seriam 5,5 rondas e 34%.
- Vida, dano, defesa e poder são sempre sem poções na ficha, na Taberna, nas masmorras, no ranking e no Holmgang; o que as poções dão aparece à parte, a verde (`stRows`, `myPw`, `potPlus`). A ficha deixou de mostrar «vida atual / máxima» (não há feridas).
- Aviso no Holmgang, no Guia e mensagem a todos (`hgAnun10`, `G.hgAn10`).
- Texto da proteção mais claro (`vHolm`): protegido pode desafiar na mesma e perde logo a proteção. A regra já era essa.

## Honra pelo lugar na liga e bots com honra (29-12-2026, pedido do Mestre; publicado sem aviso)
- Entre jogadores a honra depende do lugar do adversário na liga dele (`hgPlace`, `HG_PL`, `HG_PR`): 1.º +12/−6, 2.º +10/−5, 3.º +8/−4, 4.º e 5.º +6/−3, restantes +4/−2. Continua a passar de um para o outro (`hg_atacar` não mudou). Quem não ganhou honra esta semana conta como «restantes». Saíram `hgPart` e `HG_LEAD`.
- Guerreiros da aldeia (`HG_BT`): fácil +2/−1, médio +4/−2, difícil +8/−2 (o Mestre pensou em −4, mas em média perdia-se honra).
- Sem anúncio: corrigidos a página, o Guia, a ficha de 29-12 e a mensagem já entregue (`hgAnFix`, `G.hgAnX`). O cartão mostra o lugar do adversário.

## Suporte: responder, «Testar a app» e links (29-12-2026, pedido do Mestre; publicado sem aviso)
- Botão «Responder» nas respostas do suporte (`supIsRe`) e em cada pedido respondido e por resolver da lista; «Quero testar» no convite da app (`supIsTst`). Abre o Suporte já no tipo certo (`supRe`, `SUP.tp`, `SUP.re`). O pedido novo guarda em `data.re` o pedido a que responde.
- Tipo novo `app` («Testar a app para Android»): só pede o email da conta Google e confirma que está completo. Desaparece em `TST_END`. Quem vê o Suporte deve procurar também `tipo='app'`.
- Links das nossas respostas passam a tocar-se (`supLnk`, só ao mostrar; também nas mensagens antigas). Os anúncios (`k:"sup"` com outro título) ficam como estavam.
- O texto que se está a escrever já não se perde quando a página se redesenha (`suptx` em `KEEP_IN`). Os convites da equipa apareciam como «Erro no jogo»; agora «Convite».
- Teste: `simulador/suporte.js`. O `recrutas.js` passou a correr em português.
- Bênção dos erros ao Kid.Bengala56 (`erros1` em `GIFTS`, 29-12-2026, pedida pelo Mestre).

## Mais recompensas: refinados, masmorras, Árvore e Mercador (29-12-2026, pedido do Mestre; publicado sem aviso)
- Refinados ao acaso (`refGive`, `REFK`): 1 por piso de masmorra e 3 no chefe; missões A às vezes 1 (`MIS_REF`), S 1, SS 2; saques de 4 e de 8 h 1; os 3 primeiros de Valhalla 5, 3 e 2 na semana (`WK_REF`, `wkPrz`).
- Masmorras (`dgExtra`): por piso, Cinzel 30%, Pedra do Ferreiro 25%, Selo de Thor 15% (antes 6, 4 e 3,5%); o chefe dá sempre um de cada. Com o armazém cheio ficam guardados (`keepAdd`, `G.ygq`).
- Árvore: prémio de 7 em 7 (`YG_P`, `ygIsP`, `ygNextP`), antes de 10 em 10; os grandes continuam no 50 e no 100 (`ygBig`). Os combates sem prémio deixam alguns recursos normais (`dropMats` a metade). `ygSete` (uma vez, `G.yg7V`) entrega o prémio a quem estava entre o 106 e o 110.
- Mercador: sempre 3 lotes de recursos normais diferentes (antes 1 a 4); `mv4`=5 refaz os de hoje.
- Masmorras: prata e XP a triplicar nos pisos e a dobrar no chefe. Compensação (`dgComp29`, uma vez, `G.dgc29`): por cada masmorra já vencida 1 Selo, 1 Pedra do Ferreiro e 5 refinados, com mensagem só a quem recebe.
- Contrato do Rei (`kc`, `kcHit`, `kcOpen`, `vContrato`, `G.kc`): por semana, a partir do nível 6, 5 lutas em masmorras ou na Árvore, 10 duelos e 15 missões, ganhas ou perdidas; 1 arca à escolha (5 refinados e 1 Selo; 3 runas verdes; 5 Pedras do Sol).
- Masmorras, pisos normais (29-12-2026, o Mestre achou demais; publicado sem aviso): Cinzel 15%, Pedra do Ferreiro 10%, Selo de Thor 6%. O chefe continua a dar sempre um de cada.

## Masmorra nova: Bastião dos Juramentos Quebrados, a 7.ª, antes do Salão de Hel (30-12-2026, pedido do Mestre; publicada a 30-12-2026, sem anúncio)
- Índice 6 em `REGIONS`/`DGN`/`DGLORE`/`DGLV` ([90,110]), `NDG=8`, 50 pisos (`NF`). O Salão de Hel passou para o índice 7 ([110,135]) e é a última (ideia do Mestre; trocado antes de alguém ter chegado à 7.ª, confirmado nas gravações). **Os ficheiros mantêm o nome antigo** (`dIm`): Hel = `r6_*`, `b7`, `dg6`; Bastião = `r7_*`, `b8`, `dg7`. **Um inimigo diferente em cada um dos 50 pisos** (pedido do Mestre), pela ordem de `REGIONS[6].t` (`DGMON[6]` = 0..48); quase só gente, com 4 animais (mastim, touro, urso, corvos). Zonas de 10: paliçada, pátio do cerco, casernas, muralha, salão; O Escudo Inquebrável no piso 49 (mecânica `escudo`) e o chefe Styrkárr.
- Mecânica nova `perjuro` (`MECH`, `fight`): abaixo de 30% de vida bate mais e aguenta melhor. No Bastião «sobe-se» (`dgVb`).
- Força por piso em `DGF[6]` e `DGF[7]` (`dgFp`; saíram `HELOV` e `dgXtra`), afinada para o kriger típico ganhar metade das vezes ao nível: Bastião ~84 no piso 1, ~93 no 48, ~97 no 49 e ~100 no chefe; Hel ~95, ~119, ~123 e ~129 (a 6.ª acaba em ~82).
- Imagens do ChatGPT (13 grelhas 2×2 + chefe + cenário, uma de cada vez): `img/en/r7_<piso>` (1 a 49), `b8`, `img/bg/dg7`. As folhas de armas têm fundo magenta. Trazer: juntar 3 partes iguais do canvas em base64.
- Ataques novos em `btAnim`: dois machados `a2`, espada e adaga `ed`, pancada de escudo `es`, maça de ferro `mf`, machado do carrasco `mc`, montante `mt` (`img/fx/cut/maca_ferro_t, carrasco_t, montante_t, escudo_bastiao`), cutelo `ct`, ferro em brasa `fq`, marreta `mm` e machadinha atirada `ta`.
- **Salão de Hel também com um inimigo por piso** (30-12-2026, pedido do Mestre): 41 novos, pela ordem de `REGIONS[7].t`; imagens `img/en/r6_<piso>` (os 8 antigos mudaram de número), 11 grelhas no ChatGPT. Zonas com luz própria: margem do Gjöll e gelo de Niflheim (azul-esverdeado), Náströnd e estaleiro de Naglfar (verde), aldeia dos esquecidos (violeta), Éljúðnir (azul). Garm no 49, Hel no 50. `ATK_M`/`atkM`: arma própria de um inimigo com o mesmo golpe (lança de osso, fuso, escudo aos quartos, tocha azul).
- `verificar.js` testa os pisos 1, 49 e 50 do Bastião e o 1 e o 50 de Hel.
- **Capas das masmorras (30-12-2026, pedido do Mestre):** a capa passou a ser o cenário (`dgCapa`, `img/bg/capa_*.webp`, cortadas dos fundos) em todas as masmorras e na de Yule. A imagem e o nome do chefe e do próximo inimigo já não aparecem antes da luta (página, pergunta de confirmação e página de Yule), para serem sempre surpresa; ficam o piso, o nível e o poder. Masmorra nova: fazer também a capa.

## Histórias das masmorras sem o chefe (30-12-2026, pedido do Mestre; publicadas sem anúncio)
- `DGLORE`: as seis primeiras reescritas (PT/EN) para não dizerem o nome nem darem pistas do chefe final, como as capas. O nome do chefe e a história dele (`boss.s`) só aparecem na Saga depois de vencido. O nome da 1.ª masmorra («Túmulo de Ulfrik») ficou igual.

## Quem faz 0 de honra na semana desce de liga (31-12-2026, pedido do Mestre; publicado sem anúncio a 31-12)
- Quem acaba a semana com `hw` a 0 (não duelou, ou perdeu tudo o que ganhou) desce sempre uma liga, até à mais baixa, além dos que já desciam pelo lugar. Continua a ser uma liga por semana.
- Servidor: `fazer_ligas` em `supabase/ligas.sql` (coluna `sz`: quem já entrou na semana nova não conta como 0). Testado numa base local.
- Jogo: `ligCut(k,rs)` põe a linha vermelha por cima de quem está a 0 (`z0` = não é a liga mais baixa); aviso em `ligSt`; textos do Holmgang, do ranking e do Guia.

## Avisos do Jötunn e dos eventos, treino no clã, contrato mais longo e Valhalla menor (31-12-2026, pedidos do Mestre com ideias do grupo; publicado sem anúncio a 31-12, servidor incluído)
- **Avisos no telemóvel** (tipos novos `j` Jötunn e `e` Eventos, em `PUSHK`): saem do servidor para todos os que têm avisos ligados (`push_todos`). `push_jotunn` avisa às quartas e sábados às 6h de Lisboa, quando ele aparece. Eventos: uma linha em `push_evt` (id, hora, texto PT/EN) por evento; o `push_tick` lança-a à hora. A função `push` (edge) não muda.
- A 31-12 só 7 de 23 jogadores ativos tinham avisos ligados: `pushInv` manda uma mensagem, uma vez (`G.pshInv`), a quem os pode ligar e não os tem.
- **Treino amigável**: botão «Treinar» em cada membro no ranking do clã (`clTreino`, `TRB`, `TRN`, ação `cltr`). Contas do Holmgang, sem gravar nada: sem honra, prata, XP, espera, relatório nem contrato, e o outro não é avisado.
- **Contrato do Rei** a partir da semana `KC_W2`=52 (4-1-2027): 25 lutas, 50 duelos e 70 missões (`KC_N2`, `kcN`); arcas `KC_ARC2`: 10 refinados e 1 Selo; 3 runas azuis; 3 Pedras do Ferreiro e 2 Cinzéis. Sem Pedras do Sol (o Mestre quer vendê-las e já se ganham em muitos sítios). As arcas ganhas antes (`G.kc.a`) mantêm as escolhas antigas; as novas contam em `G.kc.b`.
- **Valhalla menor** com 3 ligas: 20% / 35% / 45% (`liga_contas`). Simulado com 23 krigers: 8 → 8 → 6 → 5. A linha vermelha mostra-o desde segunda-feira, por isso ninguém desce sem aviso.
- Tirados os prémios que se viam antes (pedido do Mestre): o «Se venceres: …» de cada Sombra (`vSombras`; `nyPrz` ficou sem uso) e os números no cabeçalho de cada liga em Ranking → Ligas (`rkLigas`). O prémio da semana continua no Holmgang e no Guia.
- Aplicado no Supabase a 31-12 (migrações `ligas_e_jotunn_31_12` e `push_jotunn_e_eventos`): `supabase/ligas.sql` (funções `fazer_ligas` e `liga_contas`), `supabase/tita.sql` (`tita_atacar`) e a parte de 31-12 de `supabase/push.sql`.
- **Jötunn às 6h de Lisboa** (antes à meia-noite) e só um pouco mais forte. A vida segue o melhor dano médio de cada um e a 30-12 esse dano quase duplicou: com o fator 3,3 o próximo teria ~3,57 M (o de 30-12 tinha 2,16 M). Passou a 2,7 em `tita_atacar`: ~2,9 M (2,3 a 3,5 M); os ataques grátis de quem costuma lutar somam ~2,8 M. Sem hora mínima para cair (decisão do Mestre). `titaDia` = o dia é dele; `titaDk` = já cá está (`TITA_H`, `lisHour`); os prémios (`titaTick`) usam `titaDia`, para não falharem entre a meia-noite e as 6h.
- **Menos honra por vencer o último quarto de cada liga** (`HG_LQ`, `HG_LA`, `hgFim`): +2/−1 em vez de +4/−2, pelo menos 1 kriger por liga e nunca os 3 primeiros.
- **Todas as regras novas das ligas começam só a 4-1-2027** (`LR_W`=52, `lgNova`; no servidor `w > 52`), decisão do Mestre: 0 de honra desce (primeiras descidas a 11-1), últimos valem menos, Valhalla menor.

## Relatórios de luta com cruz para apagar (31-12-2026, publicado)
- Cada luta (duelos, missões, masmorras…) tem agora a cruz para apagar, como os saques e as mensagens (`msgRow`, ação `delrep`).

## Páginas do armazém à venda (31-12-2026, ideia do RDSA; publicado)
- Os botões passam a «I», «II»… em vez de «Página I». O «+» compra mais uma página de 50 espaços, para sempre: III por 10 Pedras do Sol, IV por 20, V por 50 (`BPR`, `BPN`, `bagBuy`, ação `bagadd`). `G.bpx` = páginas compradas; `bagPages`, `bagW` (substitui o `BW`, que era fixo em 10).
- No telemóvel vê-se uma página de cada vez; no PC, duas (I II, III IV, V), agora também com botões. Arrastar um item para um botão continua a mudá-lo de página. Entrada no Guia.

## Forjar na janela da peça: FEITO MAS FORA DO JOGO (31-12-2026, decisão do Mestre)
- Só se trata disto quando as peças «protegidas» (`gf`/`rf`) desaparecerem: dava para melhorar uma peça vestida acima do nível sem a despir. Nada da forja mudou no jogo. O trabalho está nos commits `dabbbd9` e `ed19401`, desfeitos antes de publicar (quadro `FJ` na janela da peça, interruptor `FJ_EQ`, testes, e as runas não se perderem quando uma peça parte com o armazém cheio).

## 31-12-2026 — Entrada das masmorras na Aldeia (publicado)
- Ideia do Mestre: em vez da etiqueta «Cascata: masmorras», um círculo de pedra com runas a flutuar sobre nuvens no fim do fiorde, com luz de sol ou de lua por trás (recusou o rochedo a sair da água; escolheu entre três sítios). O anel sobe e desce devagar e o remoinho roda. Botão `gateHtml`, classe `.dgate`, posto por `vMapa` como o corvo; `tumulos` saiu de `HOTS`.
- `img/ui/anel_{dia,tarde,noite}.webp` (um por luz conforme `portoImg()`) e `img/ui/anel_v.webp` (remoinho), feitos com `ferramentas/anel.py` a partir de um original do ChatGPT em fundo magenta.
- Arrastar um item para o botão de uma página: conta o dedo e não o canto do item (`dropTarget`); com 5 botões estreitos caía na página ao lado.
- Ficha de novidades de 31-12 (`NOTES_V` 2026-12-31): só as páginas do armazém e um lembrete das Doze Sombras. As de 29 e 30-12 passaram para `NOTES_H`; `NOTES_N=null`.

## Guerra de clãs: clã contra clã (31-12-2026, publicado)
- Regras do Mestre: (a marcação mudou, ver «todos os sábados e domingos» mais abaixo) 2 dias: num ataca um clã, no outro o outro (quem começa é sorteado). Cada kriger escolhe 3 oponentes diferentes, à melhor de 3. Terço mais forte vale 3 pontos, o do meio 2, o mais fraco 1; quem foi vencido continua na fila para os outros. Mínimo 10 membros, máximo 30. Tamanhos diferentes: pontos por kriger. Empate: quem perdeu menos combates.
- Recusado pelo Mestre: fortaleza e o Jarl a colocar pessoas em posições.
- Enquanto não há clãs de jogadores parecidos, há 6 clãs do jogo (`guerra_bots`), com o mesmo número de krigers e a mesma força, identificados como «clã do jogo».
- Prémio igual para todos os que fizerem os 3 desafios: `GW_WIN` (6000 de prata e 2 de cada refinado), `GW_LOSE` (2500 e 1); empate paga como vitória. Entregue por `gwClaim`, uma vez por guerra (`G.gcv`); o que não couber vai para a fila (`yuleHold`).
- Servidor: `supabase/guerra.sql` (tabelas `guerra_vai`, `guerra_semanas`, `guerras`, `guerra_golpes`; `guerra_tick` de minuto a minuto). Aplicado no Supabase a 31-12-2026. Testes das regras: `ferramentas/guerra/teste_regras.py` num Postgres local com `teste_base.sql`.
- Página: `vGuerra` (separador `guerra` do Clã; os deuses ficaram em «Drakkar e deuses»), luta em `gwDuel`, desafio em `gwAtk`. Força com `hgMe` (sem poções) e luta com `duF`, como no Holmgang.
- Miniaturas em `img/gw/`: 15 retratos × 4 poses (`s` parado, `a` ataca, `h` atingido, `d` caído), cada uma com máscara `_m.png`. `gwMini` pinta escudo e roupa com as cores do drakkar do clã (`clLook`); `GWE` são as elipses dos escudos, postas por `ferramentas/guerra/poe.py`. Folhas do ChatGPT em `ferramentas/guerra/*.webp`; `prepara.py` corta-as.
## Árvore: Alfheim completo (31-12-2026, publicado sem aviso)
- Mais 80 monstros (252–331), cada um com o seu ataque: grelhas 3 a 11 de `ferramentas/arvore_fila.json`, pedidas pela Claude no browser do Mac uma de cada vez, sem fila e sem bloqueio. Metade espelhada (`arvore_espelho.json`). Midgard, Svartalfheim e Alfheim têm agora os 111 monstros próprios.
- Pedidos que resultaram melhor: poses de ataque, lâminas viradas para o inimigo e conversa nova de 3 em 3 grelhas (na mesma conversa a textura vai ficando carregada). Seguinte: Vanaheim, grelhas 12 a 24.

## Botão «Acaba já!» (31-12-2026, publicado sem aviso)
- Pedido do Mestre: «Acabar já» passou a «Acaba já!» («Finish now!» em inglês) no topo, na Taberna em missão e no botão da janela de confirmação (ação `speed`). O título da pergunta continua «Acabar já?».

## Clã: nomes e lista de desafios (31-12-2026, ideias do Mestre, publicado)
- A luta contra os deuses deixou de se chamar «guerra do clã»: agora é **Desafio do Clã** («Clan Challenge») na página, Guia, mensagens, registo e avisos do telemóvel (`push_cla` em `supabase/push.sql`). «Guerra de clãs» é só clã contra clã. No código continua `war`, `clWar`, `clwar`. Separador `drak`: «Drakkar e desafio».
- Por baixo do campo de batalha, `gwLista`: todos os membros com 3 bolinhas (✓ venceu, ✗ perdeu, vazia por fazer) e os pontos. A do adversário abre com um toque.

## Guerra de clãs: todos os sábados e domingos (31-12-2026, decisão do Mestre, publicado)
- Substitui a inscrição pelo Jarl (nunca chegou a ser publicada). O Mestre não quis que fosse o jogo a marcar guerras avulsas; escolheu a guerra semanal com sorteio pela classificação. **Ideia guardada:** quando houver 3 ou 4 clãs, um Jarl poder desafiar outro clã durante a semana, que aceita ou recusa, só pela honra.
- De segunda a sexta cada membro aceita (`gwAceita`, `guerra_aceitar`, tabela `guerra_vai`) (só o botão «Aceitar a guerra»; o Mestre não quis um «esta semana não posso»); quem já aceitou pode voltar atrás. Só entra na fila quem aceitou; quem fica de fora não é alvo nem conta para a média. Com menos de 10 aceites o clã não vai nessa semana.
- À meia-noite de sexta para sábado, `guerra_sortear`: do 1.º ao último de `guerra_tabela`, cada clã calha com um dos 3 seguintes, sem repetir o da semana anterior e sem diferenças grandes de força (.3) ou de tamanho (60%). Sem par: clã do jogo. `guerra_semanas` garante um só sorteio e um só aviso por semana (até às 9h, se o servidor falhar à meia-noite).
- Avisos (`guerra_lembrar`): segunda às 10h e sexta às 18h, só a quem ainda não disse que vai; às 9h do dia de atacar; às 9h de segunda com o resultado.
- Onde se vê: separador «Guerra de clãs» e início do clã (`gwVai`, `gwIni`), número no menu Clã (`gwBadge`), mensagem no jogo uma vez por semana (`gwAviso`, `G.gcw`).
## Árvore: Vanaheim completo (31-12-2026, publicado sem aviso)
- Mais 110 monstros (334–443), cada um com o seu ataque: grelhas 12 a 24, uma de cada vez. A última foi pedida em 2×2 (serpente do templo, senhor das cheias, e de novo o capitão e o barqueiro, que tinham saído com chapéus asiáticos). Pedir sempre «Iron Age Scandinavian» e casas «turf-roofed Norse», senão o pântano puxa para a Ásia.
- `ferramentas/arvore_grelhas.py pasta de ate [n=grelha,casa,lado]` corta as grelhas e junta a `arvore.json`; depois `arvore_ordem.espelhar` e `arvore.py juntar`. Seguinte: Jötunheim, grelhas 25 em diante.

## Anúncio da guerra de clãs (31-12-2026, publicado)
- Ficha `NOTES_V` 2026-12-31b, com 6 pontos, e 4 perguntas no Guia. A ficha da manhã (armazém) passou para `NOTES_31`, em `NOTES_H`.
- Botão de quem já aceitou a guerra: «Cancelar» em vez de «Afinal não posso ir» (pedido do Mestre; publicado).

## Árvore: Jötunheim completo (31-12-2026, publicado sem aviso)
- Mais 110 monstros (445–554), cada um com o seu ataque: grelhas 25 a 37, uma de cada vez; a última em 2×2 (553, 554 e, refeitos, 464 e 487). Gigantes pintados ao pé de pinheiros e casas para se ver o tamanho; fundos e tempo variados. Seguinte: Niflheim, a partir do 556.

## Doze Sombras: arca final e tentar de novo (31-12-2026, pedido do Mestre; publicado sem aviso)
- Quem vence dezembro recebe também a arca do Ano Novo (`nyArcaRw`, uma vez, `G.ny26.arca`): 10 Pedras do Sol, 1 Selo de Thor, 1 Pedra do Ferreiro e 5 refinados. Quem já tinha acabado recebe-a nas Mensagens (`nyArca`).
- Depois de perder, «Tentar de novo» salta a espera por `NY_RT`=2 Pedras do Sol, as vezes que quiser (`nyRetry`, `nyLost`, `G.ny26.l`). Depois de vencer espera-se sempre os 30 minutos.
## Página velha: o escudo do HURGAN (30-12-2026, visto pelo Hugo e pelo Mestre; publicado a 31-12 sem aviso)
- O telemóvel dele abriu um separador com a versão de 23-12 (letra antiga), anterior ao Escudo de Eikþyrnir: aparecia como «Escudo de tília reforçado», bloqueado até ao nível 71. A gravação estava certa; com a página nova voltou ao normal. Reproduzido com o `index.html` dessa data.
- A versão confirma-se logo que o jogo volta ao ecrã (`verWake`), e não só de 5 em 5 minutos; se houver outra, o jogo fica tapado até atualizar (`verGo`, até 3 tentativas por versão; depois deixa jogar). Sem rede, tenta de novo daqui a 30 s.
- A gravação leva a versão que a fez (`G.bv`, `verOld`): uma página mais velha não a usa nem grava por cima. Peça com `u` desconhecido nunca é bloqueada nem trocada (`evItem`).
- Só protege separadores abertos a partir desta versão; os que já estavam abertos com uma versão velha têm de ser fechados.

## Fusão de runas: nada se perde e fica registada (31-12-2026, pergunta do Toscany; publicado sem aviso)
- Com o armazém cheio, a runa nova de uma fusão que resulta fica guardada (`yuleHold`, `G.ygq`); antes perdia-se se sobrassem runas da pilha usada.
- Cada fusão, certa ou falhada, fica numa mensagem por dia, já lida (`fuseLog`, `m.fus`).

## Árvore: o que vem depois do combate 999 (31-12-2026)
- Pedido do Mestre. Não se fala disto no Guia nem em anúncios. `YG_Z`, `YG_T` (último combate), `ygZ`, `ygW`, `ygLen`, `ygGd`; dados em `YGZ` (guardados baralhados de propósito); imagens `img/ygg/z/<n>.webp` e `bg10.webp`; níveis em `ygLvl` e força em `ygMult`.
- Efeitos dos ataques na cor de cada inimigo: `vgOf`, `VGC` (cores), `vgCharge` (antes do golpe), `vgHit` (no golpe), `vgBolt`/`vgSvg` (raios), `vgFlames` (fogo). Estilos novos em `btAnim`: `s2` (duas espadas) e `sv` (chuva de lâminas). Espada `valhalla_ouro_t`.
- 31-12-2026, mais tarde (Mestre): passou a ter 21 combates (`YG_Z`), prémios no 7, 14 e 21; cada um leva o número da imagem no fim da linha de `YGZ.d` (há números saltados de propósito).
- Prémios em `ygPrize` (ramo `ygZ`); `UNIQ.topo_arma` nunca sai ao acaso nem vai ao mercado negro.
- Selo novo: `{t:"seal",k:"y"}`, texto em `YGZ.s`. Regras em `failP` e `doForge`. `useYs`, `sealSet`, `sealNext` (o toque na casa da forja passa ao seguinte), `seN`/`seD` (nome e texto), `noSell`. Só aparece na forja a quem o tem.
- `verificar.js`: o teste da fusão tira a missão a decorrer (às vezes acabava a meio e dava uma runa a mais).

## Raridade do que cai acompanha o nível do kriger (01-01-2027, pedido do Mestre; publicado sem aviso)
- Do nível 21 ao 35, metade das comuns; do 36 ao 70, sem comuns; do 71 em diante, sem comuns nem boas. Missões: `misW` (`GQW`, `GQW36`, `GQW71`), com lendárias a partir do 36; Jötunn: `TTW`; saques, pisos das masmorras e Mercador: `qW`. Faixa em `qBand`.
- A partir do 71: lendária nos pisos das masmorras 20% (antes 10/15%) e mítica nas missões a dobrar (`mythP`).
- `lootItem` passou a fazer lendárias a sério (`mkLegend`); antes a do Jötunn saía épica por causa do `QMAX`.
- SS, chefes, Árvore e clã iguais. Preços de venda iguais: o Mestre quer mais prata nos níveis altos, para os atributos.
- `verificar.js`: teste «raridade do que cai»; o teste das Doze Sombras recolhe primeiro o saque pendente (a Pedra do Sol do saque de 8 h baralhava a conta).

## Teto no preço dos atributos (01-01-2027, pedido do Mestre; publicado sem aviso)
- `TR_MAX`=10 000 de prata: `trPt` sobe como antes até ao ponto 214 de cada atributo; do 215 em diante é sempre igual, sem limite de pontos. Ninguém tinha pago acima disto (máximo: 153 pontos). Textos da janela do atributo e do Guia dizem o máximo.
- Medido de 26-12 a 01-01: os krigers do 52 para cima gastam 18 a 45 mil de prata por dia em atributos. Rever se os pontos por dia crescerem demais.

## Chaves das masmorras e da Árvore (01-01-2027, pedido do Mestre; publicado sem aviso)
- A masmorra seguinte e o mundo seguinte da Árvore têm cadeado: é preciso o chefe/Guardião vencido e a chave certa no armazém (`keyUse`, que a gasta). Porta aberta nunca volta a fechar (`G.kyo.d`, `G.kyo.y`). 15 chaves em `KEYS` (`d1`–`d7`, `y1`–`y8`), item `{t:"key",k}`, imagens `img/it/key_*.webp` (4 grelhas 2×2 no ChatGPT, corte `ferramentas/chaves.py`, originais em `ferramentas/chaves/`).
- Só sai a chave da porta seguinte (`keyNext`) e só a quem não a tem, no armazém ou na fila (`keyHas`). `keyDrop`: missões `KEY_PM`; pisos, Árvore, saque de 8 h e arca do Jötunn `KEY_PD`; garantida ao fim de `KEY_MAX` atividades (`G.kyo.nd`/`ny`; não se diz aos jogadores). Duelos não dão.
- Ocupa 1 espaço; com o armazém cheio fica em `G.ygq`. Só se vende no mercado negro (`noSell`, `mkOk`), e depois volta a poder sair.
- `keyStart` (uma vez): o que estava aberto fica aberto, e quem já ia a meio da masmorra ou do mundo recebe a chave seguinte.
- Servidor: `supabase/mercado_chaves.sql` aplicado a 01-01-2027 (aceita o tipo `key`). O combate depois do 999 não tem chave.

## Animação nova a abrir o cadeado (01-01-2027, pedido do Mestre; publicado sem aviso)
- A primeira (chave com fundo escuro, cadeado de uma peça) não agradou. Agora é em ecrã inteiro: portões com correntes, a chave entra por baixo do cadeado e roda, os olhos do lobo acendem, o arco salta, tudo cai e os portões abrem-se para a masmorra ou o mundo. `keyAnim(k)`, CSS `#kporta`/`.kp*`, sons `k_in`, `k_roda`, `k_abre`, `k_cai`, `k_porta` em `sfx`. Cerca de 5,5 s; um toque salta para o fim; com «reduzir movimento» aparece só o fim.
- Peças em `img/porta/` (`corpo`, `arco`, `corrente`, `pe`, `pd`, `k_<chave>`), originais em `ferramentas/chaves/` e corte em `ferramentas/porta.py`. Só arranca com as imagens carregadas.

## Nível das peças que caem: intervalo mais apertado (01-01-2027, pedido do Mestre; publicado sem aviso)
- `dropR()`: 5 níveis abaixo a 5 acima do kriger; a partir do nível 100, 4 e 4; a partir do 200, 2 e 2 (antes `DROP_DN`=10 e `DROP_UP`=5 em todos). Usado em `dropL` e no `tierCap`. Continua a não passar o nível do sítio. As peças que já existem e as garantidas ao nível do kriger (chefes, SS, Árvore) não mudam.

## O Drakkar do Rei (1-1-2027, ideia do Mestre para o Up Helly Aa; publicado a 1-1-2027, abre sozinho)
- Nada se vê antes de 20-1 às 18h. Servidor aplicado no Supabase (`supabase/drakkar.sql`): `drakkar_doar`, política `drakkar_ler` e dois avisos em `push_evt` (22-1 às 6h e 26-1 às 21h). **Quem publicar uma ficha de novidades entre 20 e 27-1:** passar antes a de `NOTES_N` para `NOTES_H`.
- História (o Mestre, 1-1-2027): os deuses andam descontentes, os saques têm sido pequenos e os krigers têm tido pouca sorte; o drakkar arde como oferenda.
- Datas: caixa e ficha de novidades a 20-1 às 18h (`DK_SHOW`, `NOTES_N`, que agora aceita `e` = hora em que passa só para o histórico); doações de 22-1 às 6h a 26-1 às 21h (`DK_START`, `DK_END`); a fogueira vê-se até ao fim de 27-1 (`DK_OFF`).
- Carvalho do Rei por missão ganha (`DKW`): D 1, C 2, B 4, A 6, S 8, SS 10, igual em todos os níveis. Conta a hora em que a missão acaba. Não ocupa o armazém (`G.dk27`: `e` juntado, `d` doado, `c` prendas, `x` fecho). O que ficar por entregar vira madeira normal, 1 por 1.
- Servidor: envia-se o total juntado, não a diferença, por isso um pedido repetido não conta duas vezes; há um teto contra batota. As fases pedem 170 por kriger ativo nos últimos 7 dias (44/28/16/12%), fixas quando o primeiro abre o estaleiro; com 25 krigers são 4250. Simulado com o SQL verdadeiro (PGlite), 25 krigers e 5 dias: com 130 o barco ficava pronto no domingo de manhã e a fogueira dava sempre o prémio máximo. O teto contra batota é largo (o servidor confia no total que o jogo envia, como no Jötunn). Se o barco não ficar pronto, a fogueira acende-se na mesma e o texto diz que os homens do Rei o acabaram.
- Prendas das fases, a quem doou nessa fase (`dkGift`): casco 30 madeira + 1 Pedra do Sol; mastros 30 madeira + 2 refinados; convés 30 madeira + 1 cinzel; escudos 40 madeira + 1 Pedra do Sol + 1 Pedra do Ferreiro.
- **Mínimo de 50 de carvalho** (`DK_MIN`, decisão do Mestre) para receber a fogueira e o prémio da classificação; as prendas das fases não têm mínimo.
- Fogueira (`dkFire`): 30 madeira + 1 Pedra do Sol; com o barco pronto, 50 madeira + 2 Pedras + 1 Selo de Thor; com mais 30% de lenha, também uma peça épica ou melhor; com mais 60%, também 2 refinados + 1 Pedra do Ferreiro.
- Classificação (`dkRank`, `DKR`; empate: quem lá chegou primeiro): 1.º 15 Pedras do Sol, 300 madeira, 3 Selos, peça lendária e o título «Construtor do Drakkar do Rei 2027»; 2.º 10, 200, 2 Selos, lendária; 3.º 7, 150, 1 Selo, lendária; 4.º a 10.º 4 Pedras, 100 madeira, 1 Pedra do Ferreiro; os outros 2 Pedras, 50 madeira. A raridade respeita o nível (`tierCap`). Armazém cheio: fila `G.ygq`. Os valores não se mostram aos jogadores.
- Página `vEstaleiro` (TAB `estaleiro`). Segunda versão a 1-1-2027, a pedido do Mestre: barco muito maior (três mastros), lenha natural, três carpinteiros e chamas a mexer. Cenas `img/dk/0..4.webp` (fases acabadas) e `fogo.webp`, do ChatGPT, cada uma por edição da anterior (o barco fica no mesmo sítio). Deste ângulo o convés não se vê: nessa fase fecha-se o topo do casco.
- Cena viva num só canvas (`dkPaint`, `DKV`, que se guarda entre renders): carpinteiros `c1` machado, `c2` maço, `c3` serrote (4 quadros lado a lado; tempos em `DKC`), lenha `lenha.webp` (4 tamanhos; lugares em `DKP`, `DKQ` de carvalho por monte, depois engrossam todos), lascas e neve. Fogueira: `fogo_b` é o barco parado e `fogo_c` só as chamas, que sobem num shader WebGL (`dkGl`, `DKFS`). Sem WebGL ou com «reduzir movimento» fica a pintura parada.
- Ferramentas: `ferramentas/folha.py` (recorta folhas de animação com fundo verde) e `ferramentas/fogueira.py` (separa as chamas do barco).
- `verificar.js` testa o carvalho, a entrega, as prendas, o fecho, os lugares e a página em todas as fases, com e sem espaço no armazém. Passou com 24 gravações reais.

## Colar lendário para o Bejnardo (01-01-2027, pedido do Mestre; publicado sem aviso)
- `GIFTS` → `colar1` (`colarBej`): Presa de Fenrir lendária de nível 61, +1, Força 31, Vigor 34, Inteligência 29 (valores normais de uma lendária deste nível). Com o armazém cheio fica em `G.ygq`.

## Mercado negro: preço mínimo e limite por par (01-01-2027, pedido do Mestre; publicado a 01-01-2027 com a ficha `NOTES_V="2027-01-01"`)
- Porquê: três contas passaram 379 lotes quase de graça (1 de prata) ao mesmo comprador em 5 dias.
- `mkMin(it)` = mínimo por unidade, mostrado ao vender (`mkMinTxt`). Sem preço máximo (decisão do Mestre). Equipamento: o valor do Mercador até épico, 2 vezes lendário, 3 vezes mítico (`MKB_Q`); cinzel 850; Pedra do Ferreiro e Selo 1 500; chave 2 000; runas 15·3^(nível−1); recursos o valor do Mercador.
- Servidor: `supabase/mercado_minimo.sql` (`mk_minimo`, `mk_vender`, `mk_comprar`) recusa abaixo do mínimo (`preco_min`) e mais de 10 negócios em 24 h entre as mesmas duas contas, nos dois sentidos (`par`). Aplicado no Supabase a 01-01-2027 (migração `mercado_minimo`). Mudar sempre nos dois sítios. Os anúncios que já existem ficam até acabarem.
- `GIFTS` `pedras1`: o Ellonson devolve ao Joca 10 Pedras do Ferreiro compradas sem querer por 1 de prata (`pedrasDa`, `pedrasRec`).

## Aviso «O olho que tudo vê» (01-01-2027, pedido do Mestre; publicado a 01-01-2027, ficha `NOTES_V="2027-01-01"`)
- Recado com humor sobre as vendas quase de graça, sem nomes e sem castigos. `NOTES.av` = {ti,im,alt,p,fim}: imagem, texto corrido, as regras em linhas e só no fim o botão «Li tudo». Com `NOTES.av`, `modal(html,xa,lock)` não tem ✕ nem fecha ao carregar fora. Uma ficha normal (sem `av`) fica como antes. `noteBody` desenha as duas, também no Guia. A ficha anterior é `NOTES_31B`.
- Imagem `img/ui/odin_olho.webp` (1200×800), feita no ChatGPT com o Odin do Desafio do Clã (`img/cl/g15`) como referência. O clarão do olho e o foco até à moeda são postos por `ferramentas/olho_odin.py` (original em `ferramentas/originais/odin_olho.jpg`).

## Guerra de clãs: força fechada no início (1-1-2027, pedido do Mestre)
- Quem ataca luta com a ficha que o servidor guardou no sorteio (`gwFoe(v.eu)` em `gwAtk`), como quem defende. Antes usava a força do momento (`hgMe`): dava vantagem a quem atacava no domingo e permitia despir o equipamento antes da meia-noite para valer menos pontos. Explicado nas regras, no Guia e ao aceitar.

## Leis de Hrafnvik e sanções (01-01-2027, pedido do Mestre; publicado a 01-01-2027 sem aviso)
- Guia → «Leis» (`leisHtml`, `LEIS`, `SANC`, `FAQOPEN=-2`): seis regras simples, as quatro sanções e a ligação para os Termos.
- `registo.html` (PT e EN): pontos 2 (pessoas da mesma casa), 3 (outras contas para favorecer um kriger, prémios de recomendação) e 5 (aviso; 7 dias sem mercado negro e retirada do que se ganhou; conta suspensa até 30 dias; encerramento; casos graves à primeira; nada automático; 14 dias para contestar). Privacidade: endereço IP e tipo de navegador. Saiu a plataforma europeia de litígios, que fechou em 2025.
- **Falta o aviso no jogo**: o Mestre só o quer depois de a aplicação ser aceite na Google Play. Está guardado em `ferramentas/aviso_leis.js`. Até lá, as mudanças dos pontos 2, 3 e 5 não se aplicam (é o que diz o texto); «uma conta por pessoa» e a proibição de bots já valiam antes.
- Servidor: `supabase/mercado_castigos.sql` (aplicado a 01-01-2027, migração `mercado_castigos`): tabela `castigos` (sem grants, de propósito) e `mk_castigar(uid, dias, motivo)`, que só se corre no painel; `mk_vender`/`mk_comprar` recusam (`castigo DD/MM`, texto em `mkErr`) e os anúncios do castigado acabam e voltam ao dono. 0 dias levanta o castigo.
- `NOTES.av.im` passou a ser opcional e `av.ic` é o símbolo do título.

## Nomes repetidos e krigers copiados entre contas (01-01-2027, pedido do Mestre; publicado a 01-01-2027 sem aviso)
- Causa: entrar com uma conta nova num aparelho que já tinha um kriger copiava-o para a conta nova (três «Papa selos», com a mesma hora de criação). Agora a gravação tem dono (`G.own`) e a de outra conta é posta de lado (`alheia`, em `cloud()`; cópia em `LS+"-outro"`).
- Servidor: `supabase/nomes.sql` (migração `nomes`, 01-01-2027): tabela `nomes`, gatilho `docs_nome` no ranking (`nome_ocupado`), `nome_livre(p)`. Acentos, maiúsculas, espaços e sinais não contam. O nome fica com a conta mais antiga; os krigers da aldeia (`BOTS`) estão reservados: **bot novo, acrescentar também em `nomes`**.
- Jogo: `nameForce` (janela que só sai com um nome novo, grátis), `NMDUP`, ação `rnforce`; `nameTaken` pergunta também ao servidor.

## Uma conta por rede e contas bloqueadas (01-01-2027, pedido do Mestre; publicado a 01-01-2027 sem aviso)
- Bloqueadas a 01-01-2027 (`auth.users.banned_until`, nada apagado): Papa_selos1, Papa_cinzeis e Papacinzeis2. Desbloquear: pôr `banned_until` a nulo. Ao entrar, `sb.js` explica porquê.
- `supabase/registo_rede.sql` (migração `registo_rede`, 01-01-2027): `registo_rede` corre antes de criar cada conta e recusa (`rede_ocupada`) se já houver conta nessa rede nos últimos 30 dias. **O Mestre tem de a ligar no painel** (Authentication → Hooks → Before User Created). Pessoa da mesma casa: `select public.rede_libertar('email')`. Só se guarda o IP cifrado. Se a função falhar, deixa criar a conta.
- Textos em `registo.html` (erro, ponto 2, Privacidade) e nas Leis.

## Lingote de prata (01-01-2027, pedido do Mestre; publicado a 01-01-2027 com a ficha «A bênção do trovão»)
- Para juntar muita prata num só item, a pensar em preços altos no mercado negro. Item `{t:"ling",k:"p"}`, imagem `img/it/ling_p.webp`, `LING`, `LING_V` (10 000) e `LING_F` (100, o trabalho do ferreiro).
- Oficina: `lingBox`, `lingAsk`, `lingMake`. Troca por prata sem comissão (decisão do Mestre), no Mercador e na janela do lingote: `lingBtns`, `lingTrade`.
- O lingote não se vende no mercado negro (`mkOk`), mas serve para pagar. Melhorar peças com lingotes: o Mestre não quer pensar nisso para já.
- Mesa de criação (01-01-2027, pedido do Mestre; publicado a 01-01-2027 com a ficha «A bênção do trovão»): separador novo no ferreiro (`FSUB="mesa"`, `mesaBox`, `mesaAsk`, `mesaMake`, `mesaCost`, `mesaKeys`). O jogador escolhe uma das lendárias; sai ao nível dele, a +0, bónus ao acaso, nunca falha. Custo: `MESA_R` (10, decisão do Mestre) do refinado da peça (`RSLOT`), mais `MESA_A` (50) de âmbar no colar, anel e pulseira, mais 1 lingote. Nível 36. Sem limite por dia (decisão do Mestre). Os míticos ficam de fora.
- Decidido: no mercado negro, um preço em lingotes só se paga com lingotes feitos.
- Peças novas: `lobo_pulseira` (sai como as outras lendárias) e a espada `uivo` «Uivo de Fenrir» (`any:1,ms:1`: só na mesa; os sorteios `nextLegend`, `shop` e `solShop` passaram a excluir `any`). Ao todo 23 na mesa; as 10 de eventos (`ev`) ficam de fora.
- Golpe do Uivo de Fenrir (`uiv` em `btAnim`, CSS `.uiv/.buiv`): rasto de brasa, corte vermelho e, no crítico, três garras de lobo; vale também para o adversário nos duelos. Som por arma única em `WSU` (antes todas soavam a machado, até a lança de Jörmungandr e as espadas).
- Mercado negro por lingotes: coluna `preco_ling`, `mk_vender_ling` e `mk_comprar_ling` em `supabase/mercado_lingotes.sql` (aplicado a 01-01-2027, migração `mercado_lingotes`). `preco_prata` guarda o valor em prata: o mínimo e a ordem por preço não mudam, e um jogo antigo ainda aberto não consegue comprar nem perde nada. No jogo: `mkCur`, `mkCanPay`, `lingTxt`, `lingGive` (o que não cabe vai para `G.ygq`), `G.mkPend.l`.
- Anúncio «A bênção do trovão» (`NOTES`, `NOTES_V="2027-01-02"`, imagem `img/ui/thor_forja.webp`): Thor abençoa a bigorna do Hallgrim. «O olho que tudo vê» passou para `NOTES_01`/`NOTES_H`. Guia: «Lingotes de prata?» e «A mesa de criação?».
- Testes: `simulador/mercado_ling.js`. O `mercado.js` (mudança para só prata, 1-1) já falha desde antes, por causa da data; os itens verdadeiros voltaram todos.

## Olho do Abismo do Ellonson (01-01-2027, pedido do Mestre; publicado sem aviso)
- `GIFTS` → `colar59` (`olhoBack`): nível 59, +0. Partiu na primeira forja (sabe-se pelo marfim gasto: 10 na mesa e 1 na forja); os bónus não ficaram gravados e saíram de novo.

## A hora do jogo é a do servidor (01-01-2027, pedido do Mestre; publicado a 01-01-2027 sem aviso)
- `now()` usava o relógio do aparelho: adiantá-lo acabava missões mais cedo. Agora `horaSync` pergunta a hora ao servidor (`supabase/hora.sql`, migração `hora`) e conta pelo cronómetro do browser. Repete de 5 em 5 minutos e quando o relógio salta (`horaTick`).
- `TOK` falso = hora por acertar: `tick` e `giftTick` param e as ações que não são passivas dizem «A acertar a hora com o servidor…». Sem rede, só recomeça quando ela voltar.
- `horaFix` corrige atividades marcadas no futuro; `ptOk`: uma gravação do futuro não ganha às outras em `wins`. **Nunca usar `Date.now()` para regras do jogo, só `now()`.**

## Vigia diária e recomendações na mesma rede (01-01-2027, pedido do Mestre)
- `supabase/vigia.sql` (migração `vigia`, já ativa): `select public.vigia();` aponta contas na mesma rede, 8 ou mais negócios em 24 h entre os mesmos, vendas muito caras, atributos ou itens impossíveis e saltos de um dia para o outro. Cada caso só aparece uma vez (`vigia_visto`); nunca castiga nem mostra IP. Uma tarefa agendada da Claude corre-a todos os dias. Item de tipo novo no mercado: pôr em `mk_minimo`.
- Recomendações (publicado a 01-01-2027 sem aviso): `refTick` trata `ref_rede` (`G.refNo`, uma mensagem) e `supabase/refs_rede.sql` (migração `refs_rede`) recusa o prémio entre contas da mesma rede ou com uma delas bloqueada.
- Código do navegador: posto de lado no ramo local `codigo-navegador` (dúvida sobre pedir autorização ao jogador).

## Número de ataques no Jötunn (2-1-2027, pedido do Mestre)
- `titaLst`: a lista final (10 primeiros, com ataques, e a linha do próprio se ficou abaixo) vai também nas mensagens «A arca do Jötunn» e «Bergrisi resistiu».
- `vTita`: por baixo de cada nome em «Mais dano», e ao lado de «O teu dano hoje», aparece o número de ataques (`titaN`; campo `n` de `dmg` em `tita/<dia>`, que o servidor já guardava).

## Eremita de Runas refeito (02-01-2027, pedido do Mestre; publicado a 02-01-2027 com a ficha «O segredo das Nornas»)
- Queixas: a página mexia a cada ação, quem começa não conhece as runas, acertar e falhar soavam igual (o som tocava antes do resultado) e a mensagem passava despercebida. Regras iguais: 3 runas → 1 do nível seguinte; falhar custa 1 runa e a prata (`fuseChance`, `fuseCost`, `doFuse` com as mesmas contas).
- `vEremita` com 3 separadores (`ESUB`): Fundir (`erMesa`, `erInfo`, `erGrid`), Comprar (`erLoja`), Conhecer as runas (`erGuia`). Tamanhos fixos: nada salta. Grelha 6 × 5 com todas as runas; dourado = já dá para fundir. Ações `rpk`, `esub`, `rgo` (da janela da runa direto para a mesa). Sem janela de confirmação. Ao repetir, a mesma runa fica na mesa («Fundir outra vez»); segundo toque antes de 1,5 s não conta.
- Mesa `img/ui/rmesa.webp`, covas em `RSP`/`RSC` (% da imagem). Animação em CSS a partir de `RRES.t` (`--e`): se a página se redesenhar a meio, continua onde ia. Sons `rune_go`, `rune_ok`, `rune_ko`; vibra ao falhar.
- `renderIn` guarda o deslize do cartão no PC (`RCK`), também no Ferreiro.
- Anúncio «O segredo das Nornas» (`img/ui/nornas.webp`, `NOTES_V="2027-01-02b"`). Testes: `simulador/eremita.js`.

## Conta Papa_cinzeis desbloqueada (02-01-2027, pedido do Mestre)
- Desbloqueada (é de outra pessoa). Como «Papa selos» pertence a outra conta, o jogo obriga-o a mudar de nome ao entrar. Papa_selos1 e Papacinzeis2 continuam bloqueadas.
- A recomendação dele vale mesmo na mesma rede: tabela `refs_livre` (migração `refs_livre`, em `supabase/refs_rede.sql`).

## Nomes proibidos (02-01-2027, pedido do Mestre; publicado a 02-01-2027 sem aviso)
- `supabase/nomes_proibidos.sql` (migração `nomes_proibidos`): `nome_motivo(p)` recusa nomes de equipa, personagens do jogo, insultos, ódio, sexo, droga, contactos e nomes sem letras, para krigers (`docs_nome`) e clãs (`docs_nome_cla`, nome e abreviatura). Apanha números a fazer de letras, sinais pelo meio e letras repetidas. **A lista só está na tabela `nomes_proibidos`**, nunca aqui (repositório público). Testar: `select public.nome_motivo('…')`. Nomes de deuses nórdicos (só esses: «Zeus» pode, disse o Mestre; o nome inteiro; «Filho de Odin» pode): proibidos para krigers, livres para clãs, grupo `deuses`, erro `nome_deus`.
- Jogo: `nome_estado` («livre», «ocupado», «proibido», «deus») em `nameTaken`; `nameNo`, `clNameOk`. Quem já tem um nome proibido é obrigado a mudar ao entrar (`nameForce`, `NMDUP="proibido"`), de graça. Nunca se diz que palavra foi.
- Enquanto não mudam, ficam escondidos do ranking e do Holmgang: `nomes_rever()` põe `hid` na ficha do ranking e `rankLoad` não os mostra. A ficha continua lá para as ligas, a honra e os prémios; ao mudar de nome o jogo grava-a sem `hid`. Correr `nomes_rever()` depois de mexer na lista.

## Loja e itens de forja fora do mercado negro (02-01-2027, pedido do Mestre; publicado a 02-01-2027, anúncio à parte)
- Página própria `vLoja` (aba `loja`, no Porto com Ketil `tesoureiro`, e ao tocar nas Pedras do Sol do cabeçalho). A Banca do Sol saiu do Mercador. Abre no nível do Mercador.
- Sempre à venda (`LJ`): Pedra do Ferreiro 5, Selo de Thor 5, Cinzel 3 Pedras do Sol, até `LJ_DIA`=5 de cada por dia (`G.lj`, `ljLeft`, `ljBuy`; «Outras peças» não devolve o limite). Armazém cheio: só cobra o que entrou.
- Peças (`solShop`, `s.lv`=2): só épica para cima, duas épicas por dia e a mesma hipótese de lendária e mítica. As poções por Pedras do Sol acabaram (ficam as da prata). Os lotes raros por prata do Mercador ficam iguais.
- Mercado negro: Pedras do Ferreiro, Selos de Thor e Cinzéis já não se vendem a outros krigers (`mkOk` e `supabase/mercado_sem_forja.sql`, aplicado a 02-01-2027).
- Os pacotes em euros continuam só no ramo `loja`; quando abrirem, entram nesta página. Testes no `verificar.js`.
- Anúncio «O cofre de Ketil» (`img/ui/loja_ketil.webp`, `NOTES_V="2027-01-02c"`), publicado a 02-01-2027. Em `noteRows`, o ícone pode ser o caminho de uma imagem.

## Relógio adiantado ao abrir o jogo (02-01-2027, erro achado pelo Bernardo; publicado a 02-01-2027 sem aviso)
- Com o aparelho adiantado, fechar e abrir o jogo acabava a missão e enchia a energia: `boot` desenhava (`render` → `tick`, `energy`) com `TOK` verdadeiro e o relógio do aparelho, antes do `horaSync`. Já vinha de trás; a correção de 01-01 só tratava o jogo aberto.
- No site (`TSV`), `TOK` começa falso e `now()` fica em `G.t` (última gravação) até o servidor responder. Um erro do servidor ou a falta de sessão já não devolvem a hora do aparelho; `horaTick` tenta de 3 em 3 s. `horaFix` acerta também `enT` e relatórios e mensagens do futuro.
- Teste: `simulador/hora.js` (10 situações, com e sem rede). Correr sempre que se mexer no arranque ou na hora.
- Bênção a triplicar para o Bejnardo (`relogio1` em `GIFTS`, `bugBless(3,título,texto)`), com a mensagem «O relógio partido» (pedido do Mestre).

## Lista final do Jötunn com todos os nomes (02-01-2027, pedido do Mestre; publicado a 02-01-2027 sem aviso)
- `titaLst`: nas mensagens vão até 20 nomes (antes 10) e, se houver mais, «+ N krigers». Quem ficou abaixo do 20.º continua a ver a sua linha.
