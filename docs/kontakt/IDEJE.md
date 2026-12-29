# Kontakt: tri ideje (28. 12. 2026., čeka se izbor)
Ime i adresa na skicama su primer. Skice: `ideja-1..3-*.png`, pojedinačni kadrovi `1-*`, `2-*`, `3-*`, polja i dugme `4-polja-i-dugme.png`.
Zajedničko: linija dugmeta „Pošaljite upit“ raste sa svakim odgovorom (5 = cela). Slanje je isključeno, uz napomenu, „Kopirajte upit“ i Instagram. Paleta stiže iz `hos-paleta`.

## 1. Jedna rečenica (preporuka)
- Upit je jedna rečenica na zidu spavaće sobe; praznine su polja, izbori stoje ispod. Gotova rečenica je i pregled; svaka podvučena reč se dodirom menja.
- Svetlo: svaki odgovor ugasi jedno: sunce na zidu, odsjaj neba, traka na plafonu, traka iza uzglavlja, dopuna. Ostaje ćilibarna lampa i „Dobro došli kući.“
- Ulaz iz Procesa: lampa u sobi na papiru ostaje upaljena, kamera se spusti ka njoj, papir potamni i lampa postane viseća lampa pored kreveta.
- Telefon: soba gore, rečenica dole, izbori iznad dugmeta.
- Rizik: padeži (svaki izbor treba svoj oblik), engleska rečenica se piše posebno, tekst preko zida mora da drži kontrast u svih pet svetala.

## 2. Vaša soba
- Prazna soba u preseku nastaje iz odgovora. Prostor: nameštaj linijom; površina: povlači se zid; faza: crtež, sirovi zidovi ili stara obloga; osećaj i materijali: talas donese paletu; kontakt: upali se lampa.
- Svetlo: sunce kroz prozor prelazi u veče, na kraju lampa. Pregled su spisak i oznake na sobi.
- Ulaz: soba sa papira se uspravi ka posetiocu i isprazni.
- Telefon: uža soba gore, zid se vuče prstom, broj i dalje može da se upiše.
- Rizik: najviše 3D rada (nameštaj za svaku vrstu prostora, promenljiv zid sa pečenim svetlom); blizu je utisku sa stola; soba nije prostor posetioca u razmeri.

## 3. Noćni stočić
- Pet predmeta pod lampom: ključ sa priveskom (prostor), metar (površina), olovka, visak ili četka (faza), uzorci (materijali), kartica (kontakt). Rešeno se slaže na poslužavnik.
- Svetlo: krug lampe prati predmet u ruci, soba oko njega tone u mrak; na kraju svetli samo poslužavnik.
- Ulaz: sa radnog stola na noćni stočić; olovka i uzorci već pripadaju Procesu.
- Telefon: predmeti gore, jedan po jedan, polje dole.
- Rizik: natpisi moraju da objasne predmete, spavaća soba se skoro ne vidi, liči na radni sto; osećaj nema svoj predmet.

## Prelaz iz Procesa u „Vašu sobu“ (28. 12. 2026.)
Izabran pravac za Kontakt: „Vaša soba“, prelaz: 1, „Kamera se spusti“ (28. 12. 2026.).
1. **Kamera se spusti:** kamera se spušta do praga sobe na papiru; nameštaj ostaje, desni zid i plafon izrastu.
2. **Iz osnove raste presek (preporuka):** soba legne u osnovu, papir klizne, olovka iz osnove izvuče presek, talas ga pretvori u sobu.
3. **Novi list:** crtež se obriše, posetilac odgovorima crta svoju osnovu na istom papiru, soba izraste tek na kraju.

## Pet pitanja u sobi sa dve fotelje, odobreno 28. 12. 2026.
Davidova odluka: soba sa stola ostaje useljena i kad se kamera spusti; ista soba, 6 × 4,4 × 2,45 m, je Kontakt. Nema kreveta ni prazne sobe (ta verzija je u `arhiva/2026-12-28-kontakt-krevet/`).
Tok (odobren): Prostor = soba kakva je stigla; Površina = povlači se desni zid ili upiše broj; Faza = nameštaj postane crtež, zidovi crtež / blok / opeka; Osećaj i materijali = talas vrati materijale iz palete; Kontakt = padne veče, lampa svetli; Pregled i „Dobro došli kući.“
Film: `prelaz/film-kamera-se-spusti.mp4`. Skice: `pitanja/tabla-racunar.png`, `tabla-telefon.png`, `tabla-faze.png`. Ime i email na skicama su primer.
Na telefonu kamera stane ranije, na 33 stepena odozgo, bez plafona, da cela soba stane u širinu ekrana.
Otvoreno: osnova stana ovu prostoriju zove „Spavaća soba“, a u njoj su dve fotelje; naziv bira David.
Ponovo, iz `studio/kontakt`: `bash st.sh vk 1 36 K V D R G i TK TV TD TR Ti`, `python vsloj.py`; film: `bash film.sh f 960 540 20 96 <kadrovi>` (preskače gotove), `spoji.py`, `mp4.py`. Iz korena: `STAT=1 bash studio/kontakt/skice.sh V1 ... T6` (STAT=1 ne traži dev server), `python studio/kontakt/vtable.py`.

## Pet pitanja ugrađena na sajt, odobreno 28. 12. 2026.
Snimci sa sajta: `pitanja/sajt-racunar.png`, `pitanja/sajt-telefon.png` (ime i email su probni). Vraćanje: `arhiva/2026-12-28-pre-pitanja/`.
Pitanja se smenjuju na skrol (`#kontakt`), spiskom ili dugmetom „Pošaljite upit“, koje vodi na prvo neodgovoreno. Strana `/kontakt` ima ista pitanja jedno ispod drugog. Odgovori se pamte dok je kartica otvorena, ime i kontakt se ne pamte. Slanje je isključeno.
Izrada, iz `studio/kontakt`: `pecifaze.sh a|b|c` (nastavlja se), pa `obradifaze.sh`. U `faze.py` stanja `sun` i `gol` nikad u istom pokretanju Blendera (`gol` zameni zidove). Veče se računa u sejderu iz svetla sobe na dolasku.
Provere, iz korena: `node tools/pitanja.mjs <ime> <w> <h> [tel]`, `proveri.mjs upit <w> <h> [tel]`, `proveri.mjs upitPonasanje`.

## Prelaz ugrađen na sajt, odobren 28. 12. 2026.
Film sa sajta: `prelaz/ugradjeno-na-sajtu.mp4`, kadrovi: `prelaz/ugradjeno-na-sajtu.png`. Pet pitanja je sledeća etapa, tek posle odobrenja.
