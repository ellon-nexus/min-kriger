#!/usr/bin/env python3
"""grab2.py saida.jpg ficheiro1 [ficheiro2 ...]
Junta os blocos ##A...##Z devolvidos pelo browser (dataURL em partes) e grava a imagem."""
import sys, json, re, base64
out = sys.argv[1]
s = ''
for f in sys.argv[2:]:
    t = ''.join(x.get('text', '') for x in json.load(open(f)))
    s += re.search(r'##A(.*?)##Z', t, re.S).group(1)
open(out, 'wb').write(base64.b64decode(s.split(',', 1)[1]))
print(out)
