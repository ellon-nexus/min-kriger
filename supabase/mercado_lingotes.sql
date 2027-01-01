-- 01-01-2027 (pedido do Mestre): preços em lingotes de prata no mercado negro. Aplicado a 01-01-2027 (migração mercado_lingotes). mk_comprar passa a ser esta (substitui a de mercado_castigos.sql).
-- preco_ling > 0 = só se paga com lingotes já feitos. preco_prata guarda na mesma o valor em prata (1 lingote = 10 000): serve para o mínimo, para ordenar,
-- e para um jogo antigo ainda aberto, que mostra a prata, não consegue comprar (recebe «já não está à venda» e fica com a prata) e, se for o vendedor, recebe a prata.
alter table public.mercado add column if not exists preco_ling integer not null default 0 check (preco_ling >= 0 and preco_ling <= 10000);

-- igual à de mercado_castigos.sql, mais a linha do lingote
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
  if r.preco_ling <> coalesce(nullif(current_setting('mk.ling', true), '')::int, 0) then raise exception 'indisponivel'; end if;
  if r.vendedor = u then raise exception 'proprio'; end if;
  if exists (select 1 from public.castigos where uid = r.vendedor and ate > now()) then raise exception 'indisponivel'; end if;
  -- no máximo 10 negócios em 24 horas entre as mesmas duas contas, nos dois sentidos
  perform pg_advisory_xact_lock(hashtext(least(u::text, r.vendedor::text) || greatest(u::text, r.vendedor::text)));
  if (select count(*) from public.mercado m where m.estado = 'vendido' and m.vendido_em > now() - interval '24 hours'
      and ((m.vendedor = r.vendedor and m.comprador = u) or (m.vendedor = u and m.comprador = r.vendedor))) >= 10 then raise exception 'par'; end if;
  update public.mercado set estado = 'vendido', comprador = u, cnome = left(f.nm, 24), vendido_em = now() where id = p_id returning * into r;
  return to_jsonb(r);
end $$;

create or replace function public.mk_comprar_ling(p_id bigint, p_ling integer)
returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if coalesce(p_ling, 0) < 1 or p_ling > 10000 then raise exception 'preco'; end if;
  perform set_config('mk.ling', p_ling::text, true);
  return public.mk_comprar(p_id);
end $$;

create or replace function public.mk_vender_ling(p_item jsonb, p_tipo text, p_nome text, p_slot text, p_q integer, p_nivel integer, p_n integer, p_ling integer)
returns bigint language plpgsql security definer set search_path = public as $$
declare novo bigint;
begin
  if coalesce(p_ling, 0) < 1 or p_ling > 10000 then raise exception 'preco'; end if;
  novo := public.mk_vender(p_item, p_tipo, p_nome, p_slot, p_q, p_nivel, p_n, p_ling::bigint * 10000, 0);
  update public.mercado set preco_ling = p_ling where id = novo;
  return novo;
end $$;
revoke all on function public.mk_comprar_ling(bigint, integer) from public, anon;
revoke all on function public.mk_vender_ling(jsonb, text, text, text, integer, integer, integer, integer) from public, anon;
grant execute on function public.mk_comprar_ling(bigint, integer) to authenticated;
grant execute on function public.mk_vender_ling(jsonb, text, text, text, integer, integer, integer, integer) to authenticated;
