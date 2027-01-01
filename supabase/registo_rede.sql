-- 01-01-2027 (pedido do Mestre): não deixar criar uma conta nova numa rede (IP) onde já há uma conta.
-- Aplicado a 01-01-2027 (migração registo_rede). O Mestre tem de ligar a função no painel do Supabase:
--   Authentication → Hooks → Before User Created → Postgres → public.registo_rede
-- Conta como «já há conta»: uma sessão nessa rede nos últimos 30 dias, ou um registo confirmado nos últimos 30 dias, ou 2 registos por confirmar em 24 h
-- (deixa repetir uma vez quem se enganou no email). Nos IPv6 vale a rede /64, que é a da casa.
-- Libertar uma pessoa da mesma casa (só no painel):  select public.rede_libertar('email@dela');
create table if not exists public.registos_rede (
  id bigint generated always as identity primary key,
  h text not null,      -- rede, cifrada com o sal (nunca o endereço em claro)
  e text not null,      -- email, cifrado com o sal
  t timestamptz not null default now()
);
create index if not exists registos_rede_h on public.registos_rede (h, t);
create table if not exists public.rede_livre (e text primary key, t timestamptz not null default now());
create table if not exists public.rede_cfg (sal text not null);
insert into public.rede_cfg (sal) select replace(gen_random_uuid()::text || gen_random_uuid()::text, '-', '') where not exists (select 1 from public.rede_cfg);
alter table public.registos_rede enable row level security;
alter table public.rede_livre enable row level security;
alter table public.rede_cfg enable row level security;
-- de propósito sem políticas nem grants
revoke all on table public.registos_rede, public.rede_livre, public.rede_cfg from public, anon, authenticated;

create or replace function public.rede_cifra(p text) returns text
language sql stable security definer set search_path = public as $$
  select encode(sha256(convert_to((select sal from public.rede_cfg limit 1) || lower(trim(p)), 'UTF8')), 'hex')
$$;
create or replace function public.rede_de(p inet) returns inet
language sql immutable set search_path = public as $$
  select case when family(p) = 6 then network(set_masklen(p, 64))::inet else host(p)::inet end
$$;

create or replace function public.registo_rede(event jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare rede inet; rh text; eh text; ocupada boolean;
begin
  rede := public.rede_de((event -> 'metadata' ->> 'ip_address')::inet);
  if rede is null then return '{}'::jsonb; end if;
  rh := public.rede_cifra(rede::text); eh := public.rede_cifra(coalesce(event -> 'user' ->> 'email', ''));
  delete from public.registos_rede where t < now() - interval '30 days';
  if exists (select 1 from public.rede_livre where e = eh) then return '{}'::jsonb; end if;
  select exists (select 1 from auth.sessions s where s.ip is not null and public.rede_de(s.ip) = rede and coalesce(s.updated_at, s.created_at) > now() - interval '30 days')
      or exists (select 1 from public.registos_rede r join auth.users u on public.rede_cifra(u.email) = r.e where r.h = rh and u.email_confirmed_at is not null)
      or (select count(*) from public.registos_rede r where r.h = rh and r.t > now() - interval '24 hours') >= 2
    into ocupada;
  if ocupada then return jsonb_build_object('error', jsonb_build_object('http_code', 403, 'message', 'rede_ocupada')); end if;
  insert into public.registos_rede (h, e) values (rh, eh);
  return '{}'::jsonb;
exception when others then
  raise warning 'registo_rede: %', sqlerrm; -- uma falha aqui nunca pode fechar os registos todos
  return '{}'::jsonb;
end $$;

create or replace function public.rede_libertar(p_email text) returns boolean
language sql security definer set search_path = public as $$
  insert into public.rede_livre (e) values (public.rede_cifra(p_email)) on conflict do nothing; select true;
$$;
revoke all on function public.rede_cifra(text), public.rede_de(inet), public.registo_rede(jsonb), public.rede_libertar(text) from public, anon, authenticated;
grant usage on schema public to supabase_auth_admin;
grant execute on function public.registo_rede(jsonb) to supabase_auth_admin;
