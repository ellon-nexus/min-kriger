import json,subprocess,uuid,random,sys
S=json.load(open('/tmp/snaps.json'))
def q(sql,uid=None,role=False):
    pre=f"set t.uid='{uid or ''}';"+("set role authenticated;" if role else "")
    r=subprocess.run(['psql','-h','/tmp/pg','-p','5544','-U','postgres','-d','g','-v','ON_ERROR_STOP=1','-qAt'],input=pre+sql,capture_output=True,text=True)
    if r.returncode:raise Exception(r.stderr[-600:])
    return r.stdout.strip().split('\n')[-1]
ok=0
def t(n,c):
    global ok
    print(('✓ ' if c else '✗ ')+n);ok+=0 if c else 1
def cla(id,n,mul=1):
    us=[str(uuid.uuid5(uuid.NAMESPACE_DNS,f'{id}{i}')) for i in range(n)];sq=''
    for i,u in enumerate(us):
        s=S[round(i*18/(n-1))];z=dict(s['s']);z['hp']*=mul;z['d']=[x*mul for x in z['d']]
        sq+="insert into docs(path,col,data) values('ranking/%s','ranking','%s');"%(u,json.dumps(dict(nm=f'{id}{i}',lvl=s['l'],av='m1',g=[1,1],snap=z)))
    sq+="insert into docs(path,col,data) values('clans/%s','clans','%s');"%(id,json.dumps(dict(nm='Clã '+id,tag=id[:4],jarl=us[0],off={us[1]:1},mem={u:{} for u in us})))
    q("delete from docs where path='clans/%s';"%id+sq+"select 1");return us
def todos(id,us,n=99,sab="2027-01-09"):
    q("insert into guerra_vai(cla,uid,sab) select '%s',x,'%s 00:00+00' from unnest(array[%s]) x on conflict do nothing;select 1"%(id,sab,','.join("'%s'"%u for u in us[:n])))
T=lambda quando:q("select guerra_tick('%s')"%quando)
hoje=lambda:q("update guerras set ini=guerra_meia_noite(now(),0),meio=guerra_meia_noite(now(),1),fim=guerra_meia_noite(now(),2),pri='a';select 1")
q("truncate guerras,guerra_golpes,guerra_semanas,guerra_vai,push_fila,docs cascade;select 1")
R=cla('rg',19);P=cla('pq',9);
J=lambda s:json.loads(s) if s else None
sb=lambda x:q("select to_char(guerra_sabado('%s') at time zone 'Europe/Lisbon','YYYY-MM-DD HH24:MI')"%x)
t('próximo sábado certo, também na mudança da hora',[sb(x) for x in('2026-12-31 13:00+00','2027-01-01 23:59+00','2027-01-02 00:00+00','2027-01-03 12:00+00','2027-01-04 00:00+00','2027-03-28 12:00+00','2027-10-31 12:00+00')]==['2027-01-02 00:00','2027-01-02 00:00','2027-01-09 00:00','2027-01-09 00:00','2027-01-09 00:00','2027-04-03 00:00','2027-11-06 00:00'])
C=lambda u,s,c='rg':J(q("select guerra_aceitar('%s',%s)"%(c,s),u,True));util=int(q("select extract(isodow from now() at time zone 'Europe/Lisbon')::int"))<=5
if util:
    t('membro aceita, volta atrás e aceita',C(R[7],'true').get('ok') and C(R[7],'false').get('ok') and q("select count(*) from guerra_vai")=='0' and C(R[7],'true').get('ok') and q("select count(*) from guerra_vai where sab=guerra_sabado(now())")=='1')
    t('a página diz quem vai',J(q("select guerra_ver('rg')",R[3],True))['vai']==[R[7]])
else:t('ao fim de semana não se aceita',C(R[7],'true').get('err')=='cedo')
t('de fora não aceita',C(P[0],'true').get('err')=='fora')
todos('rg',R,3);T('2027-01-04 09:59+00');n0=q("select count(*) from push_fila");T('2027-01-04 10:00+00');T('2027-01-04 10:01+00');T('2027-01-04 15:00+00')
t('segunda às 10h: um aviso a quem ainda não disse, e só a clãs com 10',n0=='0' and q("select count(*) from push_fila where tag='w:s270109'")=='16' and q("select count(*) from push_fila")=='16')
T('2027-01-06 18:00+00');T('2027-01-08 18:00+00');T('2027-01-08 18:01+00');t('sexta às 18h: lembrete a quem falta',q("select count(*) from push_fila where tag='w:l270109'")=='16' and q("select count(*) from push_fila")=='32')
T('2027-01-08 23:59+00');t('antes de sábado não há sorteio',q("select count(*) from guerras")=='0')
T('2027-01-09 00:00+00');t('com 3 aceites o clã não vai',q("select count(*) from guerras")=='0')
q("truncate guerras,guerra_golpes,guerra_semanas,guerra_vai,push_fila cascade;select 1");todos('rg',R,12);T('2027-01-09 00:00+00');T('2027-01-09 00:01+00')
t('só entra quem aceitou (12 de 19), e sorteia-se uma vez',q("select string_agg(na||'/'||nb||' '||to_char(ini,'DD HH24')||' '||to_char(meio,'DD HH24')||' '||to_char(fim,'DD HH24'),',') from guerras")=='12/12 09 00 10 00 11 00')
hoje();t('quem não aceitou não ataca',J(q("select guerra_atacar(%s,'b1','[1,1]')"%q("select id from guerras"),R[15],True)).get('err')=='fora')
q("truncate guerras,guerra_golpes,guerra_semanas,guerra_vai,push_fila cascade;select 1");todos('rg',R);T('2027-01-09 03:00+00')
t('se o servidor falhar à meia-noite, sorteia-se depois',q("select to_char(ini,'DD HH24') from guerras")=='09 00');hoje()
g=J(q("select row_to_json(g) from guerras g"));t('guerra criada contra um clã do jogo',g and g['b'].startswith('bot:') and g['na']==g['nb']==19);print('  rival:',g['ib']['nm'],'· ataca primeiro',g['pri'])
t('mesma força',abs(sum(x['f'] for x in g['fa'])/19-sum(x['f'] for x in g['fb'])/19)<.05)
t('pontos por terços',[sum(x['v']==v for x in g['fb']) for v in(3,2,1)]==[7,6,6]);t('nomes sem repetir',len({x['nm'] for x in g['fb']})==19)
t('avisos aos 19',q("select count(*) from push_fila where tag like 'w:g%'")=='19')
q("update guerras set pri='a';select 1")
t('tabela fechada ao público',not subprocess.run(['psql','-h','/tmp/pg','-p','5544','-U','postgres','-d','g','-c','set role authenticated; select * from guerras'],capture_output=True).returncode==0)
A=lambda u,k,r:J(q("select guerra_atacar(%d,'%s','%s')"%(g['id'],k,r),u,True))
t('ataque certo',A(R[0],'b1','[1,0,1]').get('ok'));t('mesmo alvo não repete',A(R[0],'b1','[1,1]').get('err')=='repetido')
t('luta inventada recusada',all(A(R[0],'b2',x).get('err')=='luta' for x in('[1,1,1]','[1,0]','[0,0,1]','[1]','[2,1]')))
A(R[0],'b2','[1,1]');A(R[0],'b3','[0,0]');t('4.º desafio recusado',A(R[0],'b4','[1,1]').get('err')=='gastos');t('quem é de fora não ataca',A(P[0],'b4','[1,1]').get('err')=='fora');t('alvo que não existe',A(R[2],'zz','[1,1]').get('err')=='alvo')
v=J(q("select guerra_ver('rg')",R[0],True));t('a página recebe a guerra',len(v['g']['x'])==3 and v['g']['l']=='a');t('de fora não vê',q("select guerra_ver('rg')",P[0],True)=='')
print('  tamanho da resposta:',len(json.dumps(v))//1024,'KB')
q("update guerras set ini=now()-interval '1 day 12 hours',meio=now()-interval '12 hours',fim=now()+interval '12 hours';select 1");t('no 2.º dia já não ataca',A(R[3],'b4','[1,1]').get('err')=='vez')
q("select guerra_tick(now())");n1=int(q("select count(*) from guerra_golpes where lado='b'"));q("select guerra_tick(now()+interval '11 hours')");n2=int(q("select count(*) from guerra_golpes where lado='b'"));t(f'o clã do jogo ataca ao longo do dia ({n1} e depois {n2} de 57)',0<n1<n2<=57);t('máximo 3 por kriger',q("select max(c) from (select count(*) c from guerra_golpes group by lado,atk) x")=='3')
q("select guerra_tick(now()+interval '12 hours 1 minute')");res=J(q("select res from guerras"));t('guerra fechada',res and res['w']=='b');print('  ',res);t('avisos do fim',q("select count(*) from push_fila where tag like 'r:g%'")=='19');print('  tabela:',q("select guerra_tabela()",R[0],True))
# dois clãs de jogadores, classificação e semanas seguidas
L=lambda:q("truncate guerras,guerra_golpes,guerra_semanas,guerra_vai cascade;select 1")
L();X=cla('xx',23);todos('rg',R);todos('xx',X);T('2027-01-09 00:00+00');t('dois clãs parecidos defrontam-se',q("select string_agg(least(a,b)||greatest(a,b),',') from guerras")=='rgxx')
T('2027-01-11 00:00+00');t('acaba no domingo à meia-noite',q("select count(*) from guerras where res is not null")=='1')
todos('rg',R,99,'2027-01-16');todos('xx',X,99,'2027-01-16');T('2027-01-16 00:00+00');t('na semana seguinte não se repetem',q("select count(*) from guerras where ini>'2027-01-15' and b like 'bot:%'")=='2')
T('2027-01-18 00:00+00');todos('rg',R,99,'2027-01-23');todos('xx',X,99,'2027-01-23');T('2027-01-23 00:00+00');t('à terceira já podem',q("select count(*) from guerras where ini>'2027-01-22' and b not like 'bot:%'")=='1')
L();Z=cla('zz',19,1.6);todos('rg',R);todos('zz',Z);T('2027-01-09 00:00+00');t('clã muito mais forte não apanha o fraco',q("select count(*) from guerras where b like 'bot:%'")=='2')
L();us={c:cla(c,12) for c in('c1','c2','c3','c4','c5','c6','c7','c8')}
for k,c in enumerate(us):
    for m in range(8-k):q("insert into guerras(a,b,ia,ib,fa,fb,na,nb,pri,ini,meio,fim,res) values('%s','bot:lobos','{\"nm\":\"%s\"}','{\"nm\":\"l\"}','[]','[]',12,12,'a','2026-01-01','2026-01-02','2026-01-03','{\"w\":\"a\"}');select 1"%(c,c))
    todos(c,us[c])
vis=set()
for z in range(12):
    q("delete from guerras where ini>'2027-01-01';delete from guerra_semanas;select 1");T('2027-01-09 00:00+00');pr=J(q("select json_agg(json_build_array(a,b)) from guerras where ini>'2027-01-01'"));vis|={x[1] for x in pr if x[0]=='c1'};assert len(pr)==4 and not any('bot' in x[1] for x in pr),pr
t('sorteio entre vizinhos na classificação: o 1.º calha com '+' '.join(sorted(vis)),vis<={'c2','c3','c4'} and len(vis)>1)
print('FALHAS:',ok)
