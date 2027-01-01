-- «O Drakkar do Rei» (Up Helly Aa, 22 a 26-1-2027; ideia do Mestre, feito a 1-1-2027).
-- POR APLICAR: correr só quando o Mestre mandar publicar o evento.
-- docs 'drakkar/2027' = {t0, f:[casco,mastros,convés,escudos], tot, ft:[hora em que cada fase acabou], k:{<uid>:{nm,d,f:[por fase, e a 5.ª é a lenha],t}}}
-- Só se escreve por public.drakkar_doar (security definer). Todos leem (política drakkar_ler).
-- p_tot é o TOTAL que o kriger já juntou no evento, não a diferença: repetir o pedido nunca conta duas vezes.
-- As fases pedem 170 por cada kriger ativo nos últimos 7 dias (mínimo 1500), divididas em 44%, 28%, 16% e 12%. Ficam fixas na primeira visita.
create or replace function public.drakkar_doar_em(p_uid text, p_tot int, p_nm text, agora timestamptz)
returns jsonb language plpgsql security definer set search_path = public as $$
declare pth text := 'drakkar/2027'; ini timestamptz := '2027-01-22 06:00+00'; fim timestamptz := '2027-01-26 21:00+00';
  ms bigint := (extract(epoch from agora)*1000)::bigint;
  d jsonb; me jsonb; f jsonb; ft jsonb; n int; alvo int; cur int; ef int; rest int; tot int; ac int := 0; lim int; i int; c int;
begin
  if p_uid is null then raise exception 'sem sessão'; end if;
  if agora < ini or agora >= fim then raise exception 'o estaleiro está fechado'; end if;
  select data into d from docs where path = pth for update;
  if d is null then
    select count(*) into n from docs where col='ranking' and updated_at > agora - interval '7 days';
    alvo := greatest(1500, 170*n);
    d := jsonb_build_object('t0',ms,'tot',0,'ft','[]'::jsonb,'k','{}'::jsonb,
      'f',jsonb_build_array(round(alvo*.44/10)*10, round(alvo*.28/10)*10, round(alvo*.16/10)*10, round(alvo*.12/10)*10));
    insert into docs(path,col,owner,data) values (pth,'drakkar',null,d) on conflict (path) do nothing;
    select data into d from docs where path = pth for update;
  end if;
  me := coalesce(d->'k'->p_uid, jsonb_build_object('d',0,'f','[0,0,0,0,0]'::jsonb));
  cur := (me->>'d')::int;
  -- teto contra batota: mais do que qualquer kriger consegue juntar a jogar sem parar
  lim := 150 + (25*extract(epoch from agora-ini)/3600)::int;
  ef := least(greatest(coalesce(p_tot,0),0), lim) - cur;
  if ef <= 0 then return d || jsonb_build_object('meu',cur); end if;
  f := me->'f'; ft := d->'ft'; tot := (d->>'tot')::int; rest := ef;
  for i in 0..3 loop
    ac := ac + (d->'f'->>i)::int;
    if tot < ac and rest > 0 then
      c := least(rest, ac - tot); tot := tot + c; rest := rest - c;
      f := jsonb_set(f, array[i::text], to_jsonb((f->>i)::int + c));
      if tot >= ac then
        ft := ft || to_jsonb(ms);
        if i = 3 then perform push_todos('e:drakkarpronto', jsonb_build_object(
          'pt',jsonb_build_array('O Drakkar do Rei está pronto!','Falta a fogueira. Junta lenha até terça-feira, às 21h.'),
          'en',jsonb_build_array('The King''s Drakkar is ready!','Now for the bonfire. Gather firewood until Tuesday, 9 pm (Lisbon time).'))); end if;
      end if;
    end if;
  end loop;
  if rest > 0 then tot := tot + rest; f := jsonb_set(f, '{4}', to_jsonb((f->>4)::int + rest)); end if;
  me := jsonb_build_object('nm',left(coalesce(p_nm,'?'),20),'d',cur+ef,'f',f,'t',ms);
  d := jsonb_set(jsonb_set(jsonb_set(d,'{tot}',to_jsonb(tot)),'{ft}',ft),array['k',p_uid],me);
  update docs set data = d where path = pth;
  return d || jsonb_build_object('meu',cur+ef);
end $$;
revoke all on function public.drakkar_doar_em(text,int,text,timestamptz) from public, anon, authenticated;

create or replace function public.drakkar_doar(p_tot int, p_nm text)
returns jsonb language sql security definer set search_path = public as $$
  select public.drakkar_doar_em(auth.uid()::text, p_tot, p_nm, now())
$$;
revoke all on function public.drakkar_doar(int,text) from public, anon;
grant execute on function public.drakkar_doar(int,text) to authenticated;
drop policy if exists drakkar_ler on docs;
create policy drakkar_ler on docs for select using (col = 'drakkar');

-- avisos no telemóvel (push_evt lança-os à hora marcada)
insert into public.push_evt(id,at,txt) values
 ('drakkar27','2027-01-22 06:00+00', jsonb_build_object(
  'pt',jsonb_build_array('O Rei quer um drakkar gigante!','As missões dão Carvalho do Rei. Leva-o ao estaleiro até terça-feira, às 21h.'),
  'en',jsonb_build_array('The King wants a giant drakkar!','Missions give King''s Oak. Bring it to the shipyard until Tuesday, 9 pm (Lisbon time).'))),
 ('drakkar27b','2027-01-26 21:00+00', jsonb_build_object(
  'pt',jsonb_build_array('O Drakkar do Rei está a arder!','Vem ver a fogueira. Se ajudaste, tens a tua recompensa à espera.'),
  'en',jsonb_build_array('The King''s Drakkar is burning!','Come and see the fire. If you helped, your reward is waiting.')))
on conflict (id) do nothing;
