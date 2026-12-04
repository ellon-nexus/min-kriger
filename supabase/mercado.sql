-- Min Kriger — Mercado negro (4-12-2026)
-- Os jogadores vendem itens uns aos outros por prata, Pedras do Sol ou as duas. Sem taxa. Nível 20 para vender e comprar.
-- Tudo passa por funções (security definer): a tabela não se escreve diretamente, para que cada anúncio só possa ser comprado uma vez.
--
-- Estados: ativo -> vendido (alguém comprou) | cancelado (o vendedor tirou). Um anúncio ativo com expira < now() conta como expirado.
-- O jogo de cada jogador recolhe o que lhe toca e marca: pago (o vendedor recebeu o dinheiro), recolhido (o vendedor recebeu o item de volta),
-- entregue (o comprador recebeu o item).

create table if not exists public.mercado (
  id          bigserial primary key,
  vendedor    uuid not null,
  vnome       text not null default '',
  comprador   uuid,
  cnome       text,
  item        jsonb not null,
  tipo        text not null,             -- eq, rune, seal, embr, chis, mat
  nome        text not null default '',  -- nome do item, para procurar
  slot        text,                      -- peça: elmo, arma, ...
  q           integer not null default 0,
  nivel       integer not null default 1,
  n           integer not null default 1,
  preco_prata bigint  not null default 0 check (preco_prata >= 0 and preco_prata <= 100000000),
  preco_sol   integer not null default 0 check (preco_sol >= 0 and preco_sol <= 100000),
  estado      text not null default 'ativo' check (estado in ('ativo','vendido','cancelado')),
  criado      timestamptz not null default now(),
  expira      timestamptz not null default now() + interval '3 days',
  vendido_em  timestamptz,
  pago        boolean not null default false,
  recolhido   boolean not null default false,
  entregue    boolean not null default false,
  check (preco_prata + preco_sol > 0)
);
create index if not exists mercado_ativos on public.mercado (estado, expira) where estado = 'ativo';
create index if not exists mercado_vendedor on public.mercado (vendedor);
create index if not exists mercado_comprador on public.mercado (comprador);

alter table public.mercado enable row level security;
drop policy if exists "mercado_ler" on public.mercado;
create policy "mercado_ler" on public.mercado for select to authenticated
  using ((estado = 'ativo' and expira > now()) or vendedor = auth.uid() or comprador = auth.uid());
grant select on public.mercado to authenticated;
revoke insert, update, delete on public.mercado from anon, authenticated;

-- nível e nome do jogador, tirados da ficha do ranking
create or replace function public.mk_ficha(u uuid, out lvl integer, out nm text)
language sql stable security definer set search_path = public as $$
  select coalesce(d.lvl, 0), coalesce(d.data->>'nm', '') from public.docs d where d.path = 'ranking/' || u::text
$$;

create or replace function public.mk_vender(p_item jsonb, p_tipo text, p_nome text, p_slot text, p_q integer, p_nivel integer, p_n integer, p_prata bigint, p_sol integer)
returns bigint language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); f record; novo bigint;
begin
  if u is null then raise exception 'sem_sessao'; end if;
  select * into f from public.mk_ficha(u);
  if coalesce(f.lvl, 0) < 20 then raise exception 'nivel'; end if;
  if p_tipo not in ('eq','rune','seal','embr','chis','mat') then raise exception 'tipo'; end if;
  if coalesce(p_prata,0) < 0 or coalesce(p_sol,0) < 0 or coalesce(p_prata,0) + coalesce(p_sol,0) <= 0 then raise exception 'preco'; end if;
  if p_item ->> 'u' = 'safira' then raise exception 'item'; end if;
  if length(p_item::text) > 6000 then raise exception 'item'; end if;
  if (select count(*) from public.mercado where vendedor = u and estado = 'ativo' and expira > now()) >= 10 then raise exception 'limite'; end if;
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
  if not found or r.estado <> 'ativo' or r.expira <= now() then raise exception 'indisponivel'; end if;
  if r.vendedor = u then raise exception 'proprio'; end if;
  update public.mercado set estado = 'vendido', comprador = u, cnome = left(f.nm, 24), vendido_em = now() where id = p_id returning * into r;
  return to_jsonb(r);
end $$;

create or replace function public.mk_cancelar(p_id bigint)
returns boolean language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid();
begin
  update public.mercado set estado = 'cancelado' where id = p_id and vendedor = u and estado = 'ativo';
  return found;
end $$;

-- marca o que o jogo já entregou ao jogador: 'pago', 'recolhido' (vendedor) ou 'entregue' (comprador)
create or replace function public.mk_fechar(p_id bigint, p_o text)
returns boolean language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid();
begin
  if p_o = 'pago' then
    update public.mercado set pago = true where id = p_id and vendedor = u and estado = 'vendido';
  elsif p_o = 'recolhido' then
    update public.mercado set recolhido = true, estado = 'cancelado' where id = p_id and vendedor = u and (estado = 'cancelado' or (estado = 'ativo' and expira <= now()));
  elsif p_o = 'entregue' then
    update public.mercado set entregue = true where id = p_id and comprador = u and estado = 'vendido';
  else
    return false;
  end if;
  return found;
end $$;

revoke all on function public.mk_ficha(uuid) from public, anon, authenticated;
grant execute on function public.mk_vender(jsonb, text, text, text, integer, integer, integer, bigint, integer) to authenticated;
grant execute on function public.mk_comprar(bigint) to authenticated;
grant execute on function public.mk_cancelar(bigint) to authenticated;
grant execute on function public.mk_fechar(bigint, text) to authenticated;
revoke execute on function public.mk_vender(jsonb, text, text, text, integer, integer, integer, bigint, integer) from anon;
revoke execute on function public.mk_comprar(bigint) from anon;
revoke execute on function public.mk_cancelar(bigint) from anon;
revoke execute on function public.mk_fechar(bigint, text) from anon;

-- Suporte: capturas de ecrã (4-12-2026). Cada imagem fica em supimg/<pedido>_<n>; só o próprio jogador as lê e cria.
drop policy if exists "supimg_ler" on public.docs;
create policy "supimg_ler" on public.docs for select to authenticated
  using (col = 'supimg' and owner = auth.uid());
drop policy if exists "supimg_criar" on public.docs;
create policy "supimg_criar" on public.docs for insert to authenticated
  with check (col = 'supimg' and owner = auth.uid() and path like 'supimg/' || auth.uid()::text || '\_%'
    and length(data::text) < 400000
    and exists (select 1 from public.docs p where p.path = 'suporte/' || regexp_replace(substr(docs.path, 8), '_[0-9]+$', '') and p.owner = auth.uid()));

-- Avisos a correr no topo do jogo (4-12-2026): um só documento, avisos/geral, que todos leem e só a equipa muda (pelo SQL).
drop policy if exists "avisos_ler" on public.docs;
create policy "avisos_ler" on public.docs for select using (col = 'avisos');
