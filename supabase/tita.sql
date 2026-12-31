-- 18-12-2026: Bergrisi, o Titã da Montanha. Boss do mundo às quartas e sábados, das 6h à meia-noite de Lisboa (31-12-2026; antes o dia inteiro).
-- docs 'tita/<AAAA-MM-DD>' = {dk,max,hp,t0,dmg:{<uid>:{nm,d,n,t}},cl:{<tag>:dano},morto,killer}
-- Só se escreve por public.tita_atacar (security definer). Todos leem (política tita_ler).
-- Vida máxima ao primeiro ataque do dia: força dos jogadores ativos nos últimos 7 dias × um fator ao acaso (ver abaixo; mínimo 300 000).
create or replace function public.tita_atacar(p_dk text, p_dano bigint, p_nm text, p_tag text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare uid text := auth.uid()::text; hoje date := (now() at time zone 'Europe/Lisbon')::date;
  pth text; d jsonb; mx bigint; hp bigint; n int; dn bigint; ef bigint; tg text; cap numeric;
begin
  if uid is null then raise exception 'sem sessão'; end if;
  if p_dk <> hoje::text or extract(dow from hoje) not in (3,6) or extract(hour from now() at time zone 'Europe/Lisbon') < 6 then raise exception 'o Titã não está cá hoje'; end if;
  dn := least(greatest(coalesce(p_dano,0),0), 3000000);
  pth := 'tita/'||p_dk;
  select data into d from docs where path = pth for update;
  if d is null then
    -- 26-12-2026 (pedido do Mestre): o Titã acompanha a evolução. Força de cada jogador ativo (7 dias) = o maior entre a fórmula por nível
    -- (0,64 × nível^2,9) e o seu melhor dano médio por ataque nos Titãs dos últimos 15 dias (no máximo 3 × a fórmula).
    -- A vida é a soma × 2,7 (31-12-2026, pedido do Mestre: só um pouco mais forte do que o de 30-12; com 3,3 vinha 65% mais forte, porque o dano por ataque subiu muito) × um fator ao acaso entre 0,8 e 1,2, por isso nunca se sabe se cai.
    with ats as (select r.owner::text u, 0.64*power(greatest(1,(r.data->>'lvl')::numeric),2.9) f from docs r where r.col='ranking' and r.updated_at > now() - interval '7 days'),
      his as (select e.k u, max((e.v->>'d')::numeric/greatest(1,(e.v->>'n')::numeric)) m from docs t, jsonb_each(t.data->'dmg') e(k,v) where t.col='tita' and t.updated_at > now() - interval '15 days' group by 1)
    select coalesce(sum(greatest(ats.f, least(coalesce(his.m,0), 3*ats.f))),0) into cap from ats left join his on his.u = ats.u;
    mx := greatest(300000, round(cap * 2.7 * (0.8 + random()*0.4)))::bigint;
    d := jsonb_build_object('dk',p_dk,'max',mx,'hp',mx,'t0',(extract(epoch from now())*1000)::bigint,'dmg','{}'::jsonb,'cl','{}'::jsonb);
    insert into docs(path,col,owner,data) values (pth,'tita',null,d) on conflict (path) do nothing;
    select data into d from docs where path = pth for update;
  end if;
  hp := (d->>'hp')::bigint; mx := (d->>'max')::bigint;
  if hp <= 0 then return jsonb_build_object('hp',0,'max',mx,'dealt',0,'morto',d->'morto'); end if;
  n := coalesce((d->'dmg'->uid->>'n')::int,0);
  if n >= 15 then raise exception 'ataques de hoje esgotados'; end if;
  ef := least(dn, hp); hp := hp - ef;
  d := jsonb_set(d,'{hp}',to_jsonb(hp));
  d := jsonb_set(d,array['dmg',uid],jsonb_build_object('nm',left(coalesce(p_nm,'?'),20),'d',coalesce((d->'dmg'->uid->>'d')::bigint,0)+ef,'n',n+1,'t',(extract(epoch from now())*1000)::bigint));
  tg := upper(left(regexp_replace(coalesce(p_tag,''),'[^A-Za-z]','','g'),4));
  if tg <> '' then d := jsonb_set(d,array['cl',tg],to_jsonb(coalesce((d->'cl'->>tg)::bigint,0)+ef)); end if;
  if hp <= 0 then d := d || jsonb_build_object('morto',(extract(epoch from now())*1000)::bigint,'killer',left(coalesce(p_nm,'?'),20)); end if;
  update docs set data = d, updated_at = now() where path = pth;
  return jsonb_build_object('hp',hp,'max',mx,'dealt',ef,'morto',d->'morto');
end $$;
revoke all on function public.tita_atacar(text,bigint,text,text) from public, anon;
grant execute on function public.tita_atacar(text,bigint,text,text) to authenticated;
drop policy if exists tita_ler on docs;
create policy tita_ler on docs for select using (col = 'tita');
