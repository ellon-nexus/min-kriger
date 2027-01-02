-- 02-01-2027 (pedido do Mestre): nomes que krigers e clãs não podem usar. O servidor decide; o jogo só diz «esse nome não é permitido», sem dizer a palavra.
-- POR APLICAR: depois de publicar a versão do jogo com nome_estado.
-- A LISTA NÃO ESTÁ AQUI, de propósito (este repositório é público): vive só na tabela nomes_proibidos.
--   modo 'tudo' = o nome inteiro; 'palavra' = palavra isolada ou o nome inteiro; 'meio' = em qualquer sítio do nome. k sempre em minúsculas, sem acentos, espaços nem sinais.
--   Juntar:  insert into public.nomes_proibidos values ('palavra', 'meio', 'insulto');   Tirar:  delete from public.nomes_proibidos where k = '…';
--   O grupo 'deuses' só vale para krigers, não para clãs, e tem texto próprio no jogo.
--   Depois de mexer na lista:  select * from public.nomes_rever();
--   Testar:  select public.nome_motivo('Nome a testar');   (nulo = permitido)
create table if not exists public.nomes_proibidos (k text not null, modo text not null check (modo in ('tudo','palavra','meio')), grupo text not null, primary key (k, modo));
alter table public.nomes_proibidos enable row level security;
revoke all on table public.nomes_proibidos from public, anon, authenticated;

create or replace function public.nome_motivo(p text) returns text
language plpgsql stable security definer set search_path = public as $$
declare t text := translate(lower(coalesce(p, '')), 'áàâãäåéèêëíìîïóòôõöøúùûüçñýÿ', 'aaaaaaeeeeiiiioooooouuuucnyy');
  ks text[]; ps text[]; g text;
begin
  -- endereços, emails e telefones
  if t ~ '(https?:|www\.|[[:alnum:]]@[[:alnum:]]|\.(com|pt|net|org|br|gg|io|xyz|ru|info)([^[:alnum:]]|$))' or regexp_replace(t, '[ .()+-]', '', 'g') ~ '[0-9]{9}' then return 'contacto'; end if;
  -- sem letras, ou sempre a mesma letra
  if regexp_replace(t, '[^[:alnum:]]|[0-9]', '', 'g') = '' or regexp_replace(t, '[^[:alnum:]]', '', 'g') ~ '^(.)\1{2,}$' then return 'vazio'; end if;
  -- o nome sem sinais: como está, com números a fazer de letras (4dm1n), e sem letras repetidas
  ks := array[regexp_replace(t, '[^[:alnum:]]', '', 'g'), regexp_replace(translate(t, '4310578@$!', 'aeiostbasi'), '[^[:alnum:]]', '', 'g'), regexp_replace(translate(t, '4310578@$!', 'aelostbasi'), '[^[:alnum:]]', '', 'g')];
  ks := ks || regexp_replace(ks[1], '(.)\1+', '\1', 'g') || regexp_replace(ks[2], '(.)\1+', '\1', 'g');
  select grupo into g from public.nomes_proibidos b where b.modo = 'meio' and exists (select 1 from unnest(ks) x where position(b.k in x) > 0) limit 1;
  if g is not null then return g; end if;
  select array_agg(distinct y) into ps from (
    select w from regexp_split_to_table(t, '[^[:alnum:]]+') w union select regexp_replace(w, '[0-9]+', '', 'g') from regexp_split_to_table(t, '[^[:alnum:]]+') w
    union select w from regexp_split_to_table(translate(t, '4310578@$!', 'aeiostbasi'), '[^[:alnum:]]+') w
    union select regexp_replace(w, '(.)\1{2,}', '\1', 'g') from regexp_split_to_table(t, '[^[:alnum:]]+') w
    union select unnest(ks[1:3]) union select regexp_replace(ks[1], '[0-9]+', '', 'g')) z(y) where y <> '';
  select grupo into g from public.nomes_proibidos b where b.modo = 'palavra' and b.k = any(ps) limit 1;
  if g is not null then return g; end if;
  select grupo into g from public.nomes_proibidos b where b.modo = 'tudo' and b.k in (ks[1], ks[2], ks[3], regexp_replace(ks[1], '[0-9]+$', '')) limit 1;
  return g;
end $$;
revoke all on function public.nome_motivo(text) from public, anon, authenticated;

create or replace function public.nome_estado(p text) returns text
language sql stable security definer set search_path = public as $$
  select case when public.nome_motivo(p) = 'deuses' then 'deus' when public.nome_motivo(p) is not null then 'proibido'
    when exists (select 1 from public.nomes where k = public.nome_chave(p) and uid is distinct from auth.uid()) then 'ocupado' else 'livre' end
$$;
revoke all on function public.nome_estado(text) from public, anon;
grant execute on function public.nome_estado(text) to authenticated;

create or replace function public.docs_nome() returns trigger
language plpgsql security definer set search_path = public as $$
declare dono uuid := split_part(new.path, '/', 2)::uuid; c text := public.nome_chave(new.data ->> 'nm'); u uuid; m text;
begin
  -- mudanças feitas pelo próprio servidor (épocas, prémios) não mexem nos nomes
  if auth.uid() is distinct from dono or c is null then return new; end if;
  m := public.nome_motivo(new.data ->> 'nm');
  if m = 'deuses' then raise exception 'nome_deus'; elsif m is not null then raise exception 'nome_proibido'; end if;
  insert into public.nomes (k, uid) values (c, dono) on conflict (k) do nothing;
  select uid into u from public.nomes where k = c;
  if u is distinct from dono then raise exception 'nome_ocupado'; end if;
  delete from public.nomes where uid = dono and k <> c;
  return new;
end $$;

create or replace function public.docs_nome_cla() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then return new; end if;
  if tg_op = 'UPDATE' and new.data ->> 'nm' is not distinct from old.data ->> 'nm' and new.data ->> 'tag' is not distinct from old.data ->> 'tag' then return new; end if;
  -- os clãs podem ter nomes de deuses
  if coalesce(public.nome_motivo(new.data ->> 'nm'), 'deuses') <> 'deuses' or (coalesce(new.data ->> 'tag', '') <> '' and coalesce(public.nome_motivo(new.data ->> 'tag'), 'deuses') <> 'deuses') then raise exception 'nome_proibido'; end if;
  return new;
end $$;
revoke all on function public.docs_nome_cla() from public, anon, authenticated;
drop trigger if exists docs_nome_cla on public.docs;
create trigger docs_nome_cla before insert or update on public.docs for each row when (new.col = 'clans') execute function public.docs_nome_cla();

-- Quem tem um nome em conflito (proibido ou de outra conta) fica escondido do ranking e do Holmgang (data.hid) até mudar. A ficha não se apaga: a honra, as ligas e os prémios contam na mesma.
-- Ao mudar de nome, o jogo grava a ficha inteira outra vez e o hid desaparece. Correr depois de mexer na lista:  select * from public.nomes_rever();
create or replace function public.nomes_rever() returns table (kriger text, escondido boolean)
language sql set search_path = public as $$
  with e as (select d.path, d.data ->> 'nm' nm, coalesce((d.data ->> 'hid')::boolean, false) era,
      (public.nome_motivo(d.data ->> 'nm') is not null or exists (select 1 from public.nomes n where n.k = public.nome_chave(d.data ->> 'nm') and n.uid is distinct from split_part(d.path, '/', 2)::uuid)) e
    from public.docs d where d.col = 'ranking')
  update public.docs d set data = case when e.e then d.data || '{"hid":true}' else d.data - 'hid' end from e where d.path = e.path and e.e <> e.era returning e.nm, e.e
$$;
revoke all on function public.nomes_rever() from public, anon, authenticated;
