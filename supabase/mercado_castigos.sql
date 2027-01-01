-- 01-01-2027 (pedido do Mestre): fechar o mercado negro a um só jogador durante uns dias (segunda sanção das Leis de Hrafnvik).
-- Aplicado a 01-01-2027 (migração mercado_castigos). mk_vender e mk_comprar passam a ser estas (substituem as de mercado_minimo.sql).
-- Castigar (só no painel do Supabase, nunca pelo jogo):  select public.mk_castigar('<uid>', 7, 'motivo');
-- Levantar o castigo:                                    select public.mk_castigar('<uid>', 0, 'motivo');
create table if not exists public.castigos (
  uid uuid primary key references auth.users(id) on delete cascade,
  ate timestamptz not null,
  motivo text not null,
  criado timestamptz not null default now()
);
alter table public.castigos enable row level security;
-- de propósito sem políticas nem grants: os jogadores não leem nem escrevem aqui
revoke all on table public.castigos from public, anon, authenticated;

create or replace function public.mk_castigar(p_uid uuid, p_dias integer, p_motivo text)
returns timestamptz language plpgsql set search_path = public as $$
declare t timestamptz;
begin
  if p_dias is null or p_dias < 0 or p_dias > 30 then raise exception 'dias'; end if;
  if coalesce(trim(p_motivo), '') = '' then raise exception 'motivo'; end if;
  t := now() + make_interval(days => p_dias);
  insert into public.castigos (uid, ate, motivo) values (p_uid, t, p_motivo)
    on conflict (uid) do update set ate = excluded.ate, motivo = excluded.motivo, criado = now();
  -- os anúncios ativos acabam já; os itens voltam ao dono como nos anúncios que expiram
  if p_dias > 0 then update public.mercado set expira = now() where vendedor = p_uid and estado = 'ativo' and expira > now(); end if;
  return t;
end $$;
revoke all on function public.mk_castigar(uuid, integer, text) from public, anon, authenticated;

create or replace function public.mk_vender(p_item jsonb, p_tipo text, p_nome text, p_slot text, p_q integer, p_nivel integer, p_n integer, p_prata bigint, p_sol integer)
returns bigint language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; un int; novo bigint; cast_ate timestamptz;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select ate into cast_ate from public.castigos where uid = u and ate > now();
  if found then raise exception 'castigo %', to_char(cast_ate at time zone 'Europe/Lisbon', 'DD/MM'); end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  if p_tipo not in ('eq','rune','seal','embr','chis','mat','key') or p_tipo is distinct from p_item ->> 't' then raise exception 'tipo'; end if;
  if p_tipo = 'key' and coalesce(p_item ->> 'k', '') !~ '^(d[1-7]|y[1-8])$' then raise exception 'item'; end if;
  if coalesce(p_prata,0) < 0 or coalesce(p_sol,0) < 0 or coalesce(p_prata,0) + coalesce(p_sol,0) <= 0 then raise exception 'preco'; end if;
  if coalesce(p_sol,0) > 0 and now() >= timestamptz '2027-01-01 00:00:00+00' then raise exception 'so_prata'; end if;
  if p_item ->> 'u' = 'safira' then raise exception 'item'; end if;
  if length(p_item::text) > 6000 then raise exception 'item'; end if;
  un := case when p_tipo = 'eq' then 1 else greatest(1, coalesce((p_item ->> 'n')::int, 1)) end;
  if coalesce(p_prata,0) < public.mk_minimo(p_item) * un then raise exception 'preco_min'; end if;
  if (select count(*) from public.mercado where vendedor = u and estado = 'ativo' and expira > now() and not (preco_sol > 0 and now() >= timestamptz '2027-01-01 00:00:00+00')) >= 10 then raise exception 'limite'; end if;
  insert into public.mercado (vendedor, vnome, item, tipo, nome, slot, q, nivel, n, preco_prata, preco_sol)
  values (u, left(f.nm, 24), p_item, p_tipo, left(coalesce(p_nome,''), 60), p_slot, greatest(0, least(9, coalesce(p_q,0))), greatest(1, coalesce(p_nivel,1)), un, coalesce(p_prata,0), coalesce(p_sol,0))
  returning id into novo;
  return novo;
end $$;

create or replace function public.mk_comprar(p_id bigint)
returns jsonb language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; r public.mercado; cast_ate timestamptz;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select ate into cast_ate from public.castigos where uid = u and ate > now();
  if found then raise exception 'castigo %', to_char(cast_ate at time zone 'Europe/Lisbon', 'DD/MM'); end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  select * into r from public.mercado where id = p_id for update;
  if not found or r.estado <> 'ativo' or r.expira <= now() or (r.preco_sol > 0 and now() >= timestamptz '2027-01-01 00:00:00+00') then raise exception 'indisponivel'; end if;
  if r.vendedor = u then raise exception 'proprio'; end if;
  if exists (select 1 from public.castigos where uid = r.vendedor and ate > now()) then raise exception 'indisponivel'; end if;
  -- no máximo 10 negócios em 24 horas entre as mesmas duas contas, nos dois sentidos
  perform pg_advisory_xact_lock(hashtext(least(u::text, r.vendedor::text) || greatest(u::text, r.vendedor::text)));
  if (select count(*) from public.mercado m where m.estado = 'vendido' and m.vendido_em > now() - interval '24 hours'
      and ((m.vendedor = r.vendedor and m.comprador = u) or (m.vendedor = u and m.comprador = r.vendedor))) >= 10 then raise exception 'par'; end if;
  update public.mercado set estado = 'vendido', comprador = u, cnome = left(f.nm, 24), vendido_em = now() where id = p_id returning * into r;
  return to_jsonb(r);
end $$;
