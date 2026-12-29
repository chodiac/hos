/** Sejderi za pozadinu spila (Podloga.tsx). Zajednicko: R = velicina platna u pikselima, M = mis (0..1, y nadole), B = boja projekta. Sve ostaje tamno, da natpisi imaju kontrast. */
const GLAVA = `#version 300 es
precision highp float;out vec4 o;uniform vec2 R,M;uniform vec3 B;uniform float V;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float sum(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
vec3 boja(vec3 c){c=c/(1.+c);return pow(c,vec3(1./2.2))+(h1(gl_FragCoord.xy)-.5)/170.;}
`
/** Osnova stana (za Kontakt, izbor 28. 12. 2026.) pod lampom. Zidovi zaklanjaju svetlo, pa ono prolazi samo kroz vrata. K = sredina kadra na osnovi (m), Z = metara po pikselu */
export const PLAN = GLAVA + `uniform sampler2D T,P;uniform vec2 K;uniform float Z;uniform vec4 O;uniform float F;const vec2 S=vec2(20.,12.5);
float d(vec2 p){vec4 t=texture(T,p/S);return (t.r*65280.+t.g*255.)/65535.*2.25-.25;}
void main(){vec2 q=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y),p=K+(q-R*.5)*Z,L=K+(M-.5)*R*Z;float a=d(p);
 vec2 e=vec2(.02,0),n=vec2(d(p+e.xy)-d(p-e.xy),d(p+e.yx)-d(p-e.yx))/.04;vec2 v=L-p;float D=length(v);v/=max(D,1e-4);
 float zid=smoothstep(Z,-Z,a),s=1.,t=.03+.05*h1(gl_FragCoord.xy);
 for(int i=0;i<44;i++){if(t>D)break;float k=d(p+v*t);s=min(s,(k+.012)/(.035+.075*t));if(s<=0.)break;t+=clamp(k*.9,.022,.8);}
 s=smoothstep(0.,1.,clamp(s,0.,1.));
 vec3 lampa=vec3(1.,.70,.42);float jac=1./(1.+D*D*.17)*smoothstep(9.,2.,D);
 vec3 pod=pow(texture(P,p/S).rgb,vec3(1.6));
 float ugao=.35+.65*smoothstep(0.,.28,a); // tamnije uz zid
 vec3 c=pod*(vec3(.030,.026,.026)*ugao+lampa*jac*s*.62);
 // gornja povrs zida: malter; ivica ka lampi hvata svetlo
 float iv=smoothstep(-.055,-.0,a)*max(0.,dot(n,v));
 vec3 vrh=vec3(.62,.42,.29)*(.052+.014*sum(p*38.))+lampa*(.05*jac+iv*(.55*jac+.02));
 c=mix(c,vrh,zid);
 float l=dot(c,vec3(.2126,.7152,.0722))/.094;c/=pow(1.+l*l*l*l,.25); // najsvetlije mesto: krem natpis i dalje ima 4,5:1
 vec2 k=max(O.xy-q,q-O.zw);float u=smoothstep(0.,F,length(max(k,0.))); // O = pravougaonik sobe (px): oko nje je mrak, pa se ivica ne vidi
 o=vec4(boja(c*V+vec3(.0125,.0072,.004)*(1.-.4*V))*u,u);}`
/** Crtez pod rukom (iza spila, izbor 28. 12. 2026.): crtez izabrane sobe nastaje gde je prosao mis. Prolaz TRAG cuva trag, CRTEZ ga prikazuje */
export const TRAG = GLAVA + `uniform sampler2D Q;uniform vec2 M0;uniform float A,U,J;
void main(){vec2 u=gl_FragCoord.xy/R,p=vec2(u.x*A,1.-u.y),a=vec2(M0.x*A,M0.y),b=vec2(M.x*A,M.y),ab=b-a;float t=clamp(dot(p-a,ab)/max(dot(ab,ab),1e-6),0.,1.),d=length(p-a-ab*t);
 float s=texture(Q,u).r;s=max(s-U,0.);o=vec4(max(s,J*smoothstep(.30,.02,d)),0,0,1);}`
export const CRTEZ = GLAVA + `uniform sampler2D Q,T,T1,P,P1;uniform float A,X;
vec2 pokrij(vec2 u){float s=2100./1440.;return A>s?vec2(u.x,(u.y-.5)*s/A+.5):vec2((u.x-.5)*A/s+.5,u.y);}
void main(){vec2 u=vec2(gl_FragCoord.x/R.x,1.-gl_FragCoord.y/R.y),q=pokrij(u);float w=texture(Q,vec2(u.x,1.-u.y)).r;w+=(.10*sum(vec2(u.x*A,u.y)*7.)+.04*sum(vec2(u.x*A,u.y)*23.)-.07)*smoothstep(.0,.2,w);
 float x=smoothstep(0.,1.,X),l=mix(texture(T1,q).r,texture(T,q).r,x);vec3 s=pow(mix(texture(P1,q).rgb,texture(P,q).rgb,x),vec3(2.2));
 float lin=smoothstep(.06,.34,w),sl=smoothstep(.51,.55,w),iv=1.-smoothstep(.6,1.7,abs(w-.52)/max(fwidth(w),1e-4));
 vec3 c=B*.16+vec3(.88,.62,.42)*l*(.012+.20*lin)*(1.-sl)+s*sl*.115+vec3(1.,.70,.42)*iv*.3;
 o=vec4(boja(c*V+vec3(.0125,.0072,.004)*.55),1.);}`
export const TEME = `#version 300 es
in vec2 a;void main(){gl_Position=vec4(a,0,1);}`
