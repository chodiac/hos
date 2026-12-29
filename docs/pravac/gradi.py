import re
logo=re.sub(r'<!--.*?-->\s*','',open('logo-PRIVREMENO.svg',encoding='utf8').read()).replace('<svg','<svg class="logo" role="img" aria-label="HOS (privremeni logo)"')
plan='''<svg class="plan" viewBox="0 0 150 132" fill="none" stroke="currentColor" stroke-width="1.6">
<path class="on" d="M46 92h34v36H46z" stroke="none"/>
<path d="M46 98v30h34V92M46 92h20M40 50v42h6M40 50h62v14M102 74v18H76M102 50h40v32h-40M102 82v46h40V82M8 50h32M8 50v42h32M8 50V6h56v44M64 6h78v44"/>
<circle cx="63" cy="112" r="4" fill="currentColor" stroke="none"/></svg>'''
btnB='<a class="b b2" href="#"><svg viewBox="0 0 300 74" preserveAspectRatio="none" aria-hidden="true"><path d="M2 0V32Q2 48 18 48H282Q298 48 298 64V74"/><path class="s" d="M297 0V28M3 62V74"/></svg><span>Započnite projekat</span></a>'
btnA='<a class="b b1" href="#"><span>Započnite projekat</span></a>'
btnC='<a class="b b3" href="#"><i></i><span>Započnite projekat</span></a>'
hero=lambda img,h,p,b,cls='': f'''<section class="k {cls}"><img src="{img}" alt="">{logo}<div class="gd"><a href="#">Klasičan prikaz</a><a href="#">EN</a></div>
<div class="t"><h1>{h}</h1><p>{p}</p></div><div class="akc">{b}</div><div class="pl">{plan if cls!='db' else plan.replace('M46 92h34v36H46z','M40 50h62v42H40z').replace('cx="63" cy="112"','cx="71" cy="71"')}<span>{'Ulaz' if cls!='db' else 'Dnevni boravak'}<small>{'Početna' if cls!='db' else 'Projekti'}</small></span></div></section>'''
F=[('Melodrama','Switzer','Najbliži logou: isti tanko-debeli potez, bez serifa, okruglo O. Preporuka.'),('Belleza','Hanken Grotesk','Mirniji i topliji, manje kontrasta. Najčitljiviji u malim veličinama.'),('Boska','General Sans','Urednički, sa serifima. Najklasičniji, najudaljeniji od logoa.')]
fonts=''.join(f'''<article style="--d:'{a}';--s:'{b}'"><h2>Đačka soba, šuštanje ćilibara, žuto svetlo</h2><div><p>Od prve skice do poslednjeg detalja, naš cilj je stvaranje autentičnih i sofisticiranih ambijenata. Čaša, ćilim, žbun, đak, šešir.</p><dl><dt>Boys’ Room</dt><dd>Kragujevac, 16 m²</dd></dl></div><footer><b>{a} + {b}</b><span>{c}</span></footer></article>''' for a,b,c in F)
css='''
@import url("https://fonts.googleapis.com/css2?family=Belleza&family=Hanken+Grotesk:wght@400;500&display=block");
@import url("https://api.fontshare.com/v2/css?f[]=melodrama@400,500&f[]=boska@300,400&f[]=switzer@400,500&f[]=general-sans@400,500&display=block");
:root{--d:'Melodrama';--s:'Switzer';--esp:#1E140D;--krem:#F9F4F1;--krem2:#E0CDC3;--kamen:#B8A28A;--hr:#53361F}
*{box-sizing:border-box;margin:0}body{background:var(--esp);color:var(--krem);font:400 17px/1.5 var(--s),sans-serif}
a{color:inherit;text-decoration:none}
.k{position:relative;aspect-ratio:16/9;overflow:hidden;container-type:inline-size}.k>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.k .logo{position:absolute;left:3.2cqw;top:3cqw;width:7.2cqw;color:var(--krem2)}
.gd{position:absolute;right:3.2cqw;top:3cqw;display:flex;gap:2cqw;font-size:max(12px,1.05cqw)}
.t{position:absolute;left:19.2cqw;top:8.3cqw;width:42cqw}.t h1{font:400 4.7cqw/1.02 var(--d);letter-spacing:-.005em;color:var(--krem)}
.t p{margin-top:1.2cqw;font-size:max(13px,1.22cqw);max-width:19cqw;line-height:1.45;color:var(--krem2)}
.db .t{left:3.2cqw;top:auto;bottom:11cqw;width:30cqw}.db::before{content:"";position:absolute;inset:0;z-index:0;background:linear-gradient(0deg,#1E140De0 0,#1E140D99 16%,#1E140D00 42%),linear-gradient(180deg,#1E140Dcc 0,#1E140D00 20%)}.db>img{z-index:-1}.db{isolation:isolate}.db .t h1{font-size:4.2cqw}.db .t p{max-width:24cqw}
.akc{position:absolute;left:3.2cqw;bottom:3.4cqw}
.pl{position:absolute;right:3.2cqw;bottom:3cqw;display:flex;flex-direction:column;align-items:flex-end;gap:.6cqw;text-align:right;font-size:max(13px,1.1cqw);line-height:1.3;color:var(--krem)}.pl small{display:block;color:var(--krem2);font-size:max(12px,.95cqw)}
.plan{width:9.4cqw;color:var(--krem2)}.plan .on{fill:var(--krem2);fill-opacity:.28}
.b{position:relative;display:inline-flex;align-items:center;min-height:60px;font:500 18px/1 var(--s);white-space:nowrap}
/* 1 plocica uzorka */
.b1{padding:0 34px 0 30px;color:var(--krem);background:url(orah.jpg) center/cover;border-radius:0 0 22px 0;box-shadow:inset 0 1px 0 #ffffff2e,inset 0 -2px 0 #00000080,0 1px 0 #000}
.b1::before{content:"";position:absolute;left:12px;top:12px;width:7px;height:7px;border-radius:50%;background:#120A06;box-shadow:inset 0 1px 2px #000,0 1px 0 #ffffff30}.b1 span{padding-left:8px;text-shadow:0 1px 2px #000a}
.b1.h{transform:translateY(-3px) rotate(-1.2deg);background-image:url(orah2.jpg)}.b1.h::before{background:#FFC98A;box-shadow:0 0 12px 3px #FFB060}.b1.p{transform:translateY(2px);box-shadow:inset 0 4px 10px #000c}
/* 2 linija H */
.b2{width:290px;height:74px;padding:0 24px 26px 26px;color:var(--krem)}.b2 svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible;fill:none;stroke:var(--krem2);stroke-width:2.2}.b2 path{vector-effect:non-scaling-stroke}.b2 .s{stroke-width:5}
.b2.h svg path:first-child{stroke-width:5;stroke:#FFD9AE}.b2.h{text-shadow:0 0 18px #FFB060aa}.b2.p{transform:translateY(3px)}.b2.p svg path:first-child{stroke-width:8}
/* 3 svetlo u nisi */
.b3{padding:0 34px 0 58px;background:#15100C;border-radius:0 0 22px 0;color:var(--krem);border-top:1px solid #4a3625}.b3 i{position:absolute;left:24px;top:16px;bottom:16px;width:14px;border-radius:0 0 5px 0;background:#2b1f16}
.b3.h{background:linear-gradient(90deg,#8a5a30,#2a1c12 62%)}.b3.h i{background:#FFE0B8;box-shadow:0 0 22px 6px #FFB060}.b3.p i{height:14px;top:30px}
.tabla{padding:70px 3.2vw}.tabla>h3{font:400 40px/1.1 var(--d);margin-bottom:34px}
.f article{border-top:1px solid var(--hr);padding:26px 0 40px;font-family:var(--s),sans-serif}.f h2{font:400 84px/1.02 var(--d);margin-bottom:22px;max-width:15em;letter-spacing:-.005em}.f div{display:flex;gap:70px}.f p{max-width:34em}.f dl{font-size:15px}.f dt{font:400 26px/1.2 var(--d)}.f dd{margin:0;color:var(--kamen)}.f footer{margin-top:20px;font-size:15px;color:var(--kamen);display:flex;gap:18px}.f footer b{color:var(--krem);font-weight:500}
.d{display:grid;grid-template-columns:230px repeat(3,1fr);gap:44px 30px;align-items:center}.d em{font-style:normal;color:var(--kamen);font-size:15px}.d strong{font:400 25px/1.2 var(--d);display:block}
.n{display:grid;grid-template-columns:1fr 1fr;gap:60px;margin-top:80px;align-items:end}.n .plan{width:300px;color:var(--krem2)}.lep{position:relative;height:270px}.lep span{position:absolute;left:10px;bottom:0;width:86px;height:220px;transform-origin:50% 94%;border-radius:0 0 20px 0;padding:14px 10px;font-size:13px;line-height:1.2;box-shadow:0 0 0 1px #0006}
@media(max-width:700px){.k{aspect-ratio:9/16}}
'''
R=['Ulaz','Projekti','Materijali','Proces','O nama','Kontakt']; C=['#361804','#53361F','#6B4F39','#835E39','#A88F75','#E0CDC3']
lep=''.join(f'<span style="background:{c};color:{"#1E140D" if i>3 else "#F9F4F1"};transform:translateX(190px) rotate({-60+i*24}deg)">{r}</span>' for i,(r,c) in enumerate(zip(R,C)))
row=lambda n,d,b:f'<div><strong>{n}</strong><em>{d}</em></div>'+''.join(f'<div>{b.replace("class=\"b ",f"class=\"b {x} ")}</div>' for x in ('','h','p'))
html=f'''<!doctype html><html lang=sr-Latn><meta charset=utf-8><meta name=viewport content="width=device-width"><title>HOS, prvi pravac</title><style>{css}</style>
{hero('ulaz.jpg','Od prve skice<br>do poslednjeg detalja','Kreiramo prostore gde estetika prati funkcionalnost.',btnB)}
{hero('dnevni.jpg','Projekti','Uđite u sliku i pogledajte prostor koji je iza nje.',btnB,'db')}
<section class="tabla f"><h3>Tri para fontova</h3>{fonts}</section>
<section class="tabla"><h3>Glavno dugme</h3><div class="d"><em></em><em>Mirno</em><em>Prelaz mišem, fokus</em><em>Pritisak</em>
{row('Linija H','Linija iz logoa nosi tekst. Prelazom podeblja kao potez u slovu.',btnB)}{row('Pločica uzorka','Komad oraha sa table. Podigne se, u rupici se upali svetlo.',btnA)}{row('Svetlo u niši','Skrivena LED traka se pali i oboji ploču.',btnC)}</div>
<div class="n"><div><h3 style="font:400 40px/1.1 var(--d);margin-bottom:24px">Navigacija: osnova stana</h3>{plan.replace('</svg>',''.join(f'<text x="{x}" y="{y}" font-size="6" text-anchor="middle" fill="currentColor" stroke="none">{t}</text>' for x,y,t in ((63,124,'Početna'),(71,73,'Projekti'),(36,30,'Materijali'),(24,73,'Proces'),(103,30,'O nama'),(122,107,'Kontakt')))+'</svg>').replace('class="plan"','class="plan" style="width:380px"')}</div><div><h3 style="font:400 40px/1.1 var(--d);margin-bottom:24px">Navigacija: lepeza uzoraka</h3><div class="lep">{lep}</div></div></div></section></html>'''
open('index.html','w',encoding='utf8').write(html)
