create role anon; create role authenticated; create role service_role;
create schema auth; create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('t.uid',true),'')::uuid $$;
grant usage on schema auth to authenticated; 
create schema cron; create table cron.job(jobname text, schedule text, command text); create function cron.schedule(a text,b text,c text) returns int language sql as $$ insert into cron.job values(a,b,c); select 1 $$; create function cron.unschedule(a text) returns boolean language sql as $$ delete from cron.job where jobname=a; select true $$;
create table public.docs(path text primary key,col text not null,owner uuid,data jsonb not null,lvl integer generated always as (case when jsonb_typeof(data->'lvl')='number' then floor((data->>'lvl')::numeric)::integer end) stored,updated_at timestamptz default now());
create table public.push_fila(id bigserial primary key, uid uuid not null, tag text not null, at timestamptz not null, txt jsonb not null, sent boolean not null default false); create unique index on public.push_fila(uid,tag) where not sent;
create function public.e_membro_do_cla(cla text) returns boolean language sql stable security definer as $$ select exists(select 1 from public.docs c where c.path='clans/'||cla and (c.data->'mem') ? auth.uid()::text) $$;
