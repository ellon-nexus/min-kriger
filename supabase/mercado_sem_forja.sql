-- 02-01-2027 (Mestre): Pedras do Ferreiro, Selos de Thor e Cinzéis do Eremita deixam de se vender a outros krigers. Aplicado a 02-01-2027 (migração mercado_sem_forja).
-- Parte da versão que está a correr: só tira os três tipos da lista. Os anúncios destes itens que ainda estiverem ativos acabam já, e os itens voltam sozinhos aos donos.
do $m$
declare d text;
begin
  d := pg_get_functiondef('public.mk_vender(jsonb,text,text,text,integer,integer,integer,bigint,integer)'::regprocedure);
  if position($q$('eq','rune','seal','embr','chis','mat','key')$q$ in d) = 0 then raise exception 'mk_vender mudou: ver antes de aplicar'; end if;
  execute replace(d, $q$('eq','rune','seal','embr','chis','mat','key')$q$, $q$('eq','rune','mat','key')$q$);
  update public.mercado set expira = now() where estado = 'ativo' and tipo in ('seal','embr','chis') and expira > now();
end $m$;
