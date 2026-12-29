# Stranica projekta, kartice svih projekata, Kontakt: predlozi (28. 12. 2026.)
**Izabrano 28. 12. 2026.: sve tri preporuke (2, 2, 2).** Ugradnja ide deo po deo, uz odobrenje: 1. stranica projekta (odobreno 28. 12. 2026.), 2. kartice (ugrađeno, čeka odobrenje), 3. Kontakt. Slike pre i posle: `ugradnja/`.
Table: `stranica-projekta.png`, `kartice.png`, `kontakt.png`; pojedinačni kadrovi: `kadrovi/`. Lokal, 110 m² i Gradnja su primer odgovora.
Fontovi, boje, logo i glavno dugme su postojeći. Kartice menjaju „Sledeći projekat“ i pokazuju svih pet projekata.

## Stranica projekta
1. **Platno sa kotama:** dolazak je kao sada; na skrol se slika skupi u platno, naslov naraste preko ivice, podaci stoje na koti ispod slike.
2. **Pola crtež, pola prostor (preporuka):** toplu liniju vuče skrol, a može i posetilac; levo je crtež iste sobe sa oznakama materijala, desno gotov prostor.
3. **Slojevi:** crtež, materijali i prostor lebde kao tri lista; na skrol se slože u jednu sliku.
Oznake materijala su iz `docs/PROMPT.md` (kolona „Kako izgleda“); studio treba da ih potvrdi. Crteži za svih pet već postoje (`*-linije-*.webp`). Za pravu fotografiju treba nov crtež iz istog ugla.

## Kartice
1. **Fascikle:** kartice sa jezičcima, svih pet imena se stalno vidi; klik ili skrol izvlači fasciklu u boji projekta.
2. **Špil koji se crta (preporuka):** kartice iza su crteži; prednja sklizne dole, a talas sledeću pretvori u sliku. Spisak levo je kao kod projekata u kući.
3. **Listovi na stolu:** odštampani listovi u gomili, na skrol se razmaknu po stolu.

## Kontakt
Zajedničko: spisak pitanja postaje kota ispod sobe, podeljena na pet delova; odgovori se upisuju na nju.
1. **Velike reči:** odgovori su krupne reči, izabranu nosi Linija H.
2. **Crtane pločice (preporuka):** svaki odgovor je mala slika: crtež prostora, a za fazu ista soba kao crtež, gradnja ili renoviranje. Okvir sa prekidom se zatvori kad se izabere.
3. **Soba preko cele širine:** kamera priđe, soba ispuni ekran, odgovori su u redu ispod. Menja odobreni kadar sobe; za Površinu bi zid morao da se vuče ka unutra.
Uz izabrani izgled ide i strana `/kontakt`.

Ponovo: dev na 5340, pa iz korena `node studio/predlozi/skice.mjs P|K|U [A1,B2...]` i `python studio/predlozi/table.py`. Sobe: `studio/predlozi/sobe.mjs`.
