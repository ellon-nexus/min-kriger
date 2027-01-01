-- 01-01-2027 (pedido do Mestre): a hora certa, em milissegundos. O jogo acerta-se por ela (horaSync em index.html), e adiantar o relógio do aparelho deixa de acabar missões mais cedo.
-- POR APLICAR: tem de ser ANTES de publicar a versão do jogo com horaSync.
create or replace function public.hora() returns bigint
language sql volatile set search_path = public as $$ select (extract(epoch from clock_timestamp()) * 1000)::bigint $$;
revoke all on function public.hora() from public;
grant execute on function public.hora() to anon, authenticated;
