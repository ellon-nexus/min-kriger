-- 16-12-2026: temporadas de Holmgang = estações do ano. Inverno desde 21-12, Primavera 20-3, Verão 21-6, Outono 23-9 (00:00 UTC).
-- Temporada 0 = «Outono de 2026» (16-12 a 21-12-2026). Igual a seasonStart/seasonId no jogo.
-- Todos os dias às 00:05 UTC: se a temporada anterior ainda não tem 'temporada/<n>', grava os 3 primeiros da honra dessa temporada
-- (documentos do ranking com hs = n; sem hs conta como 0). O jogo (stTick) dá o título e o prémio ao 1.º.
create or replace function public.temporada_inicio(i int) returns timestamptz
language sql immutable as $$
  select case when i <= 0 then timestamptz '2026-12-16 09:00+00'
    else (case (i-1) % 4
      when 0 then make_timestamptz(2026 + (i-1)/4, 12, 21, 0, 0, 0, 'UTC')
      when 1 then make_timestamptz(2027 + (i-1)/4, 3, 20, 0, 0, 0, 'UTC')
      when 2 then make_timestamptz(2027 + (i-1)/4, 6, 21, 0, 0, 0, 'UTC')
      else        make_timestamptz(2027 + (i-1)/4, 9, 23, 0, 0, 0, 'UTC') end) end $$;
create or replace function public.fechar_temporada() returns void
language plpgsql security definer set search_path = public as $$
declare cur int := 0; pv int;
begin
  while public.temporada_inicio(cur + 1) <= now() loop cur := cur + 1; end loop;
  pv := cur - 1;
  if pv < 0 or exists (select 1 from docs where path = 'temporada/'||pv) then return; end if;
  insert into docs(path, col, owner, data)
  values ('temporada/'||pv, 'temporada', null, jsonb_build_object('s', pv, 't', (extract(epoch from now())*1000)::bigint, 'top', coalesce((
    select jsonb_agg(jsonb_build_object('u', u, 'nm', nm, 'h', h) order by h desc)
    from (select split_part(path,'/',2) u, data->>'nm' nm, (data->>'honra')::int h
          from docs where col='ranking' and coalesce((data->>'hs')::int, 0) = pv and coalesce((data->>'honra')::int, 0) > 1000
          order by (data->>'honra')::int desc, updated_at asc limit 3) t), '[]'::jsonb)));
end $$;
revoke all on function public.fechar_temporada() from public, anon, authenticated;
drop policy if exists temporada_ler on docs;
create policy temporada_ler on docs for select using (col = 'temporada');
select cron.unschedule('fechar_temporada') where exists (select 1 from cron.job where jobname='fechar_temporada');
select cron.schedule('fechar_temporada', '5 0 * * *', 'select public.fechar_temporada()');
