-- 01-01-2027 (pedido do Mestre): sem prémio de recomendação entre contas que usaram a mesma rede, ou se uma delas estiver bloqueada.
-- Aplicado a 01-01-2027 (migração refs_rede), depois de publicar o jogo que trata o erro ref_rede (refTick).
-- 02-01-2027 (migração refs_livre): recomendados que o Mestre confirmou serem outra pessoa dão prémio mesmo na mesma rede.
--   Juntar alguém (só no painel):  insert into public.refs_livre (uid) select id from auth.users where raw_user_meta_data ->> 'username' = '…';
create table if not exists public.refs_livre (uid uuid primary key references auth.users(id) on delete cascade, t timestamptz not null default now());
alter table public.refs_livre enable row level security;
revoke all on table public.refs_livre from public, anon, authenticated;
create or replace function public.refs_rede() returns trigger
language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); r uuid;
begin
  if u is null then return new; end if; -- postos pelo Mestre no painel
  r := split_part(substr(new.path, 6), '_', 1)::uuid;
  if exists (select 1 from auth.users where id in (u, r) and banned_until > now()) then raise exception 'ref_rede'; end if;
  if exists (select 1 from public.refs_livre where uid = u) then return new; end if;
  if exists (select 1 from auth.sessions a join auth.sessions b on public.rede_de(a.ip) = public.rede_de(b.ip) where a.user_id = u and b.user_id = r and a.ip is not null)
     or exists (select 1 from public.registos_rede a join public.registos_rede b on a.h = b.h join auth.users ua on ua.id = u join auth.users ub on ub.id = r
                where a.e = public.rede_cifra(ua.email) and b.e = public.rede_cifra(ub.email))
  then raise exception 'ref_rede'; end if;
  return new;
end $$;
revoke all on function public.refs_rede() from public, anon, authenticated;
drop trigger if exists refs_rede on public.docs;
create trigger refs_rede before insert on public.docs for each row when (new.col = 'refs') execute function public.refs_rede();
