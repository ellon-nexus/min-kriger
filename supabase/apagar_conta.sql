-- 18-12-2026: apagar a própria conta (exigência da Google Play). Chamado pelo jogo (janela do retrato) e por apagar-conta.html.
-- Apaga a gravação, o ranking, os documentos do jogador (owner), os pedidos de suporte, os anúncios ativos do mercado e a conta de login.
-- O jogo só deixa chamar depois de sair do clã. Não bloqueia o email (ao contrário da limpeza de contas inativas).
create or replace function public.apagar_minha_conta() returns boolean
language plpgsql security definer set search_path = '' as $$
declare u uuid := auth.uid();
begin
  if u is null then raise exception 'sem sessão'; end if;
  delete from public.mercado where vendedor = u and estado = 'ativo';
  delete from public.docs where owner = u or path = 'ranking/' || u::text or path like 'data/users/' || u::text || '/%' or path like 'suporte/' || u::text || '\_%' or path like 'supimg/suporte/' || u::text || '%';
  delete from auth.users where id = u;
  return true;
end $$;
revoke all on function public.apagar_minha_conta() from public, anon;
grant execute on function public.apagar_minha_conta() to authenticated;
