-- Notificações (21-12-2026, pedido do Mestre). Web Push: subscrições, fila de envios e o envio pela função "push".
create extension if not exists pg_net;

create table if not exists public.push_subs(ep text primary key, uid uuid not null default auth.uid(), sub jsonb not null, lang text not null default 'pt', t timestamptz not null default now());
create index if not exists push_subs_uid on public.push_subs(uid);
alter table public.push_subs enable row level security;
drop policy if exists push_subs_dono on public.push_subs;
create policy push_subs_dono on public.push_subs for all to authenticated using (uid = auth.uid()) with check (uid = auth.uid());

create table if not exists public.push_fila(id bigserial primary key, uid uuid not null, tag text not null, at timestamptz not null, txt jsonb not null, sent boolean not null default false);
create unique index if not exists push_fila_tag on public.push_fila(uid, tag) where not sent;
create index if not exists push_fila_at on public.push_fila(at) where not sent;
alter table public.push_fila enable row level security;

-- só a função (service role) lê a chave privada
create table if not exists public.push_cfg(k text primary key, v text not null);
alter table public.push_cfg enable row level security;
insert into public.push_cfg(k,v) values ('vapid_pub','BF72BDmUUaP5O0AFyRmAnunAYg0Hw_1iMptOrje-dqSSTPRLkqzCeCMyZx8AGBIZVVVl3bggciQwWXnqh4wRS8M'),('vapid_priv','<CHAVE PRIVADA: só no Supabase, tabela push_cfg>') on conflict(k) do update set v=excluded.v;

-- o jogo marca as notificações pessoais (fim da missão, do saque, do treino...). Substitui as anteriores do jogador.
create or replace function public.push_marcar(itens jsonb) returns void language plpgsql security definer set search_path=public as $$
declare u uuid := auth.uid(); it jsonb; n int := 0;
begin
  if u is null then return; end if;
  delete from push_fila where uid=u and not sent and tag like 'p:%';
  for it in select * from jsonb_array_elements(coalesce(itens,'[]'::jsonb)) loop
    n := n + 1; exit when n > 5;
    if (it->>'at')::bigint > (extract(epoch from now())*1000)::bigint and (it->>'at')::bigint < (extract(epoch from now())*1000)::bigint + 2*86400000 then
      insert into push_fila(uid,tag,at,txt) values (u, 'p:'||left(it->>'tag',20), to_timestamp((it->>'at')::bigint/1000.0),
        jsonb_build_object('pt',jsonb_build_array(left(it->'pt'->>0,60),left(it->'pt'->>1,160)),'en',jsonb_build_array(left(it->'en'->>0,60),left(it->'en'->>1,160))));
    end if;
  end loop;
end $$;
revoke all on function public.push_marcar(jsonb) from public, anon;
grant execute on function public.push_marcar(jsonb) to authenticated;

-- guerras do clã: avisa todos os membros quando a guerra é marcada e quando acaba
create or replace function public.push_cla() returns trigger language plpgsql security definer set search_path=public as $$
declare w jsonb := new.data->'war'; l jsonb := new.data->'last'; o jsonb := case when tg_op='UPDATE' then old.data else '{}'::jsonb end; gn text; gne text; m text;
begin
  if new.col <> 'clans' then return new; end if;
  begin
  if w is not null and w->>'id' is not null and coalesce(o->'war'->>'id','') <> w->>'id' and coalesce((w->>'test')::int,0)=0 then
    gn := coalesce(w->'gn'->>0,'um deus'); gne := coalesce(w->'gn'->>1,'a god');
    for m in select jsonb_object_keys(coalesce(new.data->'mem','{}'::jsonb)) loop
      continue when coalesce(w->'acc','{}'::jsonb) ? m;
      begin
        insert into push_fila(uid,tag,at,txt) values (m::uuid,'w:'||(w->>'id'),now(),
          jsonb_build_object('pt',jsonb_build_array('Guerra marcada!', left(coalesce(w->>'by','O Jarl'),20)||' marcou guerra contra '||gn||'. Aceita nas próximas 12 horas.'),
                             'en',jsonb_build_array('War declared!', left(coalesce(w->>'by','The Jarl'),20)||' declared war on '||gne||'. Accept within 12 hours.')))
        on conflict do nothing;
      exception when others then null; end;
    end loop;
  end if;
  if l is not null and l->>'id' is not null and coalesce(o->'last'->>'id','') <> l->>'id' and l ? 'acc' then
    for m in select jsonb_array_elements_text(l->'acc') loop
      begin
        insert into push_fila(uid,tag,at,txt) values (m::uuid,'r:'||(l->>'id'),now(),
          case when (l->>'win')::boolean then jsonb_build_object('pt',jsonb_build_array('Vitória!','O teu clã venceu a guerra. Vem buscar o espólio.'),'en',jsonb_build_array('Victory!','Your clan won the war. Come and claim the spoils.'))
               else jsonb_build_object('pt',jsonb_build_array('A guerra acabou','O teu clã caiu desta vez. Vê a batalha no jogo.'),'en',jsonb_build_array('The war is over','Your clan fell this time. Watch the battle in the game.')) end)
        on conflict do nothing;
      exception when others then null; end;
    end loop;
  end if;
  exception when others then null;
  end;
  return new;
end $$;
drop trigger if exists push_cla on public.docs;
create trigger push_cla after insert or update on public.docs for each row when (new.col = 'clans') execute function public.push_cla();

-- de minuto a minuto: se há envios para fazer, chama a função "push"
create or replace function public.push_tick() returns void language plpgsql security definer set search_path=public as $$
begin
  delete from push_fila where sent and at < now() - interval '2 days';
  if exists(select 1 from push_fila where not sent and at <= now()) then
    perform net.http_post(url:='https://pftadbudnhjomkiynyrj.supabase.co/functions/v1/push', body:='{}'::jsonb, headers:='{"Content-Type":"application/json"}'::jsonb);
  end if;
end $$;
revoke all on function public.push_tick() from public, anon, authenticated;
select cron.unschedule('push_tick') where exists(select 1 from cron.job where jobname='push_tick');
select cron.schedule('push_tick','* * * * *','select public.push_tick()');

-- 23-12-2026: cada jogador escolhe que avisos quer (mis, saq, train, raid, tomb, w = guerra marcada, r = fim da guerra, h = duelos); a função push salta os desligados
alter table public.push_subs add column if not exists off text[] not null default '{}';
