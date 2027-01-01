-- 01-01-2027 (pedido do Mestre): faixa de preço por item e limite de negócios entre as mesmas duas contas no mercado negro.
-- POR APLICAR: só quando a versão do jogo com mkBand for publicada. Mudar sempre aqui e em mkBand (index.html).
create or replace function public.mk_faixa(p_item jsonb, out minimo numeric, out maximo numeric)
language plpgsql immutable set search_path = public as $$
declare t text := p_item ->> 't'; k text := p_item ->> 'k'; l int := greatest(1, coalesce((p_item ->> 'l')::int, 1)); q int := coalesce((p_item ->> 'q')::int, 0); f int := coalesce((p_item ->> 'f')::int, 0); v numeric;
begin
  if t = 'chis' then minimo := 1000; maximo := 10000; return;
  elsif t in ('embr','seal') then minimo := 300; maximo := 7500; return;
  elsif t = 'key' then minimo := 2000; maximo := 20000; return;
  elsif t = 'rune' then v := 50 * power(3::numeric, least(l, 20) - 1); minimo := v * 0.3; maximo := v * 5;
  elsif t = 'mat' then
    v := case k when 'ferro' then 3 when 'peles' then 2 when 'madeira' then 1 when 'dentes' then 2 when 'ambar' then 25 when 'aco' then 300 when 'couro' then 200 when 'teixo' then 100 when 'marfim' then 200 end;
    if v is null then raise exception 'item'; end if;
    minimo := v; maximo := v * case when k in ('aco','couro','teixo','marfim') then 10 else 8 end;
  elsif t = 'eq' and q between 0 and 5 and f between 0 and 10 then
    v := (4 + l * 2.5) * (array[1,1.6,2.6,4.2,7,12])[q + 1] * (1 + f * 0.15);
    minimo := v * (array[1,1,1,1,2,3])[q + 1]; maximo := v * (array[8,8,8,8,20,40])[q + 1];
  else raise exception 'item'; end if;
  minimo := greatest(1, floor(minimo)); maximo := greatest(1, ceil(maximo));
end $$;
revoke all on function public.mk_faixa(jsonb) from public, anon;

create or replace function public.mk_vender(p_item jsonb, p_tipo text, p_nome text, p_slot text, p_q integer, p_nivel integer, p_n integer, p_prata bigint, p_sol integer)
returns bigint language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; fx record; un int; novo bigint;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  if p_tipo not in ('eq','rune','seal','embr','chis','mat','key') or p_tipo is distinct from p_item ->> 't' then raise exception 'tipo'; end if;
  if p_tipo = 'key' and coalesce(p_item ->> 'k', '') !~ '^(d[1-7]|y[1-8])$' then raise exception 'item'; end if;
  if coalesce(p_prata,0) < 0 or coalesce(p_sol,0) < 0 or coalesce(p_prata,0) + coalesce(p_sol,0) <= 0 then raise exception 'preco'; end if;
  if coalesce(p_sol,0) > 0 and now() >= timestamptz '2027-01-01 00:00:00+00' then raise exception 'so_prata'; end if;
  if p_item ->> 'u' = 'safira' then raise exception 'item'; end if;
  if length(p_item::text) > 6000 then raise exception 'item'; end if;
  un := case when p_tipo = 'eq' then 1 else greatest(1, coalesce((p_item ->> 'n')::int, 1)) end;
  select * into fx from public.mk_faixa(p_item);
  if p_prata < fx.minimo * un or p_prata > fx.maximo * un then raise exception 'preco_faixa'; end if;
  if (select count(*) from public.mercado where vendedor = u and estado = 'ativo' and expira > now() and not (preco_sol > 0 and now() >= timestamptz '2027-01-01 00:00:00+00')) >= 10 then raise exception 'limite'; end if;
  insert into public.mercado (vendedor, vnome, item, tipo, nome, slot, q, nivel, n, preco_prata, preco_sol)
  values (u, left(f.nm, 24), p_item, p_tipo, left(coalesce(p_nome,''), 60), p_slot, greatest(0, least(9, coalesce(p_q,0))), greatest(1, coalesce(p_nivel,1)), un, coalesce(p_prata,0), coalesce(p_sol,0))
  returning id into novo;
  return novo;
end $$;

create or replace function public.mk_comprar(p_id bigint)
returns jsonb language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; r public.mercado;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  select * into r from public.mercado where id = p_id for update;
  if not found or r.estado <> 'ativo' or r.expira <= now() or (r.preco_sol > 0 and now() >= timestamptz '2027-01-01 00:00:00+00') then raise exception 'indisponivel'; end if;
  if r.vendedor = u then raise exception 'proprio'; end if;
  -- no máximo 10 negócios em 24 horas entre as mesmas duas contas, nos dois sentidos
  perform pg_advisory_xact_lock(hashtext(least(u::text, r.vendedor::text) || greatest(u::text, r.vendedor::text)));
  if (select count(*) from public.mercado m where m.estado = 'vendido' and m.vendido_em > now() - interval '24 hours'
      and ((m.vendedor = r.vendedor and m.comprador = u) or (m.vendedor = u and m.comprador = r.vendedor))) >= 10 then raise exception 'par'; end if;
  update public.mercado set estado = 'vendido', comprador = u, cnome = left(f.nm, 24), vendido_em = now() where id = p_id returning * into r;
  return to_jsonb(r);
end $$;
