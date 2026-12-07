-- Alþingi: o chat de cada clã (7-12-2026)
-- Mensagens: docs com col = 'clachat/<id do clã>' e path = 'clachat/<id do clã>/<hora>_<uid>', data = {u, nm, x, t}.
-- Só os membros do clã (clans/<id>.data.mem tem o uid) leem e escrevem; cada um só escreve em seu nome.

create or replace function public.e_membro_do_cla(cla text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.docs c where c.path = 'clans/' || cla and (c.data->'mem') ? auth.uid()::text);
$$;
revoke all on function public.e_membro_do_cla(text) from public;
grant execute on function public.e_membro_do_cla(text) to authenticated;

drop policy if exists "alpingi_ler" on public.docs;
create policy "alpingi_ler" on public.docs for select to authenticated
  using (col like 'clachat/%' and public.e_membro_do_cla(split_part(col, '/', 2)));

drop policy if exists "alpingi_escrever" on public.docs;
create policy "alpingi_escrever" on public.docs for insert to authenticated
  with check (
    col like 'clachat/%'
    and owner = auth.uid()
    and path like col || '/%\_' || auth.uid()::text
    and data->>'u' = auth.uid()::text
    and length(coalesce(data->>'x', '')) between 1 and 200
    and public.e_membro_do_cla(split_part(col, '/', 2))
  );

create index if not exists docs_clachat on public.docs (col, updated_at desc) where col like 'clachat/%';

-- limpeza: mensagens com mais de 14 dias (todos os dias às 4h37)
select cron.schedule('limpar_alpingi', '37 4 * * *', $$delete from public.docs where col like 'clachat/%' and updated_at < now() - interval '14 days'$$);
