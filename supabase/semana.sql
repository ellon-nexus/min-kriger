-- 12-12-2026: prémios da honra semanal. Domingo às 23h59 (UTC) guarda o top 3 da semana em docs 'semana/<wk>'.
-- wk = semanas desde segunda 5-1-2026 (igual a wkId no jogo). Só entra quem ganhou honra (hw > 0) nessa semana.
create or replace function public.fechar_semana() returns void
language plpgsql security definer set search_path = public as $$
declare w int := floor((extract(epoch from now())*1000 - 1767571200000) / 604800000);
begin
  insert into docs(path, col, owner, data)
  values ('semana/'||w, 'semana', null, jsonb_build_object('wk', w, 't', (extract(epoch from now())*1000)::bigint, 'top', coalesce((
    select jsonb_agg(jsonb_build_object('u', u, 'nm', nm, 'hw', hw) order by hw desc)
    from (select split_part(path,'/',2) u, data->>'nm' nm, (data->>'hw')::int hw
          from docs where col='ranking' and (data->>'wk')::int = w and coalesce((data->>'hw')::int,0) > 0
          order by (data->>'hw')::int desc, updated_at asc limit 3) t), '[]'::jsonb)))
  on conflict (path) do update set data = excluded.data, updated_at = now();
end $$;
revoke all on function public.fechar_semana() from public, anon, authenticated;
drop policy if exists semana_ler on docs;
create policy semana_ler on docs for select using (col = 'semana');
select cron.unschedule('fechar_semana') where exists (select 1 from cron.job where jobname='fechar_semana');
select cron.schedule('fechar_semana', '59 23 * * 0', 'select public.fechar_semana()');
