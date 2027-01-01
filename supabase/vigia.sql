-- Aplicado a 01-01-2027 (migração vigia). Pedido do Mestre: vigia diária contra abusos. Só lê o jogo e aponta casos; nunca castiga. Corre-se no painel: select public.vigia();
-- Guarda um resumo por dia (vigia_dia) para ver saltos, e o que já foi apontado (vigia_visto) para não repetir avisos. Nunca devolve endereços IP.
create table if not exists public.vigia_dia (dia date not null, uid uuid not null references auth.users(id) on delete cascade, lvl int, ouro numeric, sol numeric, attr numeric, tr numeric, primary key (dia, uid));
create table if not exists public.vigia_visto (k text primary key, t timestamptz not null default now(), caso jsonb not null);
alter table public.vigia_dia enable row level security;
alter table public.vigia_visto enable row level security;
revoke all on table public.vigia_dia, public.vigia_visto from public, anon, authenticated;

-- o preço mínimo, ou 1 se o item for de um tipo que mk_minimo não conheça (para a vigia nunca parar por isso)
create or replace function public.vigia_min(p jsonb) returns numeric language plpgsql immutable set search_path = public as $$
begin return public.mk_minimo(p); exception when others then return 1; end $$;
revoke all on function public.vigia_min(jsonb) from public, anon, authenticated;

create or replace function public.vigia() returns jsonb
language plpgsql set search_path = public as $$
declare hoje date := (now() at time zone 'Europe/Lisbon')::date; res jsonb;
begin
  create temp table vg on commit drop as
    select a.id uid, coalesce(g ->> 'nome', '?') nome, (g ->> 'lvl')::int lvl, coalesce((g ->> 'ouro')::numeric, 0) ouro, coalesce((g ->> 'sol')::numeric, 0) sol,
      (select coalesce(sum(v::numeric), 0) from jsonb_each_text(case when jsonb_typeof(g -> 'attr') = 'object' then g -> 'attr' else '{}' end) x(k, v)) attr,
      (select coalesce(sum(v::numeric), 0) from jsonb_each_text(case when jsonb_typeof(g -> 'tr') = 'object' then g -> 'tr' else '{}' end) x(k, v)) tr, coalesce((g ->> 'pts')::numeric, 0) pts, g
    from (select path, (data ->> 'g')::jsonb g from public.docs where path like 'data/users/%/min-kriger' and data ->> 'g' is not null) d
    join auth.users a on d.path = 'data/users/' || a.id::text || '/min-kriger' where g ->> 'lvl' is not null and coalesce(a.banned_until, 'epoch') < now();
  create temp table vc (k text, caso jsonb) on commit drop;
  -- contas na mesma rede
  insert into vc select 'rede:' || string_agg(nome, '|' order by uid), jsonb_build_object('tipo', 'mesma rede', 'krigers', jsonb_agg(nome || ' (nível ' || lvl || ')' order by uid))
    from (select distinct public.rede_de(s.ip) r, v.uid, v.nome, v.lvl from auth.sessions s join vg v on v.uid = s.user_id where s.ip is not null) z group by r having count(*) > 1;
  -- vendas: muitas entre os mesmos dois, ou muito caras para o que são
  insert into vc select 'par:' || hoje || ':' || min(a) || '|' || min(b), jsonb_build_object('tipo', 'muitos negócios entre os mesmos', 'krigers', jsonb_build_array(min(na), min(nb)), 'negocios_24h', count(*), 'prata', sum(preco_prata))
    from (select least(vendedor::text, comprador::text) a, greatest(vendedor::text, comprador::text) b, least(vnome, cnome) na, greatest(vnome, cnome) nb, preco_prata from public.mercado where estado = 'vendido' and vendido_em > now() - interval '24 hours') m group by a, b having count(*) >= 8;
  insert into vc select 'caro:' || id, jsonb_build_object('tipo', 'venda muito cara', 'venda', id, 'vendeu', vnome, 'comprou', cnome, 'item', nome, 'quantidade', n, 'prata', preco_prata, 'vezes_o_minimo', round(preco_prata / (public.vigia_min(item) * n)))
    from public.mercado where estado = 'vendido' and vendido_em > now() - interval '48 hours' and preco_prata >= 15000 and preco_prata >= 15 * public.vigia_min(item) * n;
  -- gravações impossíveis: pontos a mais para o nível (45 + 3 por nível + prémios; a 01-01-2027 o máximo visto era +33), forja acima de +10, raridade que não existe
  insert into vc select 'attr:' || hoje || ':' || uid, jsonb_build_object('tipo', 'atributos a mais para o nível', 'kriger', nome, 'nivel', lvl, 'a_mais', attr + pts - (45 + 3 * (lvl - 1))) from vg where attr + pts - (45 + 3 * (lvl - 1)) > 50;
  insert into vc select 'item:' || v.uid || ':' || (it ->> 'id'), jsonb_build_object('tipo', 'item impossível', 'kriger', v.nome, 'item', it ->> 'n', 'nivel', it ->> 'l', 'forja', it ->> 'f', 'raridade', it ->> 'q')
    from vg v, lateral (select b it from jsonb_array_elements(case when jsonb_typeof(g -> 'bag') = 'array' then g -> 'bag' else '[]' end) b union all select e.value from jsonb_each(case when jsonb_typeof(g -> 'eq') = 'object' then g -> 'eq' else '{}' end) e) x
    where jsonb_typeof(it) = 'object' and it ->> 't' = 'eq' and (coalesce((it ->> 'f')::numeric, 0) > 10 or coalesce((it ->> 'q')::numeric, 0) > 5);
  -- saltos desde o último resumo
  insert into vc select 'salto:' || hoje || ':' || v.uid, jsonb_build_object('tipo', 'salto grande', 'kriger', v.nome, 'desde', o.dia, 'nivel', o.lvl || ' para ' || v.lvl, 'prata', v.ouro - o.ouro, 'pedras_do_sol', v.sol - o.sol, 'pontos_comprados', v.tr - o.tr)
    from vg v join lateral (select * from public.vigia_dia d where d.uid = v.uid and d.dia < hoje order by dia desc limit 1) o on true
    where v.ouro - o.ouro > 100000 * (hoje - o.dia) or v.sol - o.sol > 30 * (hoje - o.dia) or v.tr - o.tr > 60 * (hoje - o.dia) or (o.lvl >= 15 and v.lvl - o.lvl > 6 * (hoje - o.dia));
  insert into public.vigia_visto (k, caso) select k, caso from vc on conflict (k) do nothing;
  insert into public.vigia_dia select hoje, uid, lvl, ouro, sol, attr, tr from vg on conflict (dia, uid) do nothing;
  delete from public.vigia_dia where dia < hoje - 60;
  select jsonb_build_object('dia', hoje, 'krigers_vistos', (select count(*) from vg), 'casos_novos', coalesce((select jsonb_agg(caso order by t) from public.vigia_visto where t > now() - interval '20 hours'), '[]')) into res;
  return res;
end $$;
revoke all on function public.vigia() from public, anon, authenticated;
