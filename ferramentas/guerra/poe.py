import json,re
p='/home/claude/min-kriger/index.html';s=open(p,encoding='utf8').read();E=json.load(open('/tmp/gw/elipses.json'))
s=re.sub(r'/\*GWE\*/.*?;/\*GWE\*/','/*GWE*/'+json.dumps(E,separators=(',',':')).replace('"','')+';/*GWE*/',s,count=1,flags=re.S);open(p,'w',encoding='utf8').write(s);print(len(E))
