// Radni sto: isti racun svetla i ista tablica boja kao u kuci, ali bez skice i nocnog svetla. Svetlo je peceno za ekspoziciju 1.2, tablica je za 1.45.
const ZAJ = /* glsl */`
precision highp float; precision highp sampler3D;
uniform sampler3D lut; uniform float uVece; varying vec2 vUv; varying vec3 vW;
const vec3 KREM=vec3(224.,205.,195.)/255., ESP=vec3(30.,20.,13.)/255.; uniform float uSpust; const float EKS=.841;
vec3 dek(vec3 t,float M){ return .004*(pow(vec3(M/.004+1.),t)-1.); }
vec3 agx(vec3 c){ vec3 t=(log2(max(c*EKS,0.)+.0009765625)+10.)/16.5; return texture(lut,clamp(t,0.,1.)*(31./32.)+.5/32.).rgb; }
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
`
const PAPIR = /* glsl */`
uniform sampler2D tA,tS1,tS2,tS3,tS4; uniform float uM4,uZid,uKraj; uniform vec3 uM; uniform vec4 uObl; uniform float uSoba; uniform vec3 uOl1,uOl2; uniform vec4 uUz[3]; uniform vec4 uUd[3];
const vec2 SUN=vec2(1.467,.733); // pomeraj senke po metru visine
vec3 svetlo(vec2 p){ vec2 u=vec2((p.x-uObl.x)/(uObl.z-uObl.x),1.-(p.y-uObl.y)/(uObl.w-uObl.y));
  vec3 a=dek(texture2D(tS1,u).rgb,uM.x), b=dek(texture2D(tS2,u).rgb,uM.y), c=dek(texture2D(tS3,u).rgb,uM.z); vec3 l=mix(mix(a,b,uSoba),c,uVece); if(uZid>0.) l=mix(l,dek(texture2D(tS4,u).rgb,uM4),uZid);
  // senke onoga sto se krece: olovka i tri uzorka
  float s=0., ao=0.; vec2 A=uOl1.xy+SUN*uOl1.z,B=uOl2.xy+SUN*uOl2.z,ab=B-A; float t=clamp(dot(p-A,ab)/dot(ab,ab),0.,1.), h=mix(uOl1.z,uOl2.z,t); s=1.-smoothstep(-.02,.03+h*.05,length(p-A-ab*t)-.072*smoothstep(0.,.11,t));
  for(int i=0;i<3;i++){ vec4 q=uUz[i],d=uUd[i]; if(d.x<.01) continue; float cs=cos(q.w),sn=sin(q.w),m=9.; for(int j=0;j<3;j++){ vec2 r=p-q.xy-SUN*(q.z+d.z*float(j)*.5); r=vec2(cs*r.x+sn*r.y,-sn*r.x+cs*r.y); vec2 k=abs(r)-d.xy; m=min(m,length(max(k,0.))+min(max(k.x,k.y),0.)); }
    s=max(s,1.-smoothstep(-.02,.025+q.z*.10,m)); vec2 r=p-q.xy; r=vec2(cs*r.x+sn*r.y,-sn*r.x+cs*r.y); vec2 k=abs(r)-d.xy; ao=max(ao,.45*exp(-max(length(max(k,0.)),0.)*7.)*exp(-q.z*3.)); }
  float jak=smoothstep(.25,.9,dot(l,vec3(.333))); return l*(1.-s*mix(.35,.74,jak)*(1.-.7*uVece))*(1.-ao); }
`
export const STO_V = /* glsl */`varying vec2 vUv; varying vec3 vW; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`
// Sto i papir. Dok uPrelaz ne stigne do kraja, talas ih otkriva preko biblioteke; tada je na papiru crtez iste biblioteke, tacno na mestu.
export const STO_F = ZAJ + PAPIR + /* glsl */`
uniform sampler2D tDek; uniform vec4 uDek; uniform float uDekJ,uPrelaz,uMs; uniform vec2 uEkran; uniform sampler2D tSir;
void main(){ vec2 p=vec2(vW.x,-vW.z); float vrh=0.;
  if(uPrelaz<1.){ vec2 e=gl_FragCoord.xy/uEkran.y; float D=length(vec2(uEkran.x/uEkran.y,1.)), d=distance(e,vec2(.12,.10))/D+(n2(e*5.)-.5)*.10+(n2(e*26.)-.5)*.03, f=mix(-.1,1.22,uPrelaz); if(d>f) discard; vrh=1.-smoothstep(0.,.10,f-d); vrh=vrh*.35+(1.-smoothstep(0.,.008,f-d))*.5; }
  vec2 u=vec2((p.x-uObl.x)/(uObl.z-uObl.x),1.-(p.y-uObl.y)/(uObl.w-uObl.y)); vec3 a=texture2D(tA,u).rgb;
  // zrno papira za blizinu
  float z=max(fwidth(p.x),1e-5), g=1.-smoothstep(.006,.02,z); if(g>0.) a*=1.+((n2(p*70.)-.5)*.20+(n2(p*vec2(23.,31.))-.5)*.10)*g;
  if(uDekJ>0.){ vec2 q=(p-uDek.xy)/uDek.zw+vec2(.5); if(all(greaterThan(q,vec2(0.)))&&all(lessThan(q,vec2(1.)))){ float m=texture2D(tDek,vec2(q.x,1.-q.y)).r; vec2 k=min(q,1.-q); m*=smoothstep(0.,.08,min(k.x,k.y)); a=mix(a,vec3(.82,.70,.62),m*.72*uDekJ); } }
  vec3 c=a*svetlo(p);
  // kamera se spusta: vidi se ceo sto, do njegove ivice; na kraju se sto ugasi i ostane soba
  if(uSpust>0.){ if(p.y>20.||p.y<-16.||p.x>33.||p.x<-31.) discard; vec2 k=min(p-uObl.xy,uObl.zw-p); vec2 s=vec2((p.x+31.)/64.,1.-(p.y+16.)/36.); c=mix(dek(texture2D(tSir,s).rgb,uMs),c,smoothstep(0.,1.5,min(k.x,k.y))); }
  gl_FragColor=vec4(mix(agx(c)+KREM*vrh,ESP,uKraj),1.); }`
// Potezi: traka po liniji; t = kad je tacka nacrtana. Na maloj slici linija ostaje bar oko jedan piksel, a bledi.
export const POTEZ_V = /* glsl */`
attribute vec2 nor; attribute vec4 pod; varying vec2 vUv; varying vec3 vW; varying vec3 vP; uniform vec2 uEkran; uniform float uTan;
void main(){ float px=2.*uTan*distance(cameraPosition,vec3(position.x,0.,-position.y))/uEkran.y, w=max(pod.x*.5,px*.62)+px*.6; vP=vec3(pod.y,pod.w*min(1.,pod.x*.5/(px*.62)),pod.z*w/px); vUv=vec2(w/px,0.); vW=vec3(position.x+nor.x*pod.z*w,.004,-(position.y+nor.y*pod.z*w)); gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`
export const POTEZ_F = ZAJ + PAPIR + /* glsl */`
uniform float uT,uBled; varying vec3 vP;
void main(){ if(vP.x>uT||uBled<=0.) discard; vec2 p=vec2(vW.x,-vW.z); float iv=clamp(vUv.x-abs(vP.z),0.,1.); float zr=.86+.28*n2(p*60.); float svez=1.-smoothstep(0.,.03,uT-vP.x);
  float a=vP.y*iv*uBled*min(1.,zr); gl_FragColor=vec4(agx(vec3(.83,.69,.58)*svetlo(p))+KREM*svez*.10,a); }`
export const ISPUNA_F = ZAJ + PAPIR + /* glsl */`
uniform float uT,uBled; void main(){ vec2 p=vec2(vW.x,-vW.z); float a=.58*uBled*smoothstep(0.,.12,uT*1.7-.55-(p.x+5.-p.y)/16.); if(a<.004) discard; gl_FragColor=vec4(agx(vec3(.84,.63,.49)*svetlo(p)),a); }`
// Soba izrasta iz crteza. uVrsta: 0 zidovi, 1 klupa po delovima, 2 pod plocu po plocu, 3 zidna obloga (otkriva se udesno), 4 namestaj, 5 slobodno (uzorci, olovka)
export const SOBA_V = /* glsl */`
uniform int uVrsta; uniform float uG,uG2; varying vec2 vUv; varying vec3 vW; varying float vG,vT;
float ea(float t){ t=clamp(t,0.,1.); float u=1.-t; return 1.-u*u*u; }
void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vG=1.; vT=uVrsta==4?step(abs(w.y-.036),.0075):0.;
  if(uVrsta==0){ vG=ea(uG*1.9-(w.x<-.001&&-w.z<4.41?0.:.14)-.12*clamp(w.x/6.,0.,1.)); w.y*=vG; }
  else if(uVrsta==1){ vG=ea(uG*2.6-1.-.35*floor(w.x/2.001)); w.y*=vG; }
  else if(uVrsta==2){ float i=clamp(floor(w.x/1.2),0.,4.), j=clamp(floor(-w.z/1.2),0.,3.), o=i+j*.9; vG=o<3.4?ea(uG*3.-.75-o*.36):ea(uG2*3.-.1-(o-3.4)*.32); vec2 c=vec2((i+.5)*1.2,-min((j+.5)*1.2,4.)); w.xz=c+(w.xz-c)*vG; w.y=w.y*vG+(1.-vG)*.5*step(.001,vG); }
  else if(uVrsta==4){ vG=ea(uG2*2.-.72-.05*clamp(w.x,0.,6.)); w.y=.02+(w.y-.02)*vG; }
  vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; if(vG<=.0001) gl_Position=vec4(2.,2.,2.,1.); }`
// Pet pitanja (Kontakt): soba ima stanja, a talas ih zameni. 0 = kako je kamera stigla, 1 = dan (uVe: 0 dan .. 1 vece), 3 ideja (samo crtez), 4 gradnja (blok), 5 renoviranje (opeka).
// uStA je napolju, uStB unutar talasa; uTc = sredina talasa na ekranu i koliko je piksela metar, uTr = poluprecnik u metrima (0 = miruje na uStA)
export const TALAS = /* glsl */`
uniform vec3 uTc; uniform float uTr,uVe,uTel; uniform int uStA,uStB; const vec3 TOPL=vec3(255.,217.,174.)/255.;
float talas(){ if(uTr<=0.) return 9.; vec2 p=(gl_FragCoord.xy-uTc.xy)/uTc.z; float u=atan(p.y,p.x); return length(p)-uTr*(1.+.03*sin(u*7.+1.)+.018*sin(u*17.)); }
vec3 sjaj(float d){ return uTr<=0.?vec3(0.):TOPL*exp(-abs(d+.06)/.075)*.28; }
vec3 vece(vec3 w){ vec3 p=vec3(w.x,-w.z,w.y), q=p-vec3(5.35,3.2,1.4); float k=max(exp(-dot(q,q)/4.2),smoothstep(3.4,4.35,p.y)*smoothstep(.55,1.5,p.z)*.92); return mix(vec3(.42,.37,.31)*mix(1.,.8,uTel),vec3(1.,1.,mix(1.,1.12,uTel)),k); }
vec3 veceRub(vec3 w){ float x=(w.x+.2)/6.4, d=1.-(w.y+.2)/2.65, f=mix(.60-.24*x-.20*d+.16*x*d,.40-.16*x,uTel); return vec3(f,f*.99,f*1.06+.012); }
// kosuljica u gradnji
vec3 kosulja(vec2 p){ float n=n2(p*1.7)*.5+n2(p*4.3)*.3+n2(p*13.)*.2; return mix(vec3(.135,.112,.090),vec3(.185,.153,.124),smoothstep(.2,.8,n))*(.96+.08*n2(p*90.)); }
// zidovi od opeke ili bloka: jedna slika, gore zadnji zid, dole levi pa desni (studio/kontakt/slozifaze.py)
vec3 zidovi(sampler2D t,int koji,float s,float z){ float v=1.-clamp(z/2.45,0.,1.); return texture2D(t,koji==0?vec2(clamp(s/6.,0.,1.)*1320./2048.,v*539./1088.):vec2((float(koji-1)*1024.+clamp((s+.2)/4.6,0.,1.)*1012.)/2048.,(544.+v*539.)/1088.)).rgb; }
`
export const SOBA_F = ZAJ + TALAS + /* glsl */`
uniform sampler2D tN,tG; uniform float mN,mG;
uniform sampler2D tB,tD,tL,tK; uniform float mK,uK,uKraj,mD,mL,uX,uJ,uTon,uSam; uniform int uVrsta; varying float vG,vT;
void main(){ float vrh=0.; if(uVrsta==3){ float d=vW.x+(n2(vW.xy*2.3)-.5)*.10*step(.05,abs(uX-3.273)); if(d>uX) discard; vrh=(1.-smoothstep(0.,.05,uX-d))*step(.02,abs(uX-3.273))*step(uX,6.); }
  if(uVrsta==4&&n2(gl_FragCoord.xy*.7)>vG*5.) discard;
  vec3 a=texture2D(tB,vUv).rgb; if(vT>.99) a*=vec3(.50,.415,.335)*(.86+.28*n2(vW.xz*42.)); // tepih: isti ton kao u skici
  vec3 d=dek(texture2D(tD,vUv).rgb,mD), l=dek(texture2D(tL,vUv).rgb,mL); vec3 s=mix(d,l,uVrsta==5?uSam:uVece); if(uK>0.&&uVrsta!=5) s=mix(s,dek(texture2D(tK,vUv).rgb,mK),uK);
  float dt=uVrsta==5?9.:talas(); int st=uVrsta==5?0:dt<0.?uStB:uStA;
  if(st>=3){ if(uVrsta!=2) discard; if(st==3){ gl_FragColor=vec4(ESP+sjaj(dt),1.); return; } s=dek(texture2D(tG,vUv).rgb,mG);
    if(st==4) a=kosulja(vW.xz); }
  else if(st==1) s=mix(dek(texture2D(tN,vUv).rgb,mN),s*vece(vW),uVe);
  gl_FragColor=vec4(agx(a*s*uTon)+KREM*vrh*.6+sjaj(dt),uJ); if(uVrsta==5) gl_FragColor.rgb=mix(gl_FragColor.rgb,ESP,uKraj); }`
// Skoljka sobe u Kontaktu. uDeo: 0 levi i zadnji zid, 1 celo levog zida, 2 desni zid (izraste iz papira), 3 plafon (raste od zadnjeg zida ka napred), 4 prednja greda, 5 donja ivica, 6 donje strane namestaja
export const SKOLJ_V = /* glsl */`
uniform int uDeo; uniform float uDiz,uPlaf; varying vec2 vUv; varying vec3 vW;
void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); if(uDeo==2) w.y-=(1.-uDiz)*2.47; if(uDeo==4){ w.z-=(1.-uPlaf)*4.59; w.y=2.45-(2.45-w.y)*max(uPlaf,.03); } if(uDeo==5&&w.y>-.01) w.y=.028; /* pokrije tamni rub poda */ vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`
export const SKOLJ_F = ZAJ + TALAS + /* glsl */`
uniform sampler2D tN,tG,tO,tR; uniform float mN,mG; uniform sampler2D tB,tB0,tD,tK; uniform float mD,mK,uK,uMal,uDiz,uPlaf,uKraj; uniform int uDeo;
void main(){ if(uDeo==2&&vW.y<0.) discard; if(uDeo==5&&vUv.x>.9655&&vUv.x<.9725) discard; /* tamni rub praga */ if(uDeo==3&&-vW.z<4.39-uPlaf*4.59) discard;
  vec3 a=texture2D(tB,vUv).rgb,k=dek(texture2D(tK,vUv).rgb,mK); if(uDeo==0){ a=mix(texture2D(tB0,vUv).rgb,a,uMal); k=mix(dek(texture2D(tD,vUv).rgb,mD),k,uK); } else if(uDeo==1&&vW.y>uDiz*2.46) a=vec3(.045,.030,.021);
  float dt=talas(); int st=dt<0.?uStB:uStA; float y=-vW.z; bool rub=uDeo==1||uDeo==4||uDeo==5||vW.y>2.4495||y<-.199;
  if(st>=3){ if(uDeo==6) discard; if(st==3){ gl_FragColor=vec4(ESP+sjaj(dt),uDeo==5?uKraj:1.); return; } k=dek(texture2D(tG,vUv).rgb,mG);
    if(!rub&&(uDeo==0||uDeo==2)){ if(uDeo==0&&vW.x<-.064&&vW.x>-.136&&y>.952&&y<3.248&&vW.y>.282&&vW.y<2.198) discard; // okvir prozora jos nije stigao
      int i=uDeo==0?1:2; float q=uDeo==0?y+min(vW.x,0.):y; a=st==4?zidovi(tO,i,q,vW.y):zidovi(tR,i,q,vW.y); } else if(st==4&&abs(vW.y)<.07&&y>-.199) a=kosulja(vW.xz); }
  else if(st==1) k=mix(dek(texture2D(tN,vUv).rgb,mN),k*(rub?veceRub(vW):vece(vW)),uVe);
  gl_FragColor=vec4(agx(a*k)+sjaj(dt),uDeo==5?uKraj:1.); }`
// Zadnji zid bez obloge; vidi se samo u gradnji i renoviranju
export const ZADNJI_F = ZAJ + TALAS + /* glsl */`
uniform sampler2D tG,tO,tR; uniform float mG;
void main(){ float dt=talas(); int st=dt<0.?uStB:uStA; if(st<4) discard; vec3 a=st==4?zidovi(tO,0,vW.x,vW.y):zidovi(tR,0,vW.x,vW.y); gl_FragColor=vec4(agx(a*dek(texture2D(tG,vUv).rgb,mG))+sjaj(dt),1.); }`
// Namestaj (i u ideji cela soba) kao crtez linijom: slika crteza stoji u prostoru, upravno na pogled
export const CRTEZ_F = ZAJ + TALAS + /* glsl */`
uniform sampler2D tC; void main(){ float dt=talas(); int st=dt<0.?uStB:uStA; if(st<3) discard; vec3 c=texture2D(tC,vUv).rgb; float a=(st==3?max(c.r,c.g):c.r)*.95; if(a<.01) discard; gl_FragColor=vec4(KREM+sjaj(dt),a); }`
