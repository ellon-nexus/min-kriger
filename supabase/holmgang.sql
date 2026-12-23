-- Holmgang a sério (22-12-2026, pedido do Mestre): quem perde perde honra a sério.
-- O atacante luta no aparelho dele e regista o golpe aqui; o atacado acerta a honra ao abrir o jogo (hg_aplicar)
-- e fica protegido durante 1 hora (ninguém o pode desafiar). Quem desafia alguém perde a proteção que tinha.

create table if not exists public.hg_golpes(
  id bigserial primary key,
  atk uuid not null, alvo uuid not null,
  atk_nm text not null default '', ganhou boolean not null, pts int not null,
  rel jsonb not null default '{}'::jsonb,
  t timestamptz not null default now(),
  aplicado boolean not null default false);
create index if not exists hg_golpes_alvo on public.hg_golpes(alvo) where not aplicado;
create index if not exists hg_golpes_t on public.hg_golpes(t);
alter table public.hg_golpes enable row level security;
drop policy if exists hg_golpes_ver on public.hg_golpes;
create policy hg_golpes_ver on public.hg_golpes for select to authenticated using (alvo = auth.uid() or atk = auth.uid());

create table if not exists public.hg_prot(uid uuid primary key, ate timestamptz not null);
alter table public.hg_prot enable row level security;
drop policy if exists hg_prot_ver on public.hg_prot;
create policy hg_prot_ver on public.hg_prot for select to authenticated using (true);

revoke all on public.hg_golpes, public.hg_prot from anon, authenticated;
grant select on public.hg_golpes, public.hg_prot to authenticated;
grant select, insert, update, delete on public.hg_golpes, public.hg_prot to service_role;
grant usage, select on sequence public.hg_golpes_id_seq to service_role;

-- regista um desafio. Devolve {ok:true} ou {err:'protegido', ate:<ms>}
create or replace function public.hg_atacar(alvo uuid, ganhou boolean, pts int, nm text, rel jsonb) returns jsonb
language plpgsql security definer set search_path=public as $$
declare u uuid := auth.uid(); a timestamptz; gid bigint; p int := least(greatest(coalesce(pts,0),0),20); n text := left(coalesce(nm,'Um kriger'),20);
begin
  if u is null or alvo is null or alvo = u then return jsonb_build_object('err','alvo'); end if;
  select ate into a from hg_prot where uid = alvo;
  if a is not null and a > now() then return jsonb_build_object('err','protegido','ate',(extract(epoch from a)*1000)::bigint); end if;
  if length(coalesce(rel,'{}'::jsonb)::text) > 24000 then rel := '{}'::jsonb; end if;
  delete from hg_prot where uid = u;                                   -- quem ataca perde a proteção
  insert into hg_golpes(atk,alvo,atk_nm,ganhou,pts,rel) values (u,alvo,n,ganhou,p,coalesce(rel,'{}'::jsonb)) returning id into gid;
  if ganhou then -- 22-12-2026: só fica protegido quem perde
    insert into hg_prot(uid,ate) values (alvo, now() + interval '1 hour') on conflict (uid) do update set ate = excluded.ate;
  end if;
  begin
    insert into push_fila(uid,tag,at,txt) values (alvo,'h:'||gid,now(),
      case when ganhou then jsonb_build_object('pt',jsonb_build_array('Perdeste um Holmgang',n||' desafiou-te e levou '||p||' de honra. Tens 1 hora de proteção.'),
                                               'en',jsonb_build_array('You lost a Holmgang',n||' challenged you and took '||p||' honour. You are protected for 1 hour.'))
           else jsonb_build_object('pt',jsonb_build_array('Defendeste-te no Holmgang!',n||' desafiou-te e perdeu. Ganhaste '||p||' de honra.'),
                                   'en',jsonb_build_array('You defended your honour!',n||' challenged you and lost. You won '||p||' honour.')) end)
    on conflict do nothing;
  exception when others then null; end;
  return jsonb_build_object('ok',true,'id',gid);
end $$;
revoke all on function public.hg_atacar(uuid,boolean,int,text,jsonb) from public, anon;
grant execute on function public.hg_atacar(uuid,boolean,int,text,jsonb) to authenticated;

-- o atacado marca os golpes que já acertou no jogo
create or replace function public.hg_aplicar(ids bigint[]) returns void language sql security definer set search_path=public as $$
  update hg_golpes set aplicado = true where alvo = auth.uid() and id = any(ids);
$$;
revoke all on function public.hg_aplicar(bigint[]) from public, anon;
grant execute on function public.hg_aplicar(bigint[]) to authenticated;

-- limpeza: golpes com mais de 30 dias e proteções acabadas
select cron.unschedule('hg_limpar') where exists(select 1 from cron.job where jobname='hg_limpar');
select cron.schedule('hg_limpar','47 4 * * *',$c$delete from public.hg_golpes where t < now() - interval '30 days'; delete from public.hg_prot where ate < now();$c$);

-- 23-12-2026: desafiar uma Sombra da aldeia (bot) também tira a proteção a quem desafia
create or replace function public.hg_largar() returns void language sql security definer set search_path=public as $$
  delete from public.hg_prot where uid = auth.uid();
$$;
revoke all on function public.hg_largar() from public, anon;
grant execute on function public.hg_largar() to authenticated;
