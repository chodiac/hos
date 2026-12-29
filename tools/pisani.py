import sys, json, math, io, base64
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.perimeterPen import PerimeterPen
ulaz = json.load(sys.stdin); f = TTFont(io.BytesIO(base64.b64decode(ulaz['font']))); gs = f.getGlyphSet(); cm = f.getBestCmap(); EM = 1000 / f['head'].unitsPerEm; RED = 1060
vis = lambda c: (lambda b: (gs[cm[ord(c)]].draw(b), round(b.bounds[3] * EM))[1])(BoundsPen(gs)); xh, vv = vis('x'), vis('H') # visina malih i velikih slova
def crtez(red, i, ox):
    out = []
    for c, x in red:
        if c == ' ': continue
        g = gs[cm[ord(c)]]; b = BoundsPen(gs); g.draw(b); r = DecomposingRecordingPen(gs); g.draw(r); l = PerimeterPen(gs); g.draw(l)
        P = lambda q: f'{round(q[0] * EM + x + ox)} {round(i * RED - q[1] * EM)}'; d = ''
        for op, a in r.value:
            if op == 'moveTo': d += 'M' + P(a[0])
            elif op == 'lineTo': d += 'L' + P(a[0])
            elif op == 'curveTo': d += 'C' + ' '.join(map(P, a))
            elif op == 'qCurveTo':
                if a[-1] is None: a = a[:-1]; p0 = ((a[-1][0] + a[0][0]) / 2, (a[-1][1] + a[0][1]) / 2); d += 'M' + P(p0); a = a + (p0,) # kontura bez tacke na krivoj
                for k in range(len(a) - 1):
                    e = a[k + 1] if k == len(a) - 2 else ((a[k][0] + a[k + 1][0]) / 2, (a[k][1] + a[k + 1][1]) / 2)
                    d += 'Q' + P(a[k]) + ' ' + P(e)
            else: d += 'Z'
        B = [v * EM for v in b.bounds]; out.append((d, math.ceil(l.value * EM), i, (B[0] + x + ox, i * RED - B[3], B[2] + x + ox, i * RED - B[1]), c))
    return out
redovi_reci = lambda r: len(''.join(c for c, _ in r).rsplit(' ', 1)[0].replace(' ', '')) # koliko slova prvog reda ostaje samo crtez (poslednja rec je srafirana)
res = {}
for j, redovi in zip(['sr', 'en'], ulaz['mere']):
    S = []
    for i, r in enumerate(redovi):
        s = crtez(r, i, 0); m = min(q[3][0] for q in s if q[0]); S += crtez(r, i, -round(s[0][3][0]))
    B = [q[3] for q in S]; y0, x1, y1 = math.floor(min(b[1] for b in B)), math.ceil(max(b[2] for b in B)), math.ceil(max(b[3] for b in B))
    O = next(q[3] for q in S if q[4] in 'Oo') # prvo o: oko njega je krug od sestara
    res[j] = dict(okvir=[0, y0, x1, y1 - y0], xh=xh, vv=vv, red=RED, krug=[round((O[0] + O[2]) / 2), round((O[1] + O[3]) / 2), round(max(O[2] - O[0], O[3] - O[1]) / 2 * 1.075)], prvi=redovi_reci(redovi[0]), slova=[dict(d=q[0], l=q[1], x=round((q[3][0] + q[3][2]) / 2), y=round((q[3][1] + q[3][3]) / 2)) for q in S])
    print(j, res[j]['okvir'], len(S), 'slova', sum(len(q[0]) for q in S), 'bajtova, xh', xh, 'vv', vv, res[j]['krug'], res[j]['prvi'])
open('src/data/pisani.ts', 'w', encoding='utf8').write('// napravljeno sa tools/pisani.mjs, ne menjati rucno. Font Melodrama, ITF Free Font License\nexport const pisani = ' + json.dumps(res, separators=(',', ':')) + '\n')
