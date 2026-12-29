-- Duelos novos (26/27-12-2026, pedido do Mestre). Aplicar DEPOIS de holmgang.sql, semana.sql e temporada.sql (substitui funções deles).
-- 1) quem é atacado perde metade do que o atacante ganha, no máximo 3 vezes por dia; contra a mesma pessoa só contam 3 duelos por dia
-- 2) frasco de proteção (4 h, um por dia)   3) ligas pela classificação, refeitas à segunda-feira   4) prémios da semana por liga
-- 5) fim da temporada guardado às 23:59 da véspera (antes às 00:05, quando alguns já tinham passado para a nova)
-- Os documentos do ranking com data.hv = 2 são de quem já recomeçou nos duelos novos.

create or replace function public.dia_lisboa() returns timestamptz language sql stable as $$
  select date_trunc('day', now() at time zone 'Europe/Lisbon') at time zone 'Europe/Lisbon' $$;

create or replace function public.hg_atacar(alvo uuid, ganhou boolean, pts int, nm text, rel jsonb) returns jsonb
language plpgsql security definer set search_path=public as $$
-- 29-12-2026 (Mestre, semana de testes): com rel.r = 3 o atacado perde (ou ganha) o mesmo que o atacante ganha (ou perde), sem limites por dia.
-- Sem rel.r (página antiga ainda aberta) vale a regra anterior: metade, 3 derrotas por dia e 3 duelos por par.
declare u uuid := auth.uid(); a timestamptz; gid bigint; n text := left(coalesce(nm,'Um kriger'),20); k int; q int;
  novo boolean := coalesce(rel->>'r','') = '3';
  p int := case when coalesce(rel->>'r','') = '3' then least(greatest(coalesce(pts,0),0),60) else ceil(least(greatest(coalesce(pts,0),0),30) / 2.0)::int end;
begin
  if u is null or alvo is null or alvo = u then return jsonb_build_object('err','alvo'); end if;
  perform pg_advisory_xact_lock(hashtext('hg'||alvo::text));            -- dois ataques ao mesmo tempo contam um de cada vez
  select ate into a from hg_prot where uid = alvo;
  if a is not null and a > now() then return jsonb_build_object('err','protegido','ate',(extract(epoch from a)*1000)::bigint); end if;
  if not novo then
    select count(*) into k from hg_golpes g where g.atk = u and g.alvo = hg_atacar.alvo and g.t >= dia_lisboa();
    if k >= 3 then p := 0; end if;
    if ganhou and p > 0 then
      select count(*) into q from hg_golpes g where g.alvo = hg_atacar.alvo and g.ganhou and g.pts > 0 and g.t >= dia_lisboa();
      if q >= 3 then p := 0; end if;
    end if;
  end if;
  if length(coalesce(rel,'{}'::jsonb)::text) > 24000 then rel := jsonb_build_object('hv',rel->'hv','hs',rel->'hs','r',rel->'r','vs',left(rel->>'vs',40)); end if;
  delete from hg_prot where uid = u;                                    -- quem ataca perde a proteção
  insert into hg_golpes(atk,alvo,atk_nm,ganhou,pts,rel) values (u,alvo,n,ganhou,p,coalesce(rel,'{}'::jsonb)) returning id into gid;
  if ganhou then
    insert into hg_prot(uid,ate) values (alvo, now() + interval '1 hour') on conflict (uid) do update set ate = excluded.ate;
  end if;
  begin
    insert into push_fila(uid,tag,at,txt) values (alvo,'h:'||gid,now(),
      case when ganhou then jsonb_build_object(
             'pt',jsonb_build_array('Perdeste um duelo',n||' desafiou-te e venceu'||case when p>0 then ': perdeste '||p||' de honra.' else ', mas não perdeste honra.' end||' Tens 1 hora de proteção.'),
             'en',jsonb_build_array('You lost a duel',n||' challenged you and won'||case when p>0 then ': you lost '||p||' honour.' else ', but you lost no honour.' end||' You are protected for 1 hour.'))
           else jsonb_build_object(
             'pt',jsonb_build_array('Defendeste-te no Holmgang!',n||' desafiou-te e perdeu.'||case when p>0 then ' Ganhaste '||p||' de honra.' else '' end),
             'en',jsonb_build_array('You defended your honour!',n||' challenged you and lost.'||case when p>0 then ' You won '||p||' honour.' else '' end)) end)
    on conflict do nothing;
  exception when others then null; end;
  return jsonb_build_object('ok',true,'id',gid,'p',p);
end $$;
revoke all on function public.hg_atacar(uuid,boolean,int,text,jsonb) from public, anon;
grant execute on function public.hg_atacar(uuid,boolean,int,text,jsonb) to authenticated;

-- frasco de proteção
create table if not exists public.hg_frascos(uid uuid not null, dia date not null, primary key(uid,dia));
alter table public.hg_frascos enable row level security;
revoke all on public.hg_frascos from anon, authenticated;
grant select, insert, update, delete on public.hg_frascos to service_role;
-- 28-12-2026 (Mestre): bebem-se todos os que se tiver; cada um soma 4 horas (hg_frascos deixou de ser usada)
create or replace function public.hg_frasco() returns jsonb language plpgsql security definer set search_path=public as $$
declare u uuid := auth.uid(); a timestamptz;
begin
  if u is null then return jsonb_build_object('err','conta'); end if;
  insert into hg_prot(uid,ate) values (u, now() + interval '4 hours')
    on conflict (uid) do update set ate = greatest(hg_prot.ate, now()) + interval '4 hours' returning ate into a;
  return jsonb_build_object('ok',true,'ate',(extract(epoch from a)*1000)::bigint);
end $$;
revoke all on function public.hg_frasco() from public, anon;
grant execute on function public.hg_frasco() to authenticated;

-- ligas: docs 'liga/<wk>' = {wk, n, m:{uid: liga}}. Ligas 0 Bronze, 1 Prata, 2 Ouro, 3 Diamante, 4 Valhalla.
-- até 7 ativos: 1 liga; até 14: 2; até 39: 3 iguais; 40 ou mais: 5 (10%, 10%, 20%, 25%, 35%). Quem não está na lista fica na mais baixa.
create or replace function public.liga_de(pos int, n int) returns int language sql immutable as $$
  select case when n < 8 then 4
    when n < 15 then case when pos <= ceil(n/2.0) then 4 else 0 end
    when n < 40 then case when pos <= round(n/3.0) then 4 when pos <= round(2*n/3.0) then 2 else 0 end
    else case when pos <= round(n*.10) then 4 when pos <= round(n*.20) then 3 when pos <= round(n*.40) then 2 when pos <= round(n*.65) then 1 else 0 end end $$;
-- inicio = true só na estreia: usa a honra antiga (antes do recomeço) para formar as primeiras ligas
create or replace function public.fazer_ligas(inicio boolean default false) returns void
language plpgsql security definer set search_path = public as $$
declare w int := floor((extract(epoch from now())*1000 - 1767571200000) / 604800000); s int := 0;
begin
  if exists (select 1 from docs where path = 'liga/'||w) then return; end if;
  while temporada_inicio(s + 1) <= now() loop s := s + 1; end loop;
  insert into docs(path, col, owner, data)
  select 'liga/'||w, 'liga', null, jsonb_build_object('wk', w, 'n', coalesce(max(n),0), 'm', coalesce(jsonb_object_agg(u, liga_de(pos::int, n::int)), '{}'::jsonb))
  from (select u, row_number() over (order by h desc, l desc, t asc) pos, count(*) over () n
        from (select split_part(path,'/',2) u, coalesce(lvl,1) l, updated_at t,
                case when inicio then coalesce((data->>'honra')::int,1000)
                     when coalesce((data->>'hs')::int,0) = s then coalesce((data->>'honra')::int,1000) else 1000 end h
              from docs where col = 'ranking' and coalesce(lvl,1) >= 4 and updated_at > now() - interval '7 days'
                and (inicio or (coalesce((data->>'hv')::int,0) = 2 and coalesce((data->>'hgD')::bigint,0) > (extract(epoch from now())*1000)::bigint - 604800000))) a) b
  having inicio or count(*) > 0;
end $$;
revoke all on function public.fazer_ligas(boolean) from public, anon, authenticated;
drop policy if exists liga_ler on docs;
create policy liga_ler on docs for select using (col = 'liga');
select cron.unschedule('fazer_ligas') where exists (select 1 from cron.job where jobname='fazer_ligas');
select cron.schedule('fazer_ligas', '1 0 * * 1', 'select public.fazer_ligas()');

-- fim da semana: os 3 primeiros de cada liga (lig) e, em «top», os da liga mais alta
create or replace function public.fechar_semana() returns void
language plpgsql security definer set search_path = public as $$
declare w int := floor((extract(epoch from now())*1000 - 1767571200000) / 604800000); m jsonb; lg jsonb;
begin
  select data->'m' into m from docs where path = 'liga/'||w;
  if m is null then   -- semana sem ligas: como antes
    lg := null;
  else
    select coalesce(jsonb_agg(jsonb_build_object('k',k,'top',top) order by k desc),'[]'::jsonb) into lg from (
      select k, jsonb_agg(jsonb_build_object('u',u,'nm',nm,'hw',hw) order by pos) top from (
        select *, row_number() over (partition by k order by hw desc, h desc, t asc) pos from (
          select split_part(path,'/',2) u, data->>'nm' nm, coalesce((data->>'hw')::int,0) hw, coalesce((data->>'honra')::int,0) h, updated_at t,
                 coalesce((m->>split_part(path,'/',2))::int, 0) k
          from docs where col='ranking' and coalesce((data->>'hv')::int,0) = 2 and (data->>'wk')::int = w and coalesce((data->>'hw')::int,0) > 0) a) b
      where pos <= 3 group by k) c;
  end if;
  insert into docs(path, col, owner, data)
  values ('semana/'||w, 'semana', null, jsonb_strip_nulls(jsonb_build_object('wk', w, 't', (extract(epoch from now())*1000)::bigint, 'lig', lg, 'top', case when lg is not null then coalesce(lg->0->'top','[]'::jsonb) else coalesce((
    select jsonb_agg(jsonb_build_object('u', u, 'nm', nm, 'hw', hw) order by hw desc)
    from (select split_part(path,'/',2) u, data->>'nm' nm, (data->>'hw')::int hw
          from docs where col='ranking' and (data->>'wk')::int = w and coalesce((data->>'hw')::int,0) > 0
          order by (data->>'hw')::int desc, updated_at asc limit 3) t), '[]'::jsonb) end)))
  on conflict (path) do update set data = excluded.data, updated_at = now();
end $$;
revoke all on function public.fechar_semana() from public, anon, authenticated;

-- fim da temporada: corre às 23:59 (da véspera) e às 00:05 (rede de segurança)
create or replace function public.fechar_temporada() returns void
language plpgsql security definer set search_path = public as $$
declare cur int := 0; pv int;
begin
  while public.temporada_inicio(cur + 1) <= now() + interval '2 minutes' loop cur := cur + 1; end loop;
  pv := cur - 1;
  if pv < 0 or exists (select 1 from docs where path = 'temporada/'||pv) then return; end if;
  insert into docs(path, col, owner, data)
  values ('temporada/'||pv, 'temporada', null, jsonb_build_object('s', pv, 't', (extract(epoch from now())*1000)::bigint, 'top', coalesce((
    select jsonb_agg(jsonb_build_object('u', u, 'nm', nm, 'h', h) order by h desc)
    from (select split_part(path,'/',2) u, data->>'nm' nm, (data->>'honra')::int h
          from docs where col='ranking' and coalesce((data->>'hv')::int,0) = 2 and coalesce((data->>'hs')::int, 0) = pv and coalesce((data->>'honra')::int, 0) > 1000
          order by (data->>'honra')::int desc, updated_at asc limit 3) t), '[]'::jsonb)));
end $$;
revoke all on function public.fechar_temporada() from public, anon, authenticated;
select cron.unschedule('fechar_temporada_b') where exists (select 1 from cron.job where jobname='fechar_temporada_b');
select cron.schedule('fechar_temporada_b', '59 23 * * *', 'select public.fechar_temporada()');

select cron.unschedule('hg_limpar') where exists(select 1 from cron.job where jobname='hg_limpar');
select cron.schedule('hg_limpar','47 4 * * *',$c$delete from public.hg_golpes where t < now() - interval '30 days'; delete from public.hg_prot where ate < now(); delete from public.hg_frascos where dia < current_date - 7;$c$);

-- NA ESTREIA (uma só vez, antes de publicar o index.html novo):  select public.fazer_ligas(true);
