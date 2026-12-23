-- 23-12-2026: evento «O Jarl chama guerreiros». Só devolve o número de recrutas (nível 10) durante o evento, sem nomes.
-- Usa a data do servidor (updated_at), não a do jogo. Os utilizadores não podem alterar documentos «refs» (não há política de UPDATE).
create or replace function public.recrutas_evento() returns integer
language sql stable security definer set search_path = public as $$
  select count(distinct owner)::int from docs
  where col = 'refs' and updated_at >= timestamptz '2026-12-26 00:00:00+00' and updated_at < timestamptz '2027-01-10 00:00:00+00'
$$;
revoke all on function public.recrutas_evento() from public, anon;
grant execute on function public.recrutas_evento() to authenticated;
