import json, os, numpy as np, soundfile as sf, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voz_piper import engine, say
SPEED = float(sys.argv[1]); SPEED2 = float(sys.argv[2])
texts = [l[2] for l in json.load(open(os.path.join(HERE, 'lines.json')))]
t = engine()
clips = []
for x in texts:
    a, sr = say(t, x, SPEED if len(clips) < 3 else SPEED2); clips.append(a)
durs = [len(a)/sr for a in clips]
# shots viejos (para la animación) y armado de la línea de tiempo nueva
OLD = [5.6, 5.0, 4.0, 6.4, 4.4, 5.4, 4.8, 5.0, 4.0, 6.4]
MIN = [0]*10
lead = 0.0; gap = 0.12
starts, shots, cur = [], [], 0.0
for i, d in enumerate(durs):
    g = gap if i < 2 else 0.38
    L = max((0.15 if i==0 else lead) + d + g, MIN[i])
    if i == len(durs) - 1: L = d + 2.6   # cierre: CTA + logo
    starts.append(round(cur + (0.15 if i==0 else lead), 3)); shots.append([round(cur, 3), round(cur + L, 3)]); cur += L
total = round(cur, 3)
track = np.zeros(int(total*sr) + sr, np.float32)
for s, a in zip(starts, clips):
    i0 = int(s*sr); track[i0:i0+len(a)] += a
track = track[:int(total*sr)]
sf.write(os.path.join(HERE, 'voz.wav'), track/np.abs(track).max()*.89, sr)
json.dump({'durs': [round(d, 3) for d in durs], 'starts': starts, 'shots': shots, 'total': total}, open(os.path.join(HERE, 'timeline3.json'), 'w'))
print('total', total); print([round(d, 2) for d in durs])
