-- Guerra entre clãs (31-12-2026, pedido do Mestre).
-- Todas as semanas, ao sábado e ao domingo. De segunda a sexta cada membro diz se vai (guerra_vai); no sábado às 0h de Lisboa sorteiam-se os
-- adversários entre clãs próximos na classificação. Quem não tiver par defronta um clã do jogo. Com menos de 10 aceites o clã não vai nessa semana.
-- Num dia ataca um clã, no outro o outro (sorteado). Cada kriger tem 3 desafios, contra oponentes diferentes, à melhor de 3.
-- O terço mais forte da fila vale 3 pontos, o do meio 2, o mais fraco 1. Com tamanhos diferentes conta a média por kriger.
-- Os clãs do jogo têm tantos krigers como o adversário, com a mesma força, e atacam sozinhos ao longo do dia (guerra_tick).

create table if not exists public.guerra_bots(id text primary key, nm text not null, tag text not null, look jsonb not null, hab numeric not null default .5);
insert into public.guerra_bots values
 ('bot:lobos','Lobos de Skaði','SKDI','{"h1":"pastel","h2":"cru","hp":"quartos","s1":"pastel","s2":"cru","sc":"ocre","sp":"lisa","sy":"lobo"}',.55),
 ('bot:corvos','Corvos de Mímir','MIMR','{"h1":"musgo","h2":"ocre","hp":"cruz","s1":"musgo","s2":"ocre","sc":"cru","sp":"losangos","sy":"corvo"}',.65),
 ('bot:javalis','Javalis de Freyr','FREY','{"h1":"ruiva","h2":"preto","hp":"espiral","s1":"ruiva","s2":"preto","sc":"cru","sp":"xadrez","sy":"javali"}',.45),
 ('bot:serpentes','Serpentes de Lyngvi','LYNG','{"h1":"musgo","h2":"preto","hp":"espiral","s1":"preto","s2":"musgo","sc":"cru","sp":"riscas","sy":"serpente"}',.75),
 ('bot:martelos','Martelos de Þrúðr','THRU','{"h1":"ocre","h2":"noz","hp":"cruz","s1":"ocre","s2":"noz","sc":"preto","sp":"riscas","sy":"martelo"}',.6),
 ('bot:machados','Machados de Hedeby','HEDE','{"h1":"cru","h2":"ruiva","hp":"metades","s1":"cru","s2":"ruiva","sc":"preto","sp":"xadrez","sy":"machados"}',.5)
on conflict(id) do update set nm=excluded.nm,tag=excluded.tag,look=excluded.look,hab=excluded.hab;

create table if not exists public.guerra_vai(cla text not null, uid text not null, sab timestamptz not null, t timestamptz not null default now(), primary key(cla,sab,uid));
create table if not exists public.guerra_semanas(sab timestamptz primary key, seg timestamptz, sex timestamptz, feita timestamptz); -- avisos de segunda e de sexta, e o sorteio
create table if not exists public.guerras(
  id bigserial primary key, a text not null, b text not null, ia jsonb not null, ib jsonb not null, fa jsonb not null, fb jsonb not null,
  na int not null, nb int not null, pri char(1) not null check (pri in ('a','b')),
  ini timestamptz not null, meio timestamptz not null, fim timestamptz not null, res jsonb, t timestamptz not null default now());
create index if not exists guerras_a on public.guerras(a, fim desc);
create index if not exists guerras_b on public.guerras(b, fim desc);
create index if not exists guerras_abertas on public.guerras(fim) where res is null;
create table if not exists public.guerra_golpes(
  id bigserial primary key, guerra bigint not null references public.guerras(id) on delete cascade, lado char(1) not null check (lado in ('a','b')),
  atk text not null, alvo text not null, ganhou boolean not null, v int not null, perd int not null, r jsonb not null, t timestamptz not null default now(),
  unique(guerra, lado, atk, alvo));

alter table public.guerra_bots enable row level security;
alter table public.guerra_semanas enable row level security;
alter table public.guerra_vai enable row level security;
alter table public.guerras enable row level security;
alter table public.guerra_golpes enable row level security;
revoke all on public.guerra_bots, public.guerra_semanas, public.guerra_vai, public.guerras, public.guerra_golpes from public, anon, authenticated;
grant select, insert, update, delete on public.guerra_bots, public.guerra_semanas, public.guerra_vai, public.guerras, public.guerra_golpes to service_role;

-- a meia-noite de Lisboa daqui a n dias
create or replace function public.guerra_meia_noite(agora timestamptz, n int) returns timestamptz language sql stable set search_path=public as $$
  select (date_trunc('day', agora at time zone 'Europe/Lisbon') + make_interval(days => n)) at time zone 'Europe/Lisbon';
$$;

-- o próximo sábado às 0h de Lisboa
create or replace function public.guerra_sabado(agora timestamptz) returns timestamptz language sql stable set search_path=public as $$
  select guerra_meia_noite(agora, 1 + (12 - extract(isodow from agora at time zone 'Europe/Lisbon')::int) % 7);
$$;

-- força de uma ficha (logaritmo). Acertada com os duelos reais de 31-12-2026: hipótese de vencer um combate = 1/(1+exp(-6*(fa-fb))), desvio médio 2%
create or replace function public.guerra_forca(s jsonb) returns double precision language sql immutable set search_path=public as $$
  select ln(greatest(1,((s->'d'->>0)::float8+(s->'d'->>1)::float8)/2)*(1+coalesce((s->>'crit')::float8,0)*.5))
       + ln(greatest(1,(s->>'hp')::float8)/(1-least(.6,coalesce((s->>'blk')::float8,0)))/(1-least(.6,coalesce((s->>'dodge')::float8,0))))
       + .5*ln(1+coalesce((s->>'arm')::float8,0)/200) + .15*ln(greatest(1,coalesce((s->>'des')::float8,1))) + .3*ln(coalesce((s->>'sab')::float8,0)+60);
$$;
create or replace function public.guerra_p(fa float8, fb float8) returns float8 language sql immutable set search_path=public as $$
  select 1/(1+exp(greatest(-60,least(60,-6*(fa-fb)))));
$$;

-- junta a cada ficha a força e os pontos que vale, da mais forte para a mais fraca
create or replace function public.guerra_ordenar(f jsonb) returns jsonb language sql stable set search_path=public as $$
  select coalesce(jsonb_agg(x || jsonb_build_object('f',round(fo::numeric,4),'v',case when i <= ceil(n/3.0) then 3 when i <= ceil(2*n/3.0) then 2 else 1 end) order by i),'[]'::jsonb)
  from (select e.x, public.guerra_forca(e.x->'s') fo, row_number() over (order by public.guerra_forca(e.x->'s') desc, e.x->>'k') i, count(*) over () n from jsonb_array_elements(f) e(x)) q;
$$;

-- a fila de um clã de jogadores, com as fichas públicas do ranking
create or replace function public.guerra_fila(cla text) returns jsonb language sql stable security definer set search_path=public as $$
  select guerra_ordenar(coalesce(jsonb_agg(jsonb_build_object('k',m.k,'nm',left(coalesce(r.data->>'nm','Kriger'),20),'l',coalesce(r.lvl,1),'av',r.data->'av','g',r.data->'g','s',r.data->'snap')),'[]'::jsonb))
  from docs c cross join lateral jsonb_object_keys(c.data->'mem') m(k) join docs r on r.path='ranking/'||m.k
  where c.path='clans/'||cla and jsonb_typeof(r.data->'snap'->'d')='array' and coalesce((r.data->'snap'->>'hp')::float8,0)>0;
$$;

-- só os que aceitaram ir nesse sábado (e ainda estão no clã)
create or replace function public.guerra_fila_vai(cla text, sab timestamptz) returns jsonb language sql stable security definer set search_path=public as $$
  select guerra_ordenar(coalesce(jsonb_agg(e),'[]'::jsonb)) from jsonb_array_elements(guerra_fila(guerra_fila_vai.cla)) e join guerra_vai v on v.cla=guerra_fila_vai.cla and v.sab=guerra_fila_vai.sab and v.uid=e->>'k';
$$;

-- um clã do jogo à medida: a mesma força, com nomes e caras inventados
create or replace function public.guerra_fila_bot(base jsonb) returns jsonb language plpgsql volatile set search_path=public as $$
declare hs text[] := array['Hrafn','Ketil','Orm','Gunnar','Skarde','Ulf','Torsten','Bjarne','Leif','Egil','Knut','Sigurd','Halfdan','Eirik','Ivar','Asmund','Grim','Hakon','Rolf','Svein','Toke','Vidkun','Arne','Frode','Styrbjörn','Kolbein','Njal','Snorri','Bersi','Hallvard'];
  ms text[] := array['Sigrun','Yrsa','Hild','Åse','Runa','Signe','Halla','Tove','Astrid','Freydis','Gudrun','Inga','Thora','Ragnhild','Solveig','Dagny','Helga','Ylva','Bodil','Gyda','Alva','Embla','Liv','Unn','Svanhild'];
  o jsonb := '[]'; e jsonb; s jsonb; k int := 0; f float8; mulher boolean; ih int := 0; im int := 0;
begin
  select array_agg(x order by random()) into hs from unnest(hs) x; select array_agg(x order by random()) into ms from unnest(ms) x;
  for e in select value from jsonb_array_elements(base) loop
    k := k+1; f := .95 + random()*.1; mulher := random() < .4; if mulher then im := im+1; else ih := ih+1; end if;
    s := (e->'s') || jsonb_build_object('hp',round(((e->'s'->>'hp')::float8*f)::numeric),'d',jsonb_build_array(round(((e->'s'->'d'->>0)::float8*f)::numeric),round(((e->'s'->'d'->>1)::float8*f)::numeric)));
    o := o || jsonb_build_object('k','b'||k,'nm',case when mulher then ms[1+(im-1)%array_length(ms,1)] else hs[1+(ih-1)%array_length(hs,1)] end,
      'l',greatest(1,(e->>'l')::int + floor(random()*3)::int - 1),'av',case when mulher then 'f'||(1+floor(random()*7)::int) else 'm'||(1+floor(random()*8)::int) end,'g','[1,1]'::jsonb,'s',s);
  end loop;
  return guerra_ordenar(o);
end $$;

create or replace function public.guerra_info(cla text) returns jsonb language sql stable security definer set search_path=public as $$
  select case when cla like 'bot:%' then (select jsonb_build_object('nm',nm,'tag',tag,'look',look,'bot',1) from guerra_bots where id=cla)
    else (select jsonb_build_object('nm',left(data->>'nm',24),'tag',left(coalesce(data->>'tag',''),4),'look',data->'look') from docs where path='clans/'||cla) end;
$$;
-- avisos no telemóvel (tipos que já existem: w = guerra, r = resultado)
create or replace function public.guerra_avisar(f jsonb, tag_ text, at_ timestamptz, pt1 text, pt2 text, en1 text, en2 text) returns void language plpgsql security definer set search_path=public as $$
declare e jsonb;
begin
  for e in select value from jsonb_array_elements(f) loop
    continue when e->>'k' !~ '^[0-9a-f-]{36}$';
    begin insert into push_fila(uid,tag,at,txt) values ((e->>'k')::uuid,tag_,at_,jsonb_build_object('pt',jsonb_build_array(pt1,pt2),'en',jsonb_build_array(en1,en2))) on conflict do nothing;
    exception when others then null; end;
  end loop;
end $$;

-- cada membro diz se vai à guerra deste sábado, ou volta atrás (de segunda a sexta)
create or replace function public.guerra_aceitar(cla text, sim boolean) returns jsonb language plpgsql security definer set search_path=public as $$
declare u text := auth.uid()::text; s timestamptz := guerra_sabado(now());
begin
  if u is null or not e_membro_do_cla(cla) then return jsonb_build_object('err','fora'); end if;
  if extract(isodow from now() at time zone 'Europe/Lisbon') > 5 then return jsonb_build_object('err','cedo'); end if;
  if not sim then delete from guerra_vai v where v.cla=guerra_aceitar.cla and v.sab=s and v.uid=u; return jsonb_build_object('ok',true); end if;
  if not guerra_fila(cla) @> jsonb_build_array(jsonb_build_object('k',u)) then return jsonb_build_object('err','ficha'); end if;
  insert into guerra_vai(cla,uid,sab) values (guerra_aceitar.cla,u,s) on conflict do nothing;
  return jsonb_build_object('ok',true);
end $$;

-- avisos da semana: segunda às 10h a todos, sexta às 18h a quem ainda não disse que vai (só clãs com gente que chegue)
create or replace function public.guerra_lembrar(agora timestamptz) returns void language plpgsql security definer set search_path=public as $$
declare s timestamptz := guerra_sabado(agora); l timestamp := agora at time zone 'Europe/Lisbon'; d int := extract(isodow from l); hh int := extract(hour from l); c record; f jsonb;
begin
  if not ((d=1 and hh between 10 and 21) or (d=5 and hh between 18 and 21)) then return; end if;
  insert into guerra_semanas(sab) values (s) on conflict do nothing;
  if d=1 then update guerra_semanas set seg=agora where sab=s and seg is null; else update guerra_semanas set sex=agora where sab=s and sex is null; end if;
  if not found then return; end if;
  for c in select substr(path,7) cla from docs where path like 'clans/%' loop
    f := guerra_fila(c.cla); continue when jsonb_array_length(f) < 10;
    select coalesce(jsonb_agg(e),'[]'::jsonb) into f from jsonb_array_elements(f) e where not exists(select 1 from guerra_vai v where v.cla=c.cla and v.sab=s and v.uid=e->>'k');
    if d=1 then perform guerra_avisar(f,'w:s'||to_char(s at time zone 'Europe/Lisbon','YYMMDD'),agora,'Guerra de clãs no sábado','Podes lutar este fim de semana? Diz ao teu clã até sexta.','Clan war on Saturday','Can you fight this weekend? Tell your clan by Friday.');
    else perform guerra_avisar(f,'w:l'||to_char(s at time zone 'Europe/Lisbon','YYMMDD'),agora,'A guerra começa à meia-noite','Ainda não disseste se vais. Aceita na página do Clã.','The war starts at midnight','You have not said if you are going. Accept on the Clan page.'); end if;
  end loop;
end $$;

create or replace function public.guerra_criar(ca text, cb text, i timestamptz) returns bigint language plpgsql security definer set search_path=public as $$
declare x jsonb := guerra_fila_vai(ca,i); y jsonb; p char(1) := case when random()<.5 then 'a' else 'b' end; m timestamptz := guerra_meia_noite(i,1); f timestamptz := guerra_meia_noite(i,2); gid bigint; ja jsonb := guerra_info(ca); jb jsonb := guerra_info(cb);
begin
  y := case when cb like 'bot:%' then guerra_fila_bot(x) else guerra_fila_vai(cb,i) end;
  if jsonb_array_length(x) < 10 or jsonb_array_length(y) < 10 then return null; end if;
  insert into guerras(a,b,ia,ib,fa,fb,na,nb,pri,ini,meio,fim) values (ca,cb,ja,jb,x,y,jsonb_array_length(x),jsonb_array_length(y),p,i,m,f) returning id into gid;
  perform guerra_avisar(x,'w:g'||gid,(case when p='a' then i else m end)+interval '9 hours','É a vez do teu clã atacar!','Guerra contra '||(jb->>'nm')||': tens 3 desafios até à meia-noite.','Your clan attacks today!','War against '||(jb->>'nm')||': you have 3 challenges until midnight.');
  perform guerra_avisar(y,'w:g'||gid,(case when p='b' then i else m end)+interval '9 hours','É a vez do teu clã atacar!','Guerra contra '||(ja->>'nm')||': tens 3 desafios até à meia-noite.','Your clan attacks today!','War against '||(ja->>'nm')||': you have 3 challenges until midnight.');
  return gid;
end $$;

-- o mesmo adversário não calha em duas semanas seguidas
create or replace function public.guerra_repetida(x text, y text, i timestamptz) returns boolean language sql stable security definer set search_path=public as $$
  select exists(select 1 from guerras where ((a=x and b=y) or (a=y and b=x)) and fim > i - interval '10 days');
$$;

-- o sorteio de sábado: do primeiro ao último da classificação, cada clã calha com um dos 3 que lhe estão mais perto (sem diferenças de força ou de tamanho que estraguem a guerra)
create or replace function public.guerra_sortear(s timestamptz) returns int language plpgsql security definer set search_path=public as $$
declare c record; o text; n int := 0;
begin
  create temp table if not exists _gi(cla text, n int, f float8, i int) on commit drop;
  delete from _gi;
  insert into _gi select q.cla, q.n, q.f, row_number() over (order by coalesce(k.i,1000000), q.f desc, q.cla) from (
      select v.cla, jsonb_array_length(x.x) n, (select avg((e->>'f')::float8) from jsonb_array_elements(x.x) e) f from (select distinct cla from guerra_vai where sab=s) v cross join lateral (select guerra_fila_vai(v.cla,s) x) x) q
    left join lateral (select z.i from jsonb_array_elements(guerra_tabela()) with ordinality z(e,i) where z.e->>'id'=q.cla) k on true
    where q.n >= 10 and not exists(select 1 from guerras w where (w.a=q.cla or w.b=q.cla) and w.fim > s);
  loop
    select * into c from _gi order by i limit 1; exit when not found;
    delete from _gi where cla=c.cla; o := null;
    select z.cla into o from (select g.cla from _gi g where not guerra_repetida(c.cla,g.cla,s) and abs(g.f-c.f) < .3 and least(g.n,c.n)::float8/greatest(g.n,c.n) >= .6 order by g.i limit 3) z order by random() limit 1;
    if o is not null then delete from _gi where cla=o;
    else select b.id into o from guerra_bots b where not guerra_repetida(c.cla,b.id,s) order by (select max(w.fim) from guerras w where w.a=c.cla and w.b=b.id) nulls first, random() limit 1; end if;
    if guerra_criar(c.cla,o,s) is not null then n := n+1; end if;
  end loop;
  return n;
end $$;

-- os krigers dos clãs do jogo atacam das 9h às 23h30; alguns falham um desafio, como os jogadores
create or replace function public.guerra_ataques_bot(agora timestamptz) returns int language plpgsql security definer set search_path=public as $$
declare g record; e jsonb; j int; h bigint; d timestamptz; de timestamptz; al jsonb; hab_ float8; pa float8; r jsonb; w int; l int; n int := 0;
begin
  for g in select * from guerras where res is null and b like 'bot:%' and (case when pri='b' then ini else meio end) <= agora loop
    de := case when g.pri='b' then g.ini else g.meio end; select hab into hab_ from guerra_bots where id=g.b; hab_ := coalesce(hab_,.5);
    for e in select value from jsonb_array_elements(g.fb) loop for j in 1..3 loop
      h := abs(hashtext(g.id||'/'||(e->>'k')||'/'||j)::bigint);
      continue when h%100 >= 88;
      d := de + interval '9 hours' + make_interval(secs => (h/100)%52200);
      continue when d > agora or (select count(*) from guerra_golpes x where x.guerra=g.id and x.lado='b' and x.atk=e->>'k' and x.r->>'j'=j::text) > 0;
      -- escolhe o alvo: os mais espertos pesam pontos e hipóteses, os outros escolhem alguém que julgam vencer
      if random() < hab_ then
        select o.j into al from jsonb_array_elements(g.fa) o(j) cross join lateral (select guerra_p((e->>'f')::float8,(o.j->>'f')::float8) p) q where not exists(select 1 from guerra_golpes x where x.guerra=g.id and x.lado='b' and x.atk=e->>'k' and x.alvo=o.j->>'k') order by (o.j->>'v')::int*q.p*q.p*(3-2*q.p) desc, random() limit 1;
      else
        select o.j into al from jsonb_array_elements(g.fa) o(j) where not exists(select 1 from guerra_golpes x where x.guerra=g.id and x.lado='b' and x.atk=e->>'k' and x.alvo=o.j->>'k') order by (guerra_p((e->>'f')::float8,(o.j->>'f')::float8) >= .35) desc, random() limit 1;
      end if;
      continue when al is null;
      pa := guerra_p((e->>'f')::float8,(al->>'f')::float8); r := '[]'; w := 0; l := 0;
      while w<2 and l<2 loop if random()<pa then w := w+1; r := r||'1'::jsonb; else l := l+1; r := r||'0'::jsonb; end if; end loop;
      insert into guerra_golpes(guerra,lado,atk,alvo,ganhou,v,perd,r,t) values (g.id,'b',e->>'k',al->>'k',w=2,(al->>'v')::int,l,jsonb_build_object('c',r,'j',j),least(d,agora)) on conflict do nothing; n := n+1;
    end loop; end loop;
  end loop;
  return n;
end $$;

create or replace function public.guerra_contas(gid bigint) returns jsonb language sql stable security definer set search_path=public as $$
  select jsonb_build_object('pa',coalesce(sum(v) filter (where lado='a' and ganhou),0),'pb',coalesce(sum(v) filter (where lado='b' and ganhou),0),
    'da',coalesce(sum(perd) filter (where lado='a'),0),'db',coalesce(sum(perd) filter (where lado='b'),0),'ga',count(*) filter (where lado='a'),'gb',count(*) filter (where lado='b')) from guerra_golpes where guerra=gid;
$$;

-- fecha as guerras acabadas. Conta os pontos por kriger; em empate, quem perdeu menos combates por desafio feito
create or replace function public.guerra_fechar(agora timestamptz) returns int language plpgsql security definer set search_path=public as $$
declare g record; c jsonb; x numeric; y numeric; w text; n int := 0;
begin
  for g in select * from guerras where res is null and fim <= agora for update loop
    c := guerra_contas(g.id); x := (c->>'pa')::numeric/g.na; y := (c->>'pb')::numeric/g.nb;
    if x = y then x := -(c->>'da')::numeric/greatest(1,(c->>'ga')::int); y := -(c->>'db')::numeric/greatest(1,(c->>'gb')::int); end if;
    w := case when x>y then 'a' when y>x then 'b' else 'e' end;
    update guerras set res = c || jsonb_build_object('w',w) where id=g.id; n := n+1;
    perform guerra_avisar(g.fa,'r:g'||g.id,g.fim+interval '9 hours',case w when 'a' then 'O teu clã venceu a guerra!' when 'e' then 'A guerra acabou empatada' else 'O teu clã perdeu a guerra' end,'Contra '||(g.ib->>'nm')||'. Vem ver o resultado.',case w when 'a' then 'Your clan won the war!' when 'e' then 'The war ended in a draw' else 'Your clan lost the war' end,'Against '||(g.ib->>'nm')||'. Come and see the result.');
    perform guerra_avisar(g.fb,'r:g'||g.id,g.fim+interval '9 hours',case w when 'b' then 'O teu clã venceu a guerra!' when 'e' then 'A guerra acabou empatada' else 'O teu clã perdeu a guerra' end,'Contra '||(g.ia->>'nm')||'. Vem ver o resultado.',case w when 'b' then 'Your clan won the war!' when 'e' then 'The war ended in a draw' else 'Your clan lost the war' end,'Against '||(g.ia->>'nm')||'. Come and see the result.');
  end loop;
  return n;
end $$;

create or replace function public.guerra_tick(agora timestamptz default now()) returns void language plpgsql security definer set search_path=public as $$
declare s timestamptz := guerra_meia_noite(agora, -((extract(isodow from agora at time zone 'Europe/Lisbon')::int + 1) % 7)); -- o último sábado às 0h
begin
  if not pg_try_advisory_xact_lock(7310031) then return; end if;
  perform guerra_ataques_bot(agora); perform guerra_fechar(agora); perform guerra_lembrar(agora);
  if agora >= s and agora < s + interval '9 hours' then
    insert into guerra_semanas(sab) values (s) on conflict do nothing;
    update guerra_semanas set feita=agora where sab=s and feita is null;
    if found then perform guerra_sortear(s); end if;
  end if;
end $$;

-- um desafio de um jogador: r = combates ganhos (1) e perdidos (0), por ordem
create or replace function public.guerra_atacar(gid bigint, alvo text, r jsonb) returns jsonb language plpgsql security definer set search_path=public as $$
declare u text := auth.uid()::text; g guerras; ld char(1); mi jsonb; de jsonb; al jsonb; w int; l int; n int;
begin
  if u is null then return jsonb_build_object('err','sessao'); end if;
  select * into g from guerras where id=gid; if not found then return jsonb_build_object('err','guerra'); end if;
  if g.fa @> jsonb_build_array(jsonb_build_object('k',u)) then ld := 'a'; mi := g.fa; de := g.fb; elsif g.fb @> jsonb_build_array(jsonb_build_object('k',u)) then ld := 'b'; mi := g.fb; de := g.fa; else return jsonb_build_object('err','fora'); end if;
  if not exists(select 1 from docs where path='clans/'||(case ld when 'a' then g.a else g.b end) and data->'mem' ? u) then return jsonb_build_object('err','fora'); end if;
  if g.res is not null or now() < g.ini or now() >= g.fim or (now() < g.meio) <> (g.pri = ld) then return jsonb_build_object('err','vez'); end if;
  if jsonb_typeof(r) <> 'array' or jsonb_array_length(r) not between 2 and 3 or exists(select 1 from jsonb_array_elements_text(r) z where z not in ('0','1')) then return jsonb_build_object('err','luta'); end if;
  select count(*) filter (where z='1'), count(*) filter (where z='0') into w,l from jsonb_array_elements_text(r) z;
  if greatest(w,l) <> 2 or r->>-1 <> (case when w=2 then '1' else '0' end) then return jsonb_build_object('err','luta'); end if;
  select x into al from jsonb_array_elements(de) x(x) where x->>'k'=guerra_atacar.alvo; if al is null then return jsonb_build_object('err','alvo'); end if;
  perform pg_advisory_xact_lock(hashtext('g'||gid||u));
  select count(*) into n from guerra_golpes x where x.guerra=gid and x.lado=ld and x.atk=u;
  if n >= 3 then return jsonb_build_object('err','gastos'); end if;
  begin insert into guerra_golpes(guerra,lado,atk,alvo,ganhou,v,perd,r) values (gid,ld,u,al->>'k',w=2,(al->>'v')::int,l,jsonb_build_object('c',r));
  exception when unique_violation then return jsonb_build_object('err','repetido'); end;
  return jsonb_build_object('ok',true,'n',n+1);
end $$;

-- tudo o que a página precisa: inscrição, guerra atual (ou a última) e as acabadas para os prémios
create or replace function public.guerra_ver(cla text) returns jsonb language plpgsql stable security definer set search_path=public as $$
declare u text := auth.uid()::text; g guerras; o jsonb; sb timestamptz := guerra_sabado(now());
begin
  if u is null or not e_membro_do_cla(cla) then return null; end if;
  select * into g from guerras w where (w.a=cla or w.b=cla) order by (w.res is null) desc, w.fim desc limit 1;
  o := jsonb_build_object('agora',(extract(epoch from now())*1000)::bigint,'sab',(extract(epoch from sb)*1000)::bigint,
    'insc',case when extract(isodow from now() at time zone 'Europe/Lisbon') <= 5 then (extract(epoch from sb)*1000)::bigint end, -- só de segunda a sexta
    'vai',(select coalesce(jsonb_agg(v.uid order by v.t),'[]'::jsonb) from guerra_vai v where v.cla=guerra_ver.cla and v.sab=sb),
    'pronta',jsonb_array_length(guerra_fila(cla)),
    'fim',(select coalesce(jsonb_agg(jsonb_build_object('id',w.id,'fim',(extract(epoch from w.fim)*1000)::bigint,'nm',case when w.a=cla then w.ib->>'nm' else w.ia->>'nm' end,'l',case when w.a=cla then 'a' else 'b' end,'na',w.na,'nb',w.nb,'res',w.res,'eu',(case when w.a=cla then w.fa else w.fb end) @> jsonb_build_array(jsonb_build_object('k',u)),
        'n',(select count(*) from guerra_golpes x where x.guerra=w.id and x.atk=u)) order by w.fim desc),'[]'::jsonb) from (select * from guerras w0 where (w0.a=cla or w0.b=cla) and w0.res is not null order by w0.fim desc limit 5) w));
  if g.id is not null then
    o := o || jsonb_build_object('g',jsonb_build_object('id',g.id,'l',case when g.a=cla then 'a' else 'b' end,'ia',g.ia,'ib',g.ib,'fa',g.fa,'fb',g.fb,'na',g.na,'nb',g.nb,'pri',g.pri,'res',g.res,
      'ini',(extract(epoch from g.ini)*1000)::bigint,'meio',(extract(epoch from g.meio)*1000)::bigint,'fim',(extract(epoch from g.fim)*1000)::bigint,
      'x',(select coalesce(jsonb_agg(jsonb_build_array(x.lado,x.atk,x.alvo,case when x.ganhou then 1 else 0 end,x.v,x.perd,(extract(epoch from x.t)*1000)::bigint) order by x.t,x.id),'[]'::jsonb) from guerra_golpes x where x.guerra=g.id)));
  end if;
  return o;
end $$;

-- classificação: vitórias, empates e derrotas de cada clã
create or replace function public.guerra_tabela() returns jsonb language sql stable security definer set search_path=public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id',c,'nm',nm,'tag',tag,'v',v,'e',e,'d',d) order by v desc, d, e desc, nm),'[]'::jsonb) from (
    select c, max(i->>'nm') nm, max(i->>'tag') tag, count(*) filter (where w=l) v, count(*) filter (where w='e') e, count(*) filter (where w<>l and w<>'e') d
    from (select a c, ia i, 'a' l, res->>'w' w from guerras where res is not null union all select b, ib, 'b', res->>'w' from guerras where res is not null) q where c not like 'bot:%' group by c) z;
$$;

do $$ declare f text; begin
  foreach f in array array['guerra_meia_noite(timestamptz,int)','guerra_forca(jsonb)','guerra_p(float8,float8)','guerra_ordenar(jsonb)','guerra_fila(text)','guerra_fila_vai(text,timestamptz)','guerra_sabado(timestamptz)','guerra_lembrar(timestamptz)','guerra_fila_bot(jsonb)','guerra_info(text)','guerra_avisar(jsonb,text,timestamptz,text,text,text,text)','guerra_criar(text,text,timestamptz)','guerra_repetida(text,text,timestamptz)','guerra_sortear(timestamptz)','guerra_ataques_bot(timestamptz)','guerra_contas(bigint)','guerra_fechar(timestamptz)','guerra_tick(timestamptz)'] loop
    execute 'revoke all on function public.'||f||' from public, anon, authenticated'; end loop;
  foreach f in array array['guerra_aceitar(text,boolean)','guerra_atacar(bigint,text,jsonb)','guerra_ver(text)','guerra_tabela()'] loop
    execute 'revoke all on function public.'||f||' from public, anon'; execute 'grant execute on function public.'||f||' to authenticated'; end loop;
end $$;

select cron.unschedule('guerra_tick') where exists(select 1 from cron.job where jobname='guerra_tick');
select cron.schedule('guerra_tick','* * * * *','select public.guerra_tick()');
select cron.unschedule('guerra_limpar') where exists(select 1 from cron.job where jobname='guerra_limpar');
select cron.schedule('guerra_limpar','27 4 * * *',$c$update public.guerras set fa='[]',fb='[]' where fim < now() - interval '60 days' and fa<>'[]'; delete from public.guerra_golpes x using public.guerras g where g.id=x.guerra and g.fim < now() - interval '60 days'; delete from public.guerra_vai where sab < now() - interval '15 days';$c$);
