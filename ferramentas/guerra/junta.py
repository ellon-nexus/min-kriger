import sys,glob,json,re,base64
T='/tmp/claude-tool-results/009b672d-98de-5209-b230-5136ddb14725'
s=''.join(re.search(r'##A(.*?)##Z',''.join(x['text'] for x in json.load(open(glob.glob(T+'/*'+k+'*')[0]))),re.S).group(1) for k in sys.argv[2:])
open(sys.argv[1],'wb').write(base64.b64decode(s.split(',',1)[1]))
