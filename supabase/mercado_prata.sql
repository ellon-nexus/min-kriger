-- 28-12-2026 (decisão do Mestre): a partir de 1-1-2027 o mercado negro é só a prata. Até lá nada muda.
-- Os anúncios com preço em Pedras deixam de se poder comprar e o jogo do dono recolhe o item. Data igual a MKP_T no index.html.

create or replace function public.mk_vender(p_item jsonb, p_tipo text, p_nome text, p_slot text, p_q integer, p_nivel integer, p_n integer, p_prata bigint, p_sol integer)
returns bigint language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; novo bigint;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  if p_tipo not in ('eq','rune','seal','embr','chis','mat') then raise exception 'tipo'; end if;
  if coalesce(p_prata,0) < 0 or coalesce(p_sol,0) < 0 or coalesce(p_prata,0) + coalesce(p_sol,0) <= 0 then raise exception 'preco'; end if;
  if coalesce(p_sol,0) > 0 and now() >= timestamptz '2027-01-01 00:00:00+00' then raise exception 'so_prata'; end if;
  if p_item ->> 'u' = 'safira' then raise exception 'item'; end if;
  if length(p_item::text) > 6000 then raise exception 'item'; end if;
  if (select count(*) from public.mercado where vendedor = u and estado = 'ativo' and expira > now() and not (preco_sol > 0 and now() >= timestamptz '2027-01-01 00:00:00+00')) >= 10 then raise exception 'limite'; end if;
  insert into public.mercado (vendedor, vnome, item, tipo, nome, slot, q, nivel, n, preco_prata, preco_sol)
  values (u, left(f.nm, 24), p_item, p_tipo, left(coalesce(p_nome,''), 60), p_slot, greatest(0, least(9, coalesce(p_q,0))), greatest(1, coalesce(p_nivel,1)), greatest(1, coalesce(p_n,1)), coalesce(p_prata,0), coalesce(p_sol,0))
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
  update public.mercado set estado = 'vendido', comprador = u, cnome = left(f.nm, 24), vendido_em = now() where id = p_id returning * into r;
  return to_jsonb(r);
end $$;

create or replace function public.mk_fechar(p_id bigint, p_o text)
returns boolean language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid();
begin
  if p_o = 'pago' then
    update public.mercado set pago = true where id = p_id and vendedor = u and estado = 'vendido';
  elsif p_o = 'recolhido' then
    update public.mercado set recolhido = true, estado = 'cancelado' where id = p_id and vendedor = u and (estado = 'cancelado' or (estado = 'ativo' and (expira <= now() or (preco_sol > 0 and now() >= timestamptz '2027-01-01 00:00:00+00'))));
  elsif p_o = 'entregue' then
    update public.mercado set entregue = true where id = p_id and comprador = u and estado = 'vendido';
  else
    return false;
  end if;
  return found;
end $$;
