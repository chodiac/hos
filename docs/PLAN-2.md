# Plan: drugo zaustavljanje (loader, Potpis 1, ulazak u dnevni boravak)
1. `studio/pek.py prep`: grupe objekata, UV2 samo za ono što kamera vidi, GLB bez materijala, ivice za skicu.
2. `studio/pek.py bake`: po grupi albedo, svetlo dana, svetlo lampi (linearno). Obrada: OIDN, 8-bit kubni koren, KTX2 za albedo.
3. AgX kao 3D LUT iz Blendera, čita se u samom šejderu (nema post-procesa, MSAA ostaje oštar).
4. Next.js + R3F: jedan canvas, crta samo kad se nešto menja. Pod ima živ odsjaj, sto okolinu iz probe.
5. Loader (H = stvaran napredak) -> stolica -> ivice -> talas materijala -> niše.
6. Scroll vodi kameru do dnevnog boravka. Telefon ima svoju putanju.
7. Klasičan prikaz, bez JS-a, reduced motion. Provera 375/768/1440/2560 i merenja.
