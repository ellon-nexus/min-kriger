# Extrai a imagem base64 de um resultado guardado do javascript_tool. Uso: grab.py ficheiro_resultado saida.jpg
import json,re,base64,sys
d=json.load(open(sys.argv[1]));t=''.join(x.get('text','') for x in d)
m=re.search(r'data:image/\w+;base64,([A-Za-z0-9+/=]+)',t);open(sys.argv[2],'wb').write(base64.b64decode(m.group(1)));print(sys.argv[2])
