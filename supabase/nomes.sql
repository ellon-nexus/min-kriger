-- 01-01-2027 (pedido do Mestre): cada nome de kriger só pode ter um dono. O jogo já avisava ao criar e ao mudar de nome; agora é o servidor que manda.
-- POR APLICAR: depois de publicar a versão do jogo com nameForce.
-- Quem chegou primeiro (conta mais antiga) fica com o nome. Aos outros, a ficha do ranking é recusada («nome_ocupado») e o jogo obriga a escolher outro, de graça.
-- Maiúsculas, acentos, espaços e sinais não contam: «Papa selos», «papa_selos» e «PapaSelos» são o mesmo nome.
create or replace function public.nome_chave(p text) returns text
language sql immutable set search_path = public as $$
  select coalesce(nullif(regexp_replace(t, '[^[:alnum:]]', '', 'g'), ''), nullif(trim(t), ''))
  from (select translate(lower(p), 'áàâãäåéèêëíìîïóòôõöøúùûüçñýÿ', 'aaaaaaeeeeiiiioooooouuuucnyy') t) x
$$;

create table if not exists public.nomes (
  k text primary key,
  uid uuid references auth.users(id) on delete cascade, -- nulo = nome reservado (krigers da aldeia)
  t timestamptz not null default now()
);
alter table public.nomes enable row level security;
-- de propósito sem políticas nem grants
revoke all on table public.nomes from public, anon, authenticated;

insert into public.nomes (k, uid) select public.nome_chave(n), null from unnest(array['Torvald', 'Hallveig', 'Ulfgar', 'Brynja', 'Skarde', 'Ingrun', 'Hakon Ferreiro', 'Rannveig', 'Svein', 'Gudrun', 'Olvir', 'Asgerd', 'Kolbein', 'Vigdis', 'Thorgrim', 'Eydis', 'Ragnvald', 'Hild', 'Steinar', 'Jorunn', 'Grimkel', 'Ottar', 'Sæunn', 'Ketilbjørn', 'Alfhild', 'Hrolf', 'Bergthora', 'Egil Barba-Rija', 'Thordis', 'Sigmund Corvo']) n on conflict do nothing;
insert into public.nomes (k, uid)
  select public.nome_chave(d.data ->> 'nm'), a.id from public.docs d join auth.users a on d.path = 'ranking/' || a.id::text
  where d.col = 'ranking' and public.nome_chave(d.data ->> 'nm') is not null order by a.created_at
  on conflict do nothing;

create or replace function public.docs_nome() returns trigger
language plpgsql security definer set search_path = public as $$
declare dono uuid := split_part(new.path, '/', 2)::uuid; c text := public.nome_chave(new.data ->> 'nm'); u uuid;
begin
  -- mudanças feitas pelo próprio servidor (épocas, prémios) não mexem nos nomes
  if auth.uid() is distinct from dono or c is null then return new; end if;
  insert into public.nomes (k, uid) values (c, dono) on conflict (k) do nothing;
  select uid into u from public.nomes where k = c;
  if u is distinct from dono then raise exception 'nome_ocupado'; end if;
  delete from public.nomes where uid = dono and k <> c;
  return new;
end $$;
drop trigger if exists docs_nome on public.docs;
create trigger docs_nome before insert or update on public.docs for each row when (new.col = 'ranking') execute function public.docs_nome();
revoke all on function public.docs_nome() from public, anon, authenticated;

create or replace function public.nome_livre(p text) returns boolean
language sql stable security definer set search_path = public as $$
  select not exists (select 1 from public.nomes where k = public.nome_chave(p) and uid is distinct from auth.uid())
$$;
revoke all on function public.nome_livre(text) from public, anon;
grant execute on function public.nome_livre(text) to authenticated;
