-- Min Kriger — base de dados no Supabase (30-11-2026)
-- Copia o modelo da base de dados da página da Claude: documentos guardados por caminho.
--   data/users/<uid>/min-kriger  -> gravação de cada jogador (só o próprio lê e escreve)
--   ranking/<uid>                -> ficha pública do ranking (todos leem; só o próprio escreve)
--   clans/<id>                   -> clãs (todos leem; qualquer jogador com sessão escreve, como na Claude)

create table if not exists public.docs (
  path       text primary key,
  col        text not null,
  owner      uuid default auth.uid(),
  data       jsonb not null,
  lvl        integer generated always as (
               case when jsonb_typeof(data->'lvl') = 'number' then floor((data->>'lvl')::numeric)::integer end
             ) stored,
  updated_at timestamptz not null default now(),
  constraint docs_col_certo check (col = regexp_replace(path, '/[^/]+$', ''))
);

create index if not exists docs_col_lvl on public.docs (col, lvl desc);

alter table public.docs enable row level security;

drop policy if exists "ler" on public.docs;
create policy "ler" on public.docs for select
  using (col in ('ranking', 'clans') or col = 'data/users/' || auth.uid()::text);

drop policy if exists "criar" on public.docs;
create policy "criar" on public.docs for insert to authenticated
  with check (
    (col = 'ranking' and path = 'ranking/' || auth.uid()::text)
    or (col = 'clans')
    or (col = 'data/users/' || auth.uid()::text)
  );

drop policy if exists "mudar" on public.docs;
create policy "mudar" on public.docs for update to authenticated
  using (
    (col = 'ranking' and path = 'ranking/' || auth.uid()::text)
    or (col = 'clans')
    or (col = 'data/users/' || auth.uid()::text)
  )
  with check (
    (col = 'ranking' and path = 'ranking/' || auth.uid()::text)
    or (col = 'clans')
    or (col = 'data/users/' || auth.uid()::text)
  );

drop policy if exists "apagar" on public.docs;
create policy "apagar" on public.docs for delete to authenticated
  using (col = 'clans' or col = 'data/users/' || auth.uid()::text);

-- a data de alteração atualiza-se sozinha
create or replace function public.docs_touch() returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists docs_touch on public.docs;
create trigger docs_touch before update on public.docs for each row execute function public.docs_touch();

-- permissões da tabela (os projetos novos não as dão sozinhos; as regras acima continuam a mandar)
grant select on public.docs to anon, authenticated;
grant insert, update, delete on public.docs to authenticated;
