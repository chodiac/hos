// Sve povrsine dele jedan sejder: albedo x (dan + lampe) -> AgX tablica iz Blendera. Pre talasa ista povrsina je skica.
export const VERT = /* glsl */`
varying vec2 vUv; varying vec3 vW; varying vec3 vN;
void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`
export const ZAJEDNO = /* glsl */`
precision highp float; precision highp sampler3D;
uniform sampler3D lut; uniform vec3 uDan,uNise; uniform float uNoc,uLed,uTalas,uLin,uLinearno; uniform vec3 uNoga;
varying vec2 vUv; varying vec3 vW; varying vec3 vN;
const vec3 ESP=vec3(30.,20.,13.)/255., KREM=vec3(224.,205.,195.)/255.;
vec3 dek(vec3 t,float M){ return .004*(pow(vec3(M/.004+1.),t)-1.); }
vec3 agx(vec3 c){ vec3 t=(log2(max(c,0.)+.0009765625)+10.)/16.5; return texture(lut,clamp(t,0.,1.)*(31./32.)+.5/32.).rgb; }
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
// nise se pale polica po polica, odozdo na gore
float polica(vec3 w){ float z=abs(w.y); bool n=(w.x>.6&&w.x<1.04&&w.z<-4.19&&w.z>-4.55)||(w.x>1.28&&w.x<1.88&&w.z<-10.39); if(!n) return smoothstep(0.,1.,uLed); float i=floor(clamp((z-.4)/.47,0.,4.)); return smoothstep(0.,.12,uLed-i*.17); }
// dok se gledaju radovi: boje sobe se povuku ka tamnoplavoj, a suncane mrlje se umire
vec3 noc(vec3 c){ float l=dot(c,vec3(.25,.6,.15)); l=l/(1.+l*9.); return mix(c,c*.30/(1.+l*9.)+l*vec3(.37,.63,1.2),uNoc); }
// Sitan reljef u stvarnoj razmeri (studio/detalji): sl 0 malter, 1 plis, 2 lan, 3 bukle. Cita se po polozaju u prostoru, pa je ostar na svakoj daljini i ne zavisi od ispecene mape.
uniform highp sampler2DArray tDet; uniform float uDet;
vec3 uzmiR(vec2 p,float sl,vec2 gx,vec2 gy){ float e=max(1.2/1024.,.6*max(length(gx),length(gy))), h=textureGrad(tDet,vec3(p,sl),gx,gy).r-.5; return vec3(h,textureGrad(tDet,vec3(p+vec2(e,0.),sl),gx,gy).r-.5-h,textureGrad(tDet,vec3(p+vec2(0.,e),sl),gx,gy).r-.5-h); }
// x = visina, y = koliko je nagib okrenut svetlu (levo, gore, ka gledaocu)
vec2 reljef(vec3 N,float sl,float m,vec3 dx,vec3 dy){ vec3 w=pow(abs(N),vec3(7.)), p=vW/m, q; w/=w.x+w.y+w.z; dx/=m; dy/=m; vec2 r=vec2(0.); const vec3 L=vec3(-.62,.62,.48);
  if(w.x>.04){ q=uzmiR(p.zy,sl,dx.zy,dy.zy); r+=w.x*vec2(q.x,-dot(q.yz,L.zy)); }
  if(w.y>.04){ q=uzmiR(p.xz+.37,sl,dx.xz,dy.xz); r+=w.y*vec2(q.x,-dot(q.yz,L.xz)); }
  if(w.z>.04){ q=uzmiR(p.xy+.71,sl,dx.xy,dy.xy); r+=w.z*vec2(q.x,-dot(q.yz,L.xy)); } return r; }
float detalj(float sl){ if(uDet<.01) return 1.; vec3 dx=dFdx(vW),dy=dFdy(vW),N=normalize(vN); vec2 r;
  if(sl<.5){ r=reljef(N,0.,1.,dx,dy); vec2 v=reljef(N,0.,2.7,dx,dy); return clamp(1.+uDet*(r.x*.20+r.y*.85+v.x*.24+v.y*.50),.5,1.6); }
  if(sl<1.5){ r=reljef(N,1.,.40,dx,dy); return clamp(1.+uDet*(r.x*.34+r.y*.38),.5,1.6); }
  if(sl<2.5){ r=reljef(N,2.,.20,dx,dy); return clamp(1.+uDet*(r.x*.62+r.y*.55),.4,1.7); }
  r=reljef(N,3.,.25,dx,dy); return clamp(1.+uDet*(r.x*.62+r.y*.60),.4,1.7); }
vec4 izlaz(vec3 c, float a, float rub){
  vec3 w=vec3(vW.x,abs(vW.y),vW.z); float d=distance(w,uNoga)+ (n2(w.xy*3.+w.z*2.)-.5)*.30+(n2(w.xy*17.+w.zx*13.)-.5)*.07;
  float m=smoothstep(d-.01,d+.20,uTalas); if(uLinearno>.5) return vec4(c*m,a);
  float sk=step(d,uLin)*rub; vec3 s=mix(ESP,KREM,sk*.75);
  vec3 o=mix(s,agx(uNoc>0.?noc(c):c),m); float ivica=smoothstep(0.,.05,m)*(1.-smoothstep(.05,.45,m)); o+=KREM*ivica*.22*step(uTalas,13.);
  return vec4(o,a); }
`
export const POVRS = ZAJEDNO + /* glsl */`
uniform sampler2D tA,tD,tL; uniform float mD,mL,uRub,uRupa; uniform int uVrsta; // 1 zidovi, 2 sofa, 3 fotelja
void main(){
  if(uRupa>.5&&vW.x>-1.938&&vW.x<.038&&abs(vW.y)>1.032&&abs(vW.y)<2.388&&vW.z<-10.3) discard; // otvor na mestu platna, kroz njega se ulazi u biblioteku
  vec3 a=max(texture2D(tA,vUv).rgb,.03), d=texture2D(tD,vUv).rgb, l=texture2D(tL,vUv).rgb;
  vec3 c=a*(dek(d,mD)*uDan+dek(l,mL)*polica(vW)*uNise);
  if(uVrsta>0&&uLinearno<.5){ float y=dot(a,vec3(.3,.6,.1)), z=a.b/max(a.r,.001); // vrsta materijala se vidi iz boje: crni metal ostaje gladak, krem je lan, zasicena boja plis
    if(uVrsta==1){ float k=smoothstep(.045,.085,y); if(vW.z<-10.3&&vW.x>-1.96&&vW.x<.06&&abs(vW.y)>1.01&&abs(vW.y)<2.41) k=0.; if(k>0.) c*=mix(1.,detalj(0.),k); }
    else if(uVrsta==2){ if(y>.20) c*=detalj(2.); else if(y>.012&&z<.6) c*=detalj(1.); }
    else if(y>.25&&z>.42) c*=detalj(2.); }
  float f=1.-abs(dot(normalize(vN),normalize(cameraPosition-vW)));
  gl_FragColor=izlaz(c,1.,uRub*smoothstep(.72,.93,f)); }`
// Pod: ostar kamen (UV u metrima, svaka ploca svoj isecak table), a svetlo iz posebne mape po polozaju u prostoru.
export const POD = ZAJEDNO + /* glsl */`
uniform sampler2D tA,tD,tL,tO; uniform float mD,mL,uOdsjaj,uLod; uniform vec2 uEkran,uPom; uniform vec4 uOkvir;
const float PL=1.2, F2=.0013; const vec2 P0=vec2(-.62,-.44);
void main(){
  vec2 p=vec2(vW.x,-vW.z)-uPom, fw=max(fwidth(p),vec2(1e-5)); vec2 q=(p-P0)/PL, id=floor(q), u=(q-id)*PL; vec2 m=min(u,PL-u);
  vec2 su=vec2((p.x-uOkvir.x)/(uOkvir.z-uOkvir.x),1.-(p.y-uOkvir.y)/(uOkvir.w-uOkvir.y));
  // svaka ploca je iz drugog dela bloka: malo drugaciji ton
  float r1=h2(id+7.3), r2=h2(id+31.7); vec3 a=max(texture2D(tA,vUv).rgb,.03)*(.90+.20*r1)*mix(vec3(1.025,1.,.965),vec3(.98,1.,1.03),r2);
  // sitno zrno i mikro pore za blizinu; nestaje pre nego sto bi treperilo
  float s=max(fw.x,fw.y), z1=1.-smoothstep(.0006,.0022,s), z2=1.-smoothstep(.0016,.006,s); float g1=z1>0.?n2(p*900.)-.5:0., g2=z2>0.?n2(p*310.+9.)-.5:0.; a*=1.+g1*.20*z1+g2*.15*z2;
  vec3 d=texture2D(tD,su).rgb,l=texture2D(tL,su).rgb; vec3 c=a*(dek(d,mD)*uDan+dek(l,mL)*uLed*uNise);
  // fuga: 2.6 mm, pokrivenost piksela racunata tacno, pa je ravna i u daljini; dno je u senci, a obe ivice su oborene
  vec2 k=clamp((F2-m)/fw+.5,0.,1.)*min(vec2(1.),2.*F2/fw+.35); float fuga=max(k.x,k.y);
  vec2 iv=clamp((F2+.0016-m)/fw+.5,0.,1.)*(1.-k)*min(vec2(1.),.0016/fw); float osv=max(iv.x*step(u.x,.5*PL),iv.y*step(.5*PL,u.y)), sen=max(iv.x*step(.5*PL,u.x),iv.y*step(u.y,.5*PL));
  c*=(1.+osv*.38-sen*.30); c*=mix(1.,.20,fuga);
  if(p.y<4.15&&p.y>2.9){ // dodir nogu sa podom: uzan mrak uz samu ivicu, isti polozaj i okret kao stolica
  vec2 n=mat2(.99619,-.08716,.08716,.99619)*(p-vec2(-.5,3.38))+vec2(.31,0.); vec2 b1=abs(vec2(n.x-.036,abs(n.y)-.205))-vec2(.034,.033), b2=abs(vec2(n.x-.584,n.y))-vec2(.034,.236);
  float dn=min(length(max(b1,0.)),length(max(b2,0.))); c*=1.-.62*exp(-dn*dn/.00016)-.22*exp(-dn/.030); }
  if(uOdsjaj>.5){ vec2 e=gl_FragCoord.xy/uEkran; vec3 V=normalize(cameraPosition-vW); float lum=dot(a,vec3(.33)); float h=(n2(p*7.)-.5)*.007+(r1-.5)*.006+g2*.004*z2; vec3 r=vec3(0.);
    for(int i=0;i<5;i++){ float k5=float(i)-2.; r+=textureLod(tO,e+vec2(k5*.0032+h,k5*.010+h),uLod).rgb*(i==2?.3:(i==1||i==3)?.22:.13); }
    float F=.04+.58*pow(1.-max(V.y,0.),5.); c+=min(r,vec3(2.2))*uOdsjaj*F*(.75+.9*lum)*(1.-fuga); }
  gl_FragColor=izlaz(c,1.,0.); }`
export const TEPIH_V = /* glsl */`
attribute float sloj; varying vec2 vUv; varying vec3 vW; varying vec3 vN; varying float vS;
void main(){ vUv=uv; vS=sloj; vec4 w=modelMatrix*vec4(position,1.); w.y+=sign(modelMatrix[1][1])*sloj*.024; vW=w.xyz; vN=vec3(0,1,0); gl_Position=projectionMatrix*viewMatrix*w; }`
// vlakna: svaki sloj cita isti sum pomeren u pravcu nagiba, pa se slojevi spajaju u dlake
export const TEPIH = ZAJEDNO + /* glsl */`
uniform sampler2D tA,tD,tL; uniform float mD,mL; varying float vS;
void main(){ vec2 x=vW.xz; float u=n2(x*2.6)*6.28+n2(x*9.)*2.2; vec2 nag=vec2(cos(u),.6+sin(u))*.020*vS*vS;
  vec2 p=x-nag; float g=n2(p*48.), s=n2(p*170.), h=.50*s+.32*g+.18*n2(p*330.)+.16; if(vS>.02&&h<vS*.80+.06) discard;
  vec3 a=texture2D(tA,vUv).rgb*mix(.34,1.22,pow(vS,.8))*(.80+.40*s); vec3 d=texture2D(tD,vUv).rgb,l=texture2D(tL,vUv).rgb;
  vec3 c=dek(d,mD)*uDan+dek(l,mL)*uLed*uNise; gl_FragColor=izlaz(a*c,1.,0.); }`
export const SVETLA = ZAJEDNO + /* glsl */`void main(){ gl_FragColor=izlaz(vec3(1.,.68,.38)*30.*polica(vW)*uNise+vec3(.02),1.,.0); }`
export const LETVICA = ZAJEDNO + /* glsl */`void main(){ gl_FragColor=izlaz(vec3(.003,.002,.0014),1.,0.); }`
export const NEBO = ZAJEDNO + /* glsl */`void main(){ float t=clamp((vW.y+1.)/6.,0.,1.); gl_FragColor=izlaz(mix(vec3(1.15,1.,.86),vec3(.62,.86,1.25),t)*uDan,1.,0.); }`
export const STAKLO = ZAJEDNO + /* glsl */`
uniform sampler2D tP; uniform float mP;
void main(){ vec3 V=normalize(vW-cameraPosition), N=normalize(vN); if(abs(N.y)>.5) N=vec3(0.,sign(N.y),0.); vec3 r=reflect(V,N); vec2 u=vec2(atan(r.x,-r.z)/6.2831853+.5,.5-asin(clamp(r.y,-1.,1.))/3.1415927);
  vec3 e=texture2D(tP,u).rgb; e=dek(e,mP); float F=.04+.96*pow(1.-abs(dot(V,N)),5.); vec4 o=izlaz(e*F*uDan+vec3(.0015),1.-.30*(1.-F),0.); gl_FragColor=vec4(o.rgb,o.a*smoothstep(8.,9.2,uTalas)); }`
export const LINIJE_V = /* glsl */`
attribute vec3 a1,b1; uniform vec2 uEkran; uniform float uDeb; varying vec3 vW; varying float vS;
void main(){ vec4 A=projectionMatrix*viewMatrix*vec4(a1,1.),B=projectionMatrix*viewMatrix*vec4(b1,1.); float e=.05; if(A.w<e){A=mix(A,B,(e-A.w)/(B.w-A.w));} if(B.w<e){B=mix(B,A,(e-B.w)/(A.w-B.w));}
  vec2 d=(B.xy/B.w-A.xy/A.w)*uEkran; d=length(d)>1e-4?normalize(d):vec2(1,0); vec4 p=mix(A,B,position.x); vW=mix(a1,b1,position.x); p.xy+=vec2(-d.y,d.x)*position.y*uDeb/uEkran*p.w; p.z-=.0009*p.w; vS=position.y; gl_Position=p; }`
export const LINIJE = /* glsl */`
precision highp float; uniform float uLin,uTalas; uniform vec3 uNoga; varying vec3 vW; varying float vS;
void main(){ float d=distance(vW,uNoga); if(d>uLin) discard; float vrh=1.-smoothstep(0.,.6,uLin-d); float a=(1.-smoothstep(d-.1,d+.2,uTalas))*mix(.62,1.,vrh)*(1.-smoothstep(5.,13.,d)*.55)*(1.-smoothstep(.55,1.,abs(vS))); gl_FragColor=vec4(vec3(224.,205.,195.)/255.,a); }`

// Platno u dnevnom boravku: preko stare slike prodje crtez linijom, a za njim talas koji ga pretvara u novu sliku. Bez slike (uA/uB = 0) vidi se apstraktna slika ispecena na zidu.
export const PLATNO = ZAJEDNO + /* glsl */`
uniform sampler2D pA,pB,lB; uniform float uA,uB,uT,uOtvor;
void main(){
  vec2 q=vec2(vUv.x*1.457,vUv.y); float d=distance(q,vec2(.06,.04))+(n2(q*7.)-.5)*.13+(n2(q*34.)-.5)*.04;
  float f1=mix(-.12,1.95,smoothstep(0.,.66,uT)), f2=mix(-.12,1.95,smoothstep(.34,1.,uT));
  float c=smoothstep(d-.006,d+.02,f1), m=smoothstep(d-.01,d+.13,f2);
  if((uA<.5&&c<.002)||((uB<.5||uOtvor>.5)&&m>.5)) discard;
  vec3 crt=ESP*1.1+(KREM-ESP)*texture2D(lB,vUv).r*.85*uB; float vrh=c*(1.-smoothstep(0.,.10,f1-d)); crt+=KREM*vrh*.20;
  if(uOtvor>.5){ vec3 k=mix(uA>.5?texture2D(pA,vUv).rgb:ESP,crt,c)+KREM*smoothstep(0.,.5,m)*.55; gl_FragColor=vec4(uLinearno>.5?pow(k,vec3(2.2))*.8:k,1.); return; }
  vec3 o=mix(uA>.5?texture2D(pA,vUv).rgb:ESP,crt,c); o=mix(o,uB>.5?texture2D(pB,vUv).rgb:ESP,m);
  float iv=smoothstep(0.,.05,m)*(1.-smoothstep(.05,.45,m)); o+=KREM*iv*.22;
  gl_FragColor=vec4(uLinearno>.5?pow(o,vec3(2.2))*.8:o,1.); }`

// Biblioteka: isti sejderi, ali se nista ne crta ispred zida dnevnog boravka
const iza = (f: string) => f.replace('void main(){', 'void main(){ if(vW.z>-10.37) discard;')
export const B_POVRS = iza(POVRS.replace('max(texture2D(tA,vUv).rgb,.03)', 'texture2D(tA,vUv).rgb')), B_POD = iza(POD), B_SVETLA = iza(SVETLA)
/** Povrsina kojoj se menja materijal: novi se siri od mesta dodira (uPog) do poluprecnika uR, u metrima. */
export const B_MAT = iza(ZAJEDNO + /* glsl */`
uniform sampler2D tA,tD,tA2,tD2; uniform float mD,mD2,uR,uDt,uDt2; uniform vec3 uPog; // uDt = vrsta reljefa, -1 = bez
void main(){
  vec3 c=texture2D(tA,vUv).rgb*dek(texture2D(tD,vUv).rgb,mD), kr=vec3(0.); if(uDt>-.5&&uLinearno<.5) c*=detalj(uDt);
  if(uR>0.){ vec3 w=vec3(vW.x,abs(vW.y),vW.z); vec2 q=w.xy+w.z*.8; float d=distance(vW,uPog)+(n2(q*1.05)-.5)*.40*smoothstep(0.,.8,uR)+(n2(q*3.2)-.5)*.035;
    vec3 n=texture2D(tA2,vUv).rgb*dek(texture2D(tD2,vUv).rgb,mD2); if(uDt2>-.5&&uLinearno<.5) n*=detalj(uDt2); float px=max(fwidth(d),.0008), t=smoothstep(-px-.05,px,uR-d); c=mix(c,n,t);
    float r=max(px*1.3,.009), e=(d-uR)/r, u=max(uR-d,0.)/.16; kr=KREM*(exp(-e*e)*.40+exp(-u*u)*step(d,uR)*.09)*smoothstep(0.,.12,uR); }
  // izbliza: sitno zrno, da povrsina ostane ostra kad kamera pridje
  float s=max(max(fwidth(vW.x),fwidth(vW.y)),1e-5), z=1.-smoothstep(.0007,.0022,s); if(z>0.) c*=1.+((n2(vW.xy*vec2(820.,260.))-.5)*.16+(n2(vW.xy*340.+vW.z*300.)-.5)*.12)*z;
  vec4 o=izlaz(c*uDan,1.,0.); gl_FragColor=vec4(o.rgb+(uLinearno>.5?vec3(0.):kr),1.); }`)

/** Stub uzoraka: izabrani uzorak izadje iz stuba i malo je svetliji. uIst = koliko je koji izvucen 0..1. */
export const B_UZORCI_V = /* glsl */`
varying vec2 vUv; varying vec3 vW; varying vec3 vN; varying float vI; uniform float uIst[9],uVrh[9]; uniform float uBaza,uPut,uH;
void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); float z=abs(w.y-uBaza); vI=0.; for(int i=0;i<9;i++) if(z<uVrh[i]+.008&&z>uVrh[i]-uH-.008) vI=uIst[i];
  w.z+=vI*uPut; vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`
export const B_UZORCI = iza(ZAJEDNO + /* glsl */`
uniform sampler2D tA,tD; uniform float mD; varying float vI;
void main(){ gl_FragColor=izlaz(texture2D(tA,vUv).rgb*dek(texture2D(tD,vUv).rgb,mD)*uDan*mix(.74,1.12,vI),1.,0.); }`)
