-- Subir e descer uma liga por semana (28-12-2026, pedido do Mestre). Aplicar DEPOIS de duelos.sql (substitui fazer_ligas e fechar_semana).
-- Em cada fronteira entre duas ligas sobem e descem cerca de 20% da mais pequena (no mínimo 1). Se uma liga estiver cheia ou vazia demais para o número
-- de krigers, sobem ou descem mais alguns até acertar. As contas ficam em docs 'liga/<wk>'.s = {liga:{up,dn}} desde segunda-feira: é isso que a linha vermelha mostra.
-- 31-12-2026, pedido do Mestre: quem acaba a semana com 0 de honra ganha desce sempre uma liga, até chegar à última (além dos que descem pelo lugar). Conta a partir da semana 52 (4-1-2027): as primeiras descidas por isto são a 11-1.
-- 31-12-2026, pedido do Mestre: com 3 ligas, Valhalla fica com cerca de 20% dos krigers, Ouro 35% e Bronze 45% (antes um terço cada). Só mexe nas contas da semana seguinte: a linha vermelha mostra-o desde segunda-feira.
-- A ordem é a da tabela do jogo: honra da semana, honra da temporada, nível, uid.
drop function if exists public.fazer_ligas(boolean);

create or replace function public.liga_chaves(n int, ant int) returns int[] language sql immutable as $$
  -- ant = quantas ligas havia: só se fecha uma liga com folga, para não abrir e fechar todas as semanas
  select case when n >= 40 or (ant = 5 and n >= 35) then array[4,3,2,1,0]
              when n >= 15 or (ant >= 3 and n >= 13) then array[4,2,0]
              when n >= 8  or (ant >= 2 and n >= 7)  then array[4,0] else array[4] end $$;

create or replace function public.liga_contas(m jsonb, ks int[]) returns jsonb language plpgsql immutable as $$
declare c int := array_length(ks,1); sz int[]; t numeric[]; up int[] := array_fill(0,array[c]); dn int[] := array_fill(0,array[c]);
  n int; ct numeric := 0; cc int := 0; q int; d int; r jsonb := '{}'::jsonb; i int;
begin
  select array_agg((select count(*)::int from jsonb_each_text(m) e where e.value::int = ks[g]) order by g) into sz from generate_series(1,c) g;
  select coalesce(sum(x),0) into n from unnest(sz) x;
  t := case c when 5 then array[.10,.10,.20,.25,.35] when 3 then array[.20,.35,.45] when 2 then array[.5,.5] else array[1.0] end;
  for i in 1..c-1 loop
    ct := ct + t[i]; cc := cc + sz[i];
    if sz[i] = 0 and sz[i+1] = 0 then continue;
    elsif sz[i] = 0 then up[i+1] := greatest(1, round(sz[i+1]*.2)::int);
    elsif sz[i+1] = 0 then dn[i] := greatest(1, round(sz[i]*.2)::int);
    else
      q := greatest(1, round(least(sz[i],sz[i+1])*.2)::int);
      d := round(n*ct)::int - cc;
      up[i+1] := up[i+1] + q + least(greatest(d,0), greatest(1, round(sz[i+1]*.2)::int));
      dn[i]   := dn[i]   + q + least(greatest(-d,0), greatest(1, round(sz[i]*.2)::int));
    end if;
  end loop;
  for i in 1..c loop r := r || jsonb_build_object(ks[i]::text, jsonb_build_object('up',up[i],'dn',dn[i])); end loop;
  return r;
end $$;

create or replace function public.fazer_ligas(alvo int default null) returns void
language plpgsql security definer set search_path = public as $$
declare w int := coalesce(alvo, floor((extract(epoch from now())*1000 - 1767571200000) / 604800000)::int); s int := 0;
  pd jsonb; pw int; pm jsonb; ps jsonb; pk int[]; lo int; ks int[]; n int; r record; m jsonb := '{}'::jsonb; nk int; d int; agora bigint := (extract(epoch from now())*1000)::bigint;
begin
  if exists (select 1 from docs where path = 'liga/'||w) then return; end if;
  while temporada_inicio(s + 1) <= now() loop s := s + 1; end loop;
  select data, (data->>'wk')::int into pd, pw from docs where col = 'liga' and (data->>'wk')::int < w order by (data->>'wk')::int desc limit 1;
  pm := coalesce(pd->'m','{}'::jsonb); ps := pd->'s';
  select array_agg(distinct v.value::int order by v.value::int desc) into pk from jsonb_each_text(pm) v;
  if ps is not null then select array_agg(k::int order by k::int desc) into pk from jsonb_object_keys(ps) k; end if;
  lo := coalesce(pk[array_length(pk,1)], 0);
  create temp table if not exists lg_tmp(u text, k int, hw int, h int, l int, sz boolean, pos int, z int) on commit drop;
  truncate lg_tmp;
  insert into lg_tmp
  select u, k, hw, h, l, sz, row_number() over (partition by k order by hw desc, h desc, l desc, u), count(*) over (partition by k) from (
    select a.*, coalesce((pm->>a.u)::int, lo) k from (
      select split_part(path,'/',2) u, coalesce(lvl,1) l,
        case when coalesce((data->>'hv')::int,0) = 2 and (data->>'wk')::int = w-1 then coalesce((data->>'hw')::int,0) else 0 end hw,
        case when coalesce((data->>'hv')::int,0) = 2 and coalesce((data->>'hs')::int,0) = s then coalesce((data->>'honra')::int,1000) else 1000 end h,
        w > 52 and coalesce((data->>'wk')::int,0) < w sz,   -- a semana que fecha é mesmo a dele (quem já entrou na nova não conta como 0)
        coalesce((data->>'hgD')::bigint,0) ult
      from docs where col = 'ranking' and coalesce(lvl,1) >= 4) a
    where (pm ? a.u and (coalesce((pm->>a.u)::int,lo) > lo or a.ult > agora - 1209600000))   -- na mais baixa, sai da lista quem não duela há 14 dias
       or (not pm ? a.u and a.ult > agora - 691200000)) b;
  select count(*) into n from lg_tmp;
  ks := liga_chaves(n, coalesce(array_length(pk,1),0));
  for r in select * from lg_tmp loop
    d := least(coalesce((ps->r.k::text->>'dn')::int,0), r.z - 1);
    if r.pos > r.z - d or (r.hw <= 0 and r.sz) then select max(x) into nk from unnest(ks) x where x < r.k;
    elsif r.hw > 0 and r.pos <= coalesce((ps->r.k::text->>'up')::int,0) then select min(x) into nk from unnest(ks) x where x > r.k;
    elsif r.k = any(ks) then nk := r.k;
    elsif r.pos <= ceil(r.z/2.0) then select min(x) into nk from unnest(ks) x where x > r.k;   -- a liga fechou: metade para cada lado
    else select max(x) into nk from unnest(ks) x where x < r.k; end if;
    if nk is null then select x into nk from unnest(ks) x order by abs(x - r.k), x limit 1; end if;
    m := m || jsonb_build_object(r.u, nk);
  end loop;
  insert into docs(path, col, owner, data) values ('liga/'||w, 'liga', null, jsonb_build_object('wk', w, 'n', n, 'm', m, 's', liga_contas(m, ks)));
end $$;
revoke all on function public.fazer_ligas(int) from public, anon, authenticated;
revoke all on function public.liga_contas(jsonb,int[]) from public, anon, authenticated;
revoke all on function public.liga_chaves(int,int) from public, anon, authenticated;

-- fim da semana: prémios por liga e, com a mesma fotografia das contas, as ligas da semana seguinte
create or replace function public.fechar_semana() returns void
language plpgsql security definer set search_path = public as $$
declare w int := floor((extract(epoch from now())*1000 - 1767571200000) / 604800000); m jsonb; lg jsonb; lo int; s int := 0;
begin
  while temporada_inicio(s + 1) <= now() loop s := s + 1; end loop;
  select data->'m' into m from docs where path = 'liga/'||w;
  if m is not null then
    select coalesce(min(value::int),0) into lo from jsonb_each_text(m);
    select coalesce(jsonb_agg(jsonb_build_object('k',k,'top',top) order by k desc),'[]'::jsonb) into lg from (
      select k, jsonb_agg(jsonb_build_object('u',u,'nm',nm,'hw',hw) order by pos) top from (
        select *, row_number() over (partition by k order by hw desc, h desc, l desc, u) pos from (
          select split_part(path,'/',2) u, data->>'nm' nm, coalesce((data->>'hw')::int,0) hw, coalesce(lvl,1) l,
                 case when coalesce((data->>'hs')::int,0) = s then coalesce((data->>'honra')::int,1000) else 1000 end h,
                 coalesce((m->>split_part(path,'/',2))::int, lo) k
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
  begin perform fazer_ligas(w + 1); exception when others then raise warning 'ligas: %', sqlerrm; end;   -- se falhar, a tarefa das 0h01 volta a tentar
end $$;
revoke all on function public.fechar_semana() from public, anon, authenticated;

-- a semana que já está a correr ganha as suas contas (a linha vermelha aparece logo)
update docs set data = data || jsonb_build_object('s', liga_contas(data->'m', (select array_agg(distinct v.value::int order by v.value::int desc) from jsonb_each_text(data->'m') v)))
 where col = 'liga' and not data ? 's';
