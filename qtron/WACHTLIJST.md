# Qtron wachtlijst

## Nog open

1. **Optie- en kwartierdata toetsen** als het archief ongeveer 120 handelsdagen bevat (rond mei 2027): onderscheidt het vroege instroom die doorzet van instroom die omkeert?
2. **Patroon als extra gewicht in de analist** zodra een patroon de status LIVE BEVESTIGD haalt. Nu toont de analist het lidmaatschap alleen als aandachtspunt.
3. **Tweede koersbron naast Yahoo.** Onderzocht op 13-11-2026; kandidaten die een gratis sleutel van jou vragen: Tiingo (Amerikaanse dagkoersen, 500 symbolen per maand) en Alpaca (Amerikaanse kwartierkoersen, meerdere jaren terug). Zonder sleutel: ECB-wisselkoersen en Kraken als controle op valuta en crypto; Stooq-bestanden alleen met handmatige download. Voor Europese en Aziatische aandelen bestaat geen gratis bron die Yahoo evenaart.
4. **Sectorrang bij de waarderingscijfers** (vereist SEC-data op de pc; nu toont INSTRUMENT de cijfers van Yahoo zonder rang).

## 23-uurshandel (sinds 6-12-2026)

- **Gebouwd op 7-12-2026:** de verzamelaar legt nu ook kwartierkoersen vast inclusief voorbeurs en nabeurs van alle Amerikaanse instrumenten, en haalt bij de eerste run 60 dagen terug op, zodat de weken vóór en na de wijziging bewaard zijn. Zodra Yahoo de nachtsessie (20:00–04:00 New York) aanlevert, komt die er vanzelf bij; onder ARCHIEF staat hoeveel nachtbars er binnenkomen.
- **Nulmeting** (futures, juli 2024 – december 2026, `research6/night_segments.json`): na een daldag viel het nachtelijke rendement vooral tussen 20:00 en 04:00 New York, precies het venster van de nieuwe sessie (Nasdaq +8,8 basispunt, t = 2,6; S&P 500 +3,3, t = 1,3). Beschrijvend, één van dertig gemeten cellen: geen bewijs.
- **Te toetsen zodra er 60 handelsdagen nieuwe data zijn (rond maart 2027), vooraf vastgelegd:**
  1. Blijft het effect "nacht na een daldag" bestaan nu het ook in aandelen en indexfondsen verhandelbaar is, en in welk deel van de nacht valt het?
  2. Zet de beweging van de nachtsessie door in de voorbeurs en de gewone sessie, of keert ze om?
  3. Reageren Amerikaanse aandelen 's nachts op de Aziatische en Europese opening, en loopt een van beide voor?
  4. Hoe verloopt de koers na winstcijfers die na het slot komen, nu er 's nachts gehandeld kan worden?
  5. De opening op zondagavond tegenover het slot van vrijdag.
- **Gebouwd op 7-12-2026: de patroonzoeker** (`scanner.py`, scherm PATRONEN › PATROONZOEKER). Toetst elke nacht ruim 50.000 hypothesen op sessieniveau, met correctie voor het aantal pogingen, bevriezing en een live-test. Eerste run: 54.584 getest, 1 door de zeef.
- **Nog open:** winstcijfers en de zondagavondopening als eigen hypothesefamilies; nachtbars zodra Yahoo ze levert; dezelfde zoeker op dagdata van Europa en Azië.

## Gebouwd op 13-11-2026

- Universum naar ruim 3.100 instrumenten: 1.033 Amerikaanse, 810 Europese en 1.161 Aziatische aandelen, 24 beursindices; maandelijkse automatische verversing. De patronen blijven op hun oorspronkelijke lijst rekenen.
- Marktalarm (groen, oranje, rood) in de Cockpit, de analist en bij orders.
- Agenda met rentebesluiten en winstcijfers; waarschuwing bij aankoop vlak voor cijfers.
- INSTRUMENT: koersniveaus en positiegrootte, waardering, nieuws.
- PORTEFEUILLE: risicoscherm met scenario's, positiegrootte op risico, kosten inclusief beurstaks en spread, dagboek, vergelijking met een wereldindex.
- Analist: aandachtspunten voor winstcijfers, goedkoop plus sterke instroom, en plaats in de Aziatische patronen.
- Meldingen op de telefoon via ntfy (standaard uit).
- Handleiding.
- Analist omgebouwd: gewichten volgen het bewijs, keuze op spreiding tegenover de portefeuille, geen voorstellen bij rood alarm. De oude regel loopt mee in het trackrecord (voorvoegsel OUD).

## Getoetst en afgewezen (niet opnieuw proberen zonder nieuwe data)

Uitkomsten staan in `money-flow-command-center/research5/`.

- Vroege instroom detecteren uit koers en volume (debiet, omslag, versnelling)
- Fase versnelt / stabiel / verzwakt binnen positieve instroom, 5 tot 60 dagen
- Aankopen en verkopen door bestuurders (SEC Form 4), los en als filter
- Kwartaalposities van fondsen (SEC 13F), los en als filter
- Waarde volgens de balans (Graham/Buffett), los en gecombineerd met geldstroom
- Marktalarm als rendementsbron: verkleint het grootste verlies, kost rendement
