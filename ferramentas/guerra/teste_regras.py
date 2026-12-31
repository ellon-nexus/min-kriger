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
def todos(id,us,n=99):
    q("insert into guerra_vai(cla,uid) select '%s',x from unnest(array[%s]) x on conflict do nothing;select 1"%(id,','.join("'%s'"%u for u in us[:n])))
q("truncate guerras,guerra_golpes,guerra_insc,push_fila,docs cascade;select 1")
R=cla('rg',19);P=cla('pq',9);
J=lambda s:json.loads(s) if s else None
t('membro simples não inscreve',J(q("select guerra_inscrever('rg',true)",R[5],True)).get('err')=='manda')
t('clã com 9 não entra',J(q("select guerra_inscrever('pq',true)",P[0],True)).get('err')=='poucos')
r=J(q("select guerra_inscrever('rg',true)",R[1],True));t('Hersir inscreve',r.get('ok'))
t('meia-noite de Lisboa',q("select to_char(ini at time zone 'Europe/Lisbon','HH24:MI') from guerra_insc")=='00:00')
t('pelo menos 12 horas para aceitar',q("select ini-now()>=interval '12 hours' and ini-now()<interval '36 hours' and guerra_meia_noite('2027-01-05 10:00+00'::timestamptz+interval '12 hours',1)='2027-01-06 00:00+00' and guerra_meia_noite('2027-01-05 13:00+00'::timestamptz+interval '12 hours',1)='2027-01-07 00:00+00' from guerra_insc")=='t')
C=lambda u,s,c='rg':J(q("select guerra_aceitar('%s',%s)"%(c,s),u,True))
t('quem declara já vai',q("select string_agg(uid,',') from guerra_vai")==R[1]);t('aviso a todos os outros',q("select count(*)||'/'||count(*) filter (where uid='%s') from push_fila where tag like 'w:i%%'"%R[1])=='18/0')
t('membro aceita, volta atrás e aceita',C(R[7],'true').get('ok') and C(R[7],'false').get('ok') and q("select count(*) from guerra_vai")=='1' and C(R[7],'true').get('ok') and q("select count(*) from guerra_vai")=='2')
t('de fora não aceita',C(P[0],'true').get('err')=='fora');t('sem guerra declarada não aceita',C(P[0],'true','pq').get('err')=='tarde')
t('a página diz quem vai',len(J(q("select guerra_ver('rg')",R[3],True))['vai'])==2)
q("update guerra_insc set ini=guerra_meia_noite(now(),0);select 1");q("select guerra_tick(now())")
t('com 2 aceites a guerra espera pela noite seguinte',q("select (select count(*) from guerras)||'/'||(select count(*) from guerra_insc where ini=guerra_meia_noite(now(),1))||'/'||(select count(*) from guerra_vai)")=='0/1/2')
todos('rg',R,12)
q("update guerra_insc set ini=guerra_meia_noite(now(),0);select 1");q("select guerra_tick(now())")
t('só entra quem aceitou (12 de 19)',q("select na||'/'||nb||'/'||(select count(*) from guerra_insc)||'/'||(select count(*) from guerra_vai) from guerras")=='12/12/0/0')
t('quem não aceitou não ataca',J(q("select guerra_atacar(%s,'b1','[1,1]')"%q("select id from guerras"),R[15],True)).get('err')=='fora')
q("truncate guerras,guerra_golpes,guerra_insc,push_fila cascade;select 1");q("select guerra_inscrever('rg',true)",R[1],True);todos('rg',R)
q("select guerra_tick(now())");t('antes da meia-noite nada acontece',q("select count(*) from guerras")=='0')
q("update guerra_insc set ini=guerra_meia_noite(now(),0);select 1");q("select guerra_tick(now())")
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
# dois clãs de jogadores e a regra dos 3 dias
q("truncate guerras,guerra_golpes,guerra_insc cascade;select 1");X=cla('xx',23)
for c,u in(('rg',R),('xx',X)):q("select guerra_inscrever('%s',true)"%c,u[0],True);todos(c,u)
q("update guerra_insc set ini=guerra_meia_noite(now(),0);select 1");q("select guerra_tick(now())");t('dois clãs parecidos defrontam-se',q("select count(*)||a||b from guerras group by a,b") in('1rgxx','1xxrg'))
q("update guerras set fim=now()+interval '3 days';select 1");t('não se inscreve com guerra a decorrer',J(q("select guerra_inscrever('rg',true)",R[0],True)).get('err')=='guerra')
q("update guerras set fim=guerra_meia_noite(now(),0)-interval '1 day',res='{}';insert into guerra_insc select c,guerra_meia_noite(now(),0) from unnest(array['rg','xx']) c;select 1");todos('rg',R);todos('xx',X);q("select guerra_tick(now())");t('3 dias sem repetir: vão para clãs do jogo',q("select count(*) from guerras where b like 'bot:%'")=='2')
q("truncate guerras,guerra_golpes,guerra_insc cascade;select 1");Z=cla('zz',19,1.6);q("insert into guerra_insc select c,guerra_meia_noite(now(),0) from unnest(array['rg','zz']) c;select 1");todos('rg',R);todos('zz',Z);q("select guerra_tick(now())");t('clã muito mais forte não apanha o fraco',q("select count(*) from guerras where b like 'bot:%'")=='2')
print('FALHAS:',ok)
