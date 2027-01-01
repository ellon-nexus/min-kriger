-- 01-01-2027: o mercado negro passa a aceitar as chaves das masmorras e da Árvore (tipo 'key').
-- POR APLICAR: só quando a versão do jogo com as chaves for publicada (ver HISTORICO.md, «Chaves»).
-- Igual a mk_vender de mercado_prata.sql, com mais um tipo e uma chave conhecida.
create or replace function public.mk_vender(p_item jsonb, p_tipo text, p_nome text, p_slot text, p_q integer, p_nivel integer, p_n integer, p_prata bigint, p_sol integer)
returns bigint language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; novo bigint;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  if p_tipo not in ('eq','rune','seal','embr','chis','mat','key') then raise exception 'tipo'; end if;
  if p_tipo = 'key' and coalesce(p_item ->> 'k', '') !~ '^(d[1-7]|y[1-8])$' then raise exception 'item'; end if;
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
