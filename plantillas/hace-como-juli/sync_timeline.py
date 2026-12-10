"""Copia la línea de tiempo de la voz (voz/timeline3.json) y los textos (voz/lines.json) a index.html.
Correr después de voz/voz_rapida.py y antes de render.py."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, 'voz', 'timeline3.json')))
L = json.load(open(os.path.join(HERE, 'voz', 'lines.json')))
p = os.path.join(HERE, 'index.html')
s = open(p, encoding='utf-8').read()
s = re.sub(r'<script>window\.VOICE=.*?</script>',
           f"<script>window.VOICE={json.dumps(T['durs'])};window.NEWSHOTS={json.dumps(T['shots'])};window.NEWSTARTS={json.dumps(T['starts'])};</script>",
           s, count=1)
s = re.sub(r'window\.DURATION=[0-9.]+;', f"window.DURATION={T['total']};", s)
a = s.index('const LINES=['); b = s.index('];', a)
body = "const LINES=[\n" + ",\n".join(f" [{l[0]},{l[1]},{json.dumps(l[2], ensure_ascii=False)}]" for l in L) + ",\n"
s = s[:a] + body + s[b:]
open(p, 'w', encoding='utf-8').write(s)
print('index.html sincronizado:', T['total'], 's')
