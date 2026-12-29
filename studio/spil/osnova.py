# Osnova stana za pozadinu spila (Podloga.tsx, varijanta 1). Izmisljen raspored, nije nijedan od projekata.
# python studio/spil/osnova.py -> public/3d/spil/osnova_polje.webp (R = rastojanje do zida) i osnova_pod.webp (pod i crtez namestaja)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
W, H, S = 20.0, 12.5, 128          # metri, piksela po metru
w, h = int(W*S), int(H*S); rng = np.random.default_rng(7)
D = .2                             # debljina zida
zid = Image.new('L', (w, h), 0); dz = ImageDraw.Draw(zid)
def Z(x0, y0, x1, y1, vrata=()):   # zid po osi, sa otvorima (od, do) duz ose
    vert = x0 == x1; a, b = (y0, y1) if vert else (x0, x1); t = a
    for o, d in [*sorted(vrata), (b, b)]:
        r = (x0-D/2, t, x0+D/2, o) if vert else (t, y0-D/2, o, y0+D/2)
        if o > t: dz.rectangle([v*S for v in r], fill=255)
        t = d
Z(5.3, -.1, 5.3, 12.6, [(3.0, 4.0), (6.3, 7.5), (10.3, 11.2)])
Z(-.1, 4.7, 5.3, 4.7, [(3.5, 4.4)]); Z(-.1, 8.7, 5.3, 8.7, [(1.0, 1.9)])
Z(2.5, 8.7, 2.5, 12.6, [(9.6, 10.5)])
Z(5.3, 2.1, 12.4, 2.1, [(6.4, 7.4), (10.2, 11.1)]); Z(9.0, -.1, 9.0, 2.1, [(.5, 1.3)]); Z(12.4, -.1, 12.4, 4.4, [(2.5, 3.4)])
Z(12.4, 4.4, 16.0, 4.4, [(13.2, 14.2)]); Z(16.0, -.1, 16.0, 12.6, [(1.2, 2.2), (5.6, 7.6), (9.7, 10.6)]); Z(16.0, 4.4, 20.1, 4.4, [(18.2, 19.1)]); Z(16.0, 8.4, 20.1, 8.4, [(17.0, 17.9)])
Z(5.3, 9.6, 16.0, 9.6, [(7.0, 8.0), (11.0, 13.4)]); Z(10.0, 9.6, 10.0, 12.6, [(10.6, 11.5)])
for x, y in [(8.6, 5.6), (12.4, 6.6)]: dz.rectangle([(x-.17)*S, (y-.17)*S, (x+.17)*S, (y+.17)*S], fill=255)
z = np.asarray(zid) > 127
sd = (edt(~z) - edt(z)) / S         # metri, + je prostor
polje = np.clip((sd + .25) / 2.25, 0, 1)
P = Image.fromarray((polje*65535).astype(np.uint16)).resize((w//2, h//2), Image.BILINEAR); P = np.asarray(P).astype(np.uint32)
Image.fromarray(np.dstack([P >> 8, P & 255, P*0]).astype(np.uint8)).save('public/3d/spil/osnova_polje.webp', lossless=True, method=6)

# pod: svaka prostorija svoj materijal
yy, xx = np.mgrid[0:h, 0:w] / S
def sum_(sx, sy): n = gf(rng.standard_normal((h, w)), (sy, sx)); return n / n.std()
fino, god, mrlja = sum_(.8, .8), sum_(26, 1.1), sum_(90, 70)
godv = sum_(1.1, 26)
def daske(vert, sir=.16, duz=1.6):
    a, b = (xx, yy) if vert else (yy, xx); i = np.floor(a/sir); b2 = b + (i*.618 % 1)*duz; j = np.floor(b2/duz)
    r = np.sin(i*127.1 + j*311.7)*43758.5; r -= np.floor(r); f = np.minimum(np.minimum(a % sir, sir - a % sir), np.minimum(b2 % duz, duz - b2 % duz))
    return (.82 + .3*r + .06*(godv if vert else god))*np.clip(f/.006, .45, 1)
def kljuc(s=.11, n=5):              # riblja kost
    c = .70711; u, v = (xx+yy)*c/s, (yy-xx)*c/s; iu, iv = np.floor(u), np.floor(v); m = np.mod(iu - iv, 2*n); hor = m < n
    fu, fv = u-iu, v-iv; d = np.where(hor, np.minimum(fv, 1-fv), np.minimum(fu, 1-fu))
    kraj = np.where(hor, np.where(m == 0, fu, np.where(m == n-1, 1-fu, 1)), np.where(m == n, 1-fv, np.where(m == 2*n-1, fv, 1)))
    k = np.where(hor, iv*17.3 + np.floor((iu-iv)/(2*n))*7.7, iu*29.1 + np.floor((iu-iv)/(2*n))*3.3 + 5); r = np.sin(k*12.9898)*43758.5; r -= np.floor(r)
    return (.80 + .3*r + np.where(hor, .07, -.07) + .035*fino)*np.clip(np.minimum(d, kraj)/.05, .45, 1)
def ploce(s=1.2):
    f = np.minimum(np.minimum(xx % s, s - xx % s), np.minimum(yy % s, s - yy % s)); r = np.sin(np.floor(xx/s)*41.3 + np.floor(yy/s)*289.1)*43758.5; r -= np.floor(r)
    zila = np.exp(-(np.abs(mrlja + .35*god)/.05)**1.0)
    return (.9 + .1*r + .07*mrlja + .16*zila + .02*fino)*np.clip(f/.009, .5, 1)
orah, hrast, kamen, tamni = np.array([.50, .285, .165]), np.array([.66, .47, .31]), np.array([.62, .52, .43]), np.array([.36, .30, .26])
A = np.zeros((h, w, 3)); soba = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
dv, dh, rk, pl = daske(True), daske(False), kljuc(), ploce(); pm = ploce(.6)
A[:] = rk[..., None]*orah
for q, t, c in [((0, 0, 5.3, 4.7), dh, hrast), ((0, 4.7, 5.3, 8.7), rk, orah), ((0, 8.7, 2.5, 12.5), pm, tamni), ((2.5, 8.7, 5.3, 12.5), pl, kamen), ((5.3, 0, 9, 2.1), pm, tamni), ((9, 0, 12.4, 2.1), pl, kamen), ((12.4, 0, 16, 4.4), dv, hrast), ((16, 0, 20, 4.4), dv, orah), ((16, 4.4, 20, 8.4), pl, kamen), ((16, 8.4, 20, 12.5), dh, hrast), ((5.3, 9.6, 10, 12.5), pl, kamen), ((10, 9.6, 16, 12.5), dv, orah)]:
    m = soba(*q); A[m] = (t[..., None]*c)[m]
# namestaj: tanke krem linije, kao na arhitektonskoj osnovi
L = Image.new('L', (w*2, h*2), 0); d = ImageDraw.Draw(L); s2 = S*2; deb = 6
def R(x, y, a, b, r=.05, f=None): d.rounded_rectangle([x*s2, y*s2, (x+a)*s2, (y+b)*s2], r*s2, outline=255, width=deb, fill=f)
def C(x, y, r): d.ellipse([(x-r)*s2, (y-r)*s2, (x+r)*s2, (y+r)*s2], outline=255, width=deb)
def l(*p): d.line([(x*s2, y*s2) for x, y in p], fill=255, width=deb)
def krevet(x, y, a, b): R(x, y, a, b, .08); R(x+.12, y+.1, a/2-.17, .42, .1); R(x+a/2+.05, y+.1, a/2-.17, .42, .1); l((x, y+.75), (x+a, y+.75)); l((x, y+1.05), (x+a, y+.75))
def sofa(x, y, a, b, n): R(x, y, a, b, .14); R(x+.2, y+.24, a-.4, b-.24, .06); [l((x+.2+(a-.4)*k/n, y+.24), (x+.2+(a-.4)*k/n, y+b)) for k in range(1, n)]
def stolica(x, y): R(x-.22, y-.22, .44, .44, .1)
krevet(1.2, .25, 1.8, 2.1); R(.55, .25, .5, .45); R(3.15, .25, .5, .45); C(.8, .47, .12); C(3.4, .47, .12); R(.7, 1.4, 2.9, 2.1, .02)
sofa(.35, 7.55, 2.9, .95, 3); R(1.05, 6.2, 1.4, .7, .3); R(.5, 5.6, 2.6, 1.75, .02); C(4.5, 5.4, .33); C(4.5, 5.4, .2); R(.2, 4.95, 2.6, .32)
R(.2, 10.6, .85, 1.7, .2); R(.32, 10.72, .61, 1.46, .28); C(.62, 9.3, .2); R(3.0, 11.5, 2.0, .7); C(3.5, 11.85, .22); C(4.5, 11.85, .22)
R(5.6, .15, .6, 1.7); C(8.1, .5, .24); R(9.3, .15, 1.6, .6)
R(6.7, 4.0, 4.6, 3.6, .02); sofa(7.2, 7.0, 3.4, 1.0, 3); C(9.0, 5.2, .55); C(9.9, 5.5, .36); R(14.2, 5.4, 1.0, 2.6, .1); [stolica(x, y) for x in (13.85, 15.55) for y in (5.8, 6.7, 7.6)]
R(13.4, .4, 1.5, .7); stolica(14.15, 1.4); R(15.4, .5, .45, 3.2); krevet(17.2, .25, 1.8, 2.1); R(16.55, .25, .5, .45); R(19.15, .25, .5, .45); C(16.8, .47, .12); C(19.4, .47, .12)
R(19.25, 4.7, .6, 3.4); C(19.55, 5.6, .2); R(17.2, 5.6, .9, 1.7, .1); stolica(16.85, 6.0); stolica(16.85, 6.9); stolica(18.45, 6.0); stolica(18.45, 6.9)
C(18.2, 10.6, .7); [stolica(18.2+1.02*np.cos(q), 10.6+1.02*np.sin(q)) for q in (.8, 2.35, 3.95, 5.5)]; R(16.3, 11.9, 3.2, .45); sofa(11.2, 10.0, 2.6, .9, 2); C(14.6, 11.2, .4); R(5.6, 11.75, 3.9, .55)
# krila vrata: cetvrtina kruga
def vrata(x, y, r, a): d.arc([(x-r)*s2, (y-r)*s2, (x+r)*s2, (y+r)*s2], a, a+90, fill=170, width=4); q = np.radians(a); l((x, y), (x+r*np.cos(q), y+r*np.sin(q)))
for v in [(5.3, 3, 1, 0), (3.5, 4.7, .9, 0), (1, 8.7, .9, 0), (2.5, 9.6, .9, 0), (6.4, 2.1, 1, 0), (10.2, 2.1, .9, 0), (12.4, 2.5, .9, 0), (13.2, 4.4, 1, 0), (16, 1.2, 1, 0), (18.2, 4.4, .9, 0), (17, 8.4, .9, 0), (7, 9.6, 1, 0), (16, 9.7, .9, 0), (5.3, 10.3, .9, 0)]: vrata(*v)
ln = np.asarray(L.resize((w, h), Image.LANCZOS)) / 255.
ln = ln*(.34 + .66*np.clip((xx-3.6)/.8, 0, 1))  # levo stoje natpisi, crtez je tamo tisi
A = A*(1-ln[..., None]*.92) + np.array([1.0, .93, .86])*ln[..., None]*.92
Image.fromarray((np.clip(A, 0, 1)**(1/1.0)*255).astype(np.uint8)).save('public/3d/spil/osnova_pod.webp', quality=80, method=6)
