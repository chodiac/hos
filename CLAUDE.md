# HOS
Next App Router + R3F, sajt je jedna 3D kuća. Zahtevi: `docs/PROMPT.md`. Dizajn odluke: `.claude/rules/dizajn-projekta.md`.

## Komande
- `npm run dev`: port 5340 (preview "hos"). `npm run typecheck`
- `npx next build`, pa `bash tools/prod.sh`: produkcija na 5342 (posle provere ugasiti)
- `node tools/snimi.mjs '<json>'`: snimci. Prazan `BASE` = 5340
- `node tools/naslov.mjs`: kad je naslov vidljiv
- `node tools/proveri.mjs kontrast1|kontrastTel|kontrast2|ponasanje|mreza`, `node tools/mera.mjs '<json>'`: podrazumevano 5342, za dev `BASE=http://localhost:5340`
- `node tools/proveri.mjs projekti <w> <h> [tel]`: kontrast na svih pet slika na platnu
- `node tools/pisani.mjs`: obavezno posle izmene teksta naslova (pravi `src/data/pisani.ts`)
- `node tools/bib.mjs <ime> <w> <h> [tel]`: snimci biblioteke (mir, prva promena, dodir, uzorci); `proveri.mjs bib <w> <h> [tel]` kontrast, `bibPonasanje`
- Biblioteka: `studio/materijali/pecenje.py prep`, `peci.sh s|t` (nastavlja se), `NIJANSA=1 PEKOUT=.../pek/s blender -P studio/obradi.py` (bez `NIJANSA` tamni godovi postanu ljubičasti; `podsv` se navodi posebno), pa `node tools/assets.mjs bib` (`SVE=1` pravi sve ispočetka, `SAMO=<regex>` samo deo; posle uporednog rada `studio/materijali/jacine.py`)
- Proces: `studio/proces/pecenje.py prep`, `peci.sh a|b|c|sto [s|t]` (nastavlja se), pa `obradi.sh [grupa...]` (`pek/web` -> `public/3d/sto.glb`, `{hd,sd}/sto`, `src/data/svetlosto.json`; menjane mape: `SVE=1 SAMO=<regex> node tools/assets.mjs sto`). Crteži: `potezi.py`, `bibcrtez.py`
- `node tools/proces.mjs <ime> <w> <h> [tel] [koraci|prelaz] [put] [paleta]`: snimci stola; `proveri.mjs proces <w> <h> [tel]`
- Kontakt (soba): `studio/kontakt/pecenje.py prep`, `peci.sh a|b|c|sto` (nastavlja se), pa `obradi.sh` (-> `public/3d/skoljka.glb`, `{hd,sd}/kontakt`, `src/data/svetlokontakt.json`)
- `node tools/spust.mjs <ime> <w> <h> [tel] [0,.5,1] [put] [paleta]`: snimci spuštanja, `NAZAD=1` i povratak; `proveri.mjs spust <w> <h> [tel]` kontrast, `kontaktPonasanje`
- Stanja sobe za pet pitanja (dan, goli zidovi, blok, opeka, crtež): `studio/kontakt/pecifaze.sh a|b|c` (nastavlja se), pa `obradifaze.sh` (-> `{hd,sd}/kontakt/*_sun`, `zid_*`, `linije_*`). Crtež: `crtezsobe.py`, `linije.py`
- `node tools/pitanja.mjs <ime> <w> <h> [tel] [put] [0,1,2a,2b,2c,3,4,5]`: snimci pitanja (`PRELAZ=1` i talas); `proveri.mjs upit <w> <h> [tel|no] [put] [stanja, npr. 2,2s]` kontrast, `upitPonasanje`
- Stranica projekta: `node tools/stranica.mjs <w> <h> [tel|no] [projekti] [skrol]` snimci i preklapanja; `proveri.mjs stranica <w> <h> [tel|no] [put]` kontrast, `stranicaPonasanje`
- Špil kartica ispod projekta: `node tools/spil.mjs <w> <h> [tel|no] [projekat] [mesta]` snimci (mesto = koja je kartica napred, `.7` = usred promene); `proveri.mjs spil <w> <h> [tel|no] [put]` kontrast, `spilPonasanje`
- `node tools/assets.mjs [korak]`: `studio/pek` -> `public/3d`; korak `projekti`: `studio/projekti/platno` -> `public/projekti`

- Sitan reljef zidova i tkanina: `studio/detalji/detalji.py`, pa `node tools/assets.mjs detalj`; jačina je u `detalj()` u `sejderi.ts`. Orah u kući: `studio/detalji/godovi.py`, pa `assets.mjs godovi`
- `python tools/pre.py <izlaz> <pre> <posle> x,y,w,h ...`: isečci pre/posle

## Zamke
- Vrsta materijala u kući se u sejderu prepoznaje iz boje mape (`uVrsta`), u biblioteci po imenu (`RELJEF`); nova boja tkanine traži proveru pragova
- Koje boje idu kao WebP, a koje kao KTX2 piše na tri mesta: `assets.mjs`, `A` u `Scena.tsx`, `put` u `biblioteka.ts`. KTX2 (ETC1S) na glatkim površinama pravi obojene mrlje
- Tok uvoda: `data-uvod` = ucitava > crta > naslov > gotov (ili `slika`). Snimaj tek kad je `gotov`; oštre teksture: `data-sve=1`
- `window.__uvod` je GSAP tajmlajn; u puppeteeru `void __uvod.pause()`, inače se skripta zaglavi
- U istoj kartici uvod ide 3,2x brže (sessionStorage `hos-uvod`)
- Git Bash menja `/en` u putanju: dodaj `MSYS_NO_PATHCONV=1`
- `proveri.mjs` kontrast: tekst bez senke meri na goloj podlozi, a tekst sa senkom tik uz slova, sa senkom
- `--p` ide 0..1 samo do 80% puta; `veza.cilj` je ceo put do platna, a `veza.pr` projekat na platnu (-1 = apstraktna slika). Put = `#projekti.offsetTop`, ostatak sekcije je po korak za svaki projekat
- Biblioteka stoji iza platna (`BIB` u `kadar.ts`); platno i zid iza njega dobiju otvor (`uRupa`), kamera prolazi kroz njega. `veza.bibCilj` = traženo skrolom, `veza.bib` = kamera; `data-mesto` = prolaz pa biblioteka. Dva rasporeda: s (širok) i t (uspravan)
- Stub uzoraka: mere su na dva mesta, `STUB` u `kadar.ts` i `UZ` u `studio/materijali/soba.py`; dugmad stoje preko ploča po `--st-*` i `--sp-*`. Posle izmene stuba: `STUB=1 bash peci.sh s|t` (ostale mape su u `studio/materijali/pek_v1`)
- Radni sto je zasebna scena (`radnisto.ts`), crta se umesto biblioteke; `veza.k` 0..5 = koraci. Mere stola su na dva mesta: `STO` u `kadar.ts` i `OBL`/`UZ` u `pecenje.py`
- Papir se peče bez poda, obloge i tepiha (inače crne rupe dok soba raste); uzorci imaju dva svetla: `dan` = u gomili, `led` = sam
- Posetiočeva paleta: `localStorage` `hos-paleta`; boji sobu, u upit ne ulazi
- Kontakt na računaru: sva tri pitanja odjednom. Mere su samo u `rasporedUpita` (`kadar.ts`): iz njih idu kamera, CSS `--up-*`, `data-upit="ceo"` i `upit.ceo`. Bez `data-upit` (telefon, < 1200 × 600) pitanja se smenjuju na skrol
- `DIST=.next-provera npx next build` i `DIST=.next-provera npx next start -p 5343`: build pored servera koji već radi; posle vratiti `tsconfig.json` i `next-env.d.ts`
- Kontakt je ista scena kao radni sto: `veza.ko` 0..1 = spuštanje, putanja `kadarSpusta` u `kadar.ts`, delovi školjke `uDeo` 0..6 u `sejderiSto.ts`. Nameštaj i UV su iz `sto.glb`; posle novog pečenja Procesa ponoviti i Kontakt. `data-soba=1` = učitana; bez nje se kamera ne spušta
- Pitanja: `src/lib/upit.ts` (odgovori, `stanjeSobe`) i `Upit.tsx` (u kući i, sa `sam`, na `/kontakt`); stanje sobe menja `stanje()` u `radnisto.ts`, talas je `TALAS` u `sejderiSto.ts`, okvir sobe na ekranu `--so-*`. Kamera ode iz sobe tek kad se soba vrati u stanje 0
- `faze.py`: stanja `sun` i `gol` nikad u istom pokretanju Blendera (`gol` zameni zidove opekom)
- `[data-prikaz="3d"]` stoji i na `/kontakt`: pravila za pitanja u kući idu pod `#kontakt`. U 3D-u `main` ne prima klik, osim `a, button, label, input`
- `#kontakt` postoji samo u 3D-u (530svh, telefon 500svh); u klasičnom prikazu i bez JS-a link vodi na `/kontakt`
- `<a>` u SVG-u (osnova stana) nema `hash`, čitati `href`
- `.udji` ne sme da ima transform: `.udji::after` je fixed i pokriva celo platno (pritisak ide preko `margin-bottom`, na telefonu `top`)
- Gornja navigacija je `Vrh.tsx`; `--nav-d` = njena desna ivica: ako bi u biblioteci ipak prešla preko stuba (vrlo nizak prozor), sklizne levo
- Kadar biblioteke se menja samo objektivom i pomerajem (`optikaBib`), ne mestom kamere: crtež na papiru je iz tog mesta (`studio/proces/bibcrtez.py`)
- Snimak sa `clip` u puppeteeru pomeri 3D kadar; seći iz celog snimka
- Tekst pored platna stoji po `--pl-*` (računa `okvirPlatna`), ne po procentima ekrana
- Stranica projekta je `StranicaProjekta.tsx` + `Pola.tsx` + `projekat.css` (linija = `--x`), oznake na slici `src/data/oznake.ts` (tačke 0..1 na slici; nova slika traži nove tačke i nov crtež). `Projekat.tsx` je prethodna verzija, iz nje se koristi `SlikaProjekta`
- Špil je `Spil.tsx` + `spil.css`; `KORAK` u `Spil.tsx` i visina `.spil` (100 + 4 × 75 + zadržavanje) moraju da se slažu. Prva kartica je sledeći projekat, poslednja onaj na čijoj smo strani. Na direktnoj adresi kartice su obični `<a>`: `Link` bi otvorio prozor preko strane
- Logo na stranici projekta: `data-pola` (gornji deo) i `data-spil` (kartice) = 1 kad treba da se vidi
- Projekat se otvara preko kuće presretnutom rutom (`@prozor`), da 3D ostane živ; direktna adresa je obična strana
- Snimak kad kamera stane: `"cekaj":"__k.miran"`. Ne skrivati `main` sa display:none, gubi se scroll
- Posle novog pečenja sofe pokrenuti `studio/projekti/nabori.py` (crni nabori jastuka)
- Merenja brzine ne puštati uporedo sa drugim poslovima
- `--p` je put 0..1; naslov zavisi od `--s` (vrh sunčeve mrlje) i `--z` (leva ivica niše), oba u `.uvodni`; završni izgled slova je u `Pisani.tsx` (prelivi `pis-*`), pokret u `Kuca.tsx`. Pri zaustavljanju `__uvod` na nekom vremenu ručno postaviti i `data-uvod`, inače je naslov skriven
- Provera ekrana: 375, 1440x810, 1759x1310 (Davidov prozor), 2560x1080
