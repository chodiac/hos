# Sadržaj koji čeka potvrdu

## Dopisano (nije iz materijala studija)
| Gde | Tekst |
|---|---|
| Dugme uvoda | „Preskoči" |
| Prekidač | „Klasičan prikaz" / „Prikaz sa kućom" |
| Gornja navigacija | „Početna“, „Projekti“, „Materijali“, „Proces“, „Kontakt“; na telefonu dugme „Meni“ / „Zatvori“ (EN „Menu“ / „Close“) |
| Osnova stana | „Ulaz", „Dnevni boravak", „Biblioteka materijala", „Radni sto", „Radna soba", „Vaša soba" |
| Kontakt | Pet pitanja i odgovori, „Slanje još nije uključeno. Do tada kopirajte upit i pošaljite ga studiju na Instagramu.“, „Dobro došli kući.“ Svi natpisi: `src/data/tekst.ts`, deo `upit` |
| Opis za pretraživače | „Studio za unutrašnju arhitekturu i dizajn enterijera iz Srbije. Od prve skice do poslednjeg detalja." |
| Engleski | ceo prevod u `src/data/tekst.ts` |
| Projekti | „Uđite u projekat“, „Nazad u dnevni boravak“, „Sledeći projekat“, „Privremena slika, nije fotografija projekta“, „Fotografije projekta stižu iz studija. Do tada je ovde privremeni prikaz prostora.“ |
| Projekti, red ispod naziva | sažeto iz brifa: „Realizovana berbernica“, „Realizovana soba za dva dečaka, 16 m²“, „Izvedeno stanje, otvoren prostor“, „Novi projekat“, „Idejno rešenje“ |
| Projekti | nazivi „Porodični stan", „Stan" i „Spavaća soba" su radni |
| Stranica projekta, oznake na slici | svi natpisi iz `src/data/oznake.ts`: svetleći okviri, visoka ogledala, crna koža; skriveno svetlo, krevet na sprat, rebrasti panel; kuhinja i trpezarija, krem sofa; topao kamen, osvetljene niše, orah, pleteni naslon; mermerna polica, ćilibarno staklo, tapacirani paneli, hrast. Uzeto iz opisa u brifu, studio treba da potvrdi |
| Materijali | „Dodirnite zid, kamen ili fotelju.“, „Izaberite zid, kamen i tekstil.“, „Vaša paleta“ |
| Materijali, nazivi | orah, krečni malter, tamni hrast; travertin, braon kamen, tamni mermer; konjak pliš, krem bukle, maslinasti lan. Izbor je predlog, studio treba da potvrdi listu |
| Proces, koraci | „Skica“, „Osnova“, „Uzorci“, „Izvođenje“, „Detalj“. Nazivi i redosled su predlog, studio treba da potvrdi |
| Proces, rečenice | iz tekstova studija, neke skraćene: „Dobra ideja nije luksuz, već osnova svakog uspešnog enterijera.“, „Jasno definisana funkcionalnost i maksimalno iskorišćen prostor.“, „Bezbrižan proces i siguran rezultat.“, „Iza svakog detalja stoji promišljena odluka.“ Uz uzorke: „Vaša paleta: …“ (izbor posetioca) |

## Privremeno
- Logo je precrtan sa profilne slike: `src/components/Logo.tsx`, `src/lib/linija.ts`, `src/app/icon.svg`.
- Sobe i slika na zidu su render, ne realizovan projekat.
- Svih pet slika projekata su render po opisu (`studio/projekti`), svuda označene kao privremene. Stranice projekata se zato ne indeksiraju.
- Melodrama (naslovi „Projekti“ i kontakt) se učitava sa Fontshare servera; pre objave je preneti na sajt. Marcellus i naslov u Whisperu su već na sajtu.

## Potrebno od studija
Vektorski logo, originalne fotografije projekata, saglasnost fotografa @bozidar.art, portret, email, telefon i mesto, spisak usluga, potvrđena lista materijala, domen, i da li je spavaća soba realizovana.
