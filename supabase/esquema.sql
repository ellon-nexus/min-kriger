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

-- Suporte (2-12-2026): cada jogador cria pedidos em suporte/<uid>_<hora> e só vê os seus.
-- As respostas da equipa são escritas com a chave de serviço (painel do Supabase ou a Claude), no campo data.resp.
drop policy if exists "suporte_ler" on public.docs;
create policy "suporte_ler" on public.docs for select to authenticated
  using (col = 'suporte' and owner = auth.uid());
drop policy if exists "suporte_criar" on public.docs;
create policy "suporte_criar" on public.docs for insert to authenticated
  with check (col = 'suporte' and owner = auth.uid() and path like 'suporte/' || auth.uid()::text || '\_%'
              and length(data::text) < 6000);

-- Recomendações (2-12-2026): refs/<uid de quem recomendou>_<uid do recomendado>, criado pelo recomendado ao chegar ao nível 10.
-- Uma recomendação por jogador, ninguém se recomenda a si próprio, e o recomendado tem de estar no nível 10 no ranking.
create unique index if not exists docs_refs_um_por_jogador on public.docs ((split_part(path,'_',2))) where col = 'refs';
drop policy if exists "refs_ler" on public.docs;
create policy "refs_ler" on public.docs for select to authenticated
  using (col = 'refs' and (path like 'refs/' || auth.uid()::text || '\_%' or path like 'refs/%\_' || auth.uid()::text));
drop policy if exists "refs_criar" on public.docs;
create policy "refs_criar" on public.docs for insert to authenticated
  with check (col = 'refs' and owner = auth.uid()
    and path like 'refs/%\_' || auth.uid()::text
    and split_part(substr(path, 6), '_', 1) <> auth.uid()::text
    and exists (select 1 from public.docs r where r.path = 'ranking/' || auth.uid()::text and r.lvl >= 10)
    and length(data::text) < 500);

-- Limpeza de contas (2-12-2026): contas paradas no nível 10–11 e sem atividade há 6 meses são apagadas todos os dias às 4h17 (pg_cron),
-- e o email (guardado só como sha256) fica em public.emails_bloqueados; o gatilho recusar_email_bloqueado impede nova conta com ele.
-- Ver a migração "limpeza_contas_e_emails_bloqueados" no projeto Supabase para o código completo.
