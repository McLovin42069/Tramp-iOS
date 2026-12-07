# Qtron · handleiding

Qtron draait volledig op je eigen pc. Het toont waar geld heen stroomt, meet een aantal vaste handelsregels live, bewaakt een papieren portefeuille en legt elke nacht data vast.

**Belangrijk vooraf.** Geen enkel signaal in Qtron is statistisch bewezen op ongeziene data. Ruim 2.300 varianten zijn getoetst; wat overbleef zijn regels die na hun zoekperiode hetzelfde teken hielden. Gebruik Qtron om gedisciplineerd te testen en om risico te bewaken, niet als garantie op rendement. Dit is geen beleggingsadvies.

## Starten

- Klik op het icoon **Qtron** op het bureaublad of in het programmamenu.
- De eerste keer laden duurt enkele minuten (koersen van ruim 3.000 instrumenten). Daarna komt alles van schijf.
- Op je telefoon, op hetzelfde wifi-netwerk: het adres dat de installer toonde (`http://<ip-van-de-pc>:8501`).

## De zeven secties

| Sectie | Waarvoor |
|---|---|
| **COCKPIT** | Het dagelijkse overzicht: marktalarm, actieve regels, waar het geld heen stroomt, agenda. Begin hier. |
| **GELDSTROMEN** | Signalen per instrument, stroomkaart, heatmap, echte fondsstromen, regime en ranglijsten. |
| **INSTRUMENT** | Alles over één instrument: stromen, koersniveaus, positiegrootte, waardering, nieuws en winstdatum. |
| **PATRONEN** | De patroonzoeker, en de zeven oudere vaste regels met hun live-score. |
| **ONDERZOEK** | Het voorspelmodel, de kwantscore en de toetsen, met de methode. |
| **PORTEFEUILLE** | Papieren handel met kosten, risicoscherm, dagboek en vergelijking met een wereldindex. |
| **ARCHIEF** | Wat Qtron onthoudt en wat de verzamelaar elke nacht vastlegt. |

Een instrument zoeken: typ een ticker of naam in het zoekveld links. Een rij in een tabel aanklikken opent het scherm INSTRUMENT.

## Dagelijkse werkwijze

1. **Open de COCKPIT.** Kijk eerst naar het marktalarm.
2. **Lees de vaste regels.** Regels met "ACTIEF" schrijven vandaag een positie voor; de knop eronder opent de uitleg.
3. **Bekijk je portefeuille** als er een rode balk met een verkoopsignaal staat.
4. **Wil je kopen?** Open de ANALIST (knop rechtsboven) of zoek zelf een instrument. Controleer in INSTRUMENT de winstdatum en bepaal de positiegrootte.
5. **Plaats de order op papier** onder PORTEFEUILLE › HANDELEN en vul in waarom je koopt.

## Het marktalarm

Vier metingen: de S&P 500 onder zijn 200-dagengemiddelde, hoogrentende obligaties die terrein verliezen, volatiliteit op korte termijn boven die op drie maanden, en minder dan 40% van de sectoren in een stijgende trend.

- **GROEN**: geen of één meting slaat aan.
- **ORANJE**: twee van de vier.
- **ROOD**: drie of vier.

Getoetst op de S&P 500 sinds 1993: bij ROOD was de kans op meer dan 10% verlies binnen 20 dagen 6,7%, tegenover 0,7% bij GROEN. Uitstappen bij ORANJE of ROOD verkleinde het grootste verlies van −55% naar −31%, maar kostte ongeveer 3,5 procentpunt rendement per jaar. Het alarm voorspelt geen crash; het zegt dat het risico hoog staat.

## De patroonzoeker

Sinds 6 december 2026 handelen de Amerikaanse beurzen 23 uur per dag. De patroonzoeker (sectie PATRONEN) doorzoekt elke nacht tienduizenden mogelijke regels van de vorm "houd instrument X aan in dagdeel T als signaal Y in een eerder dagdeel steeg of daalde".

De dag is opgedeeld in zes stukken (Belgische tijd): nabeurs 22:00–02:00, nachtsessie 02:00–10:00, voorbeurs 10:00–15:30, openingsuur 15:30–16:30, middag 16:30–21:00, slotuur 21:00–22:00.

Wie zo breed zoekt, vindt altijd toevalstreffers. Daarom werkt de zoeker als een trechter:

1. **Zeef.** Een regel blijft alleen over als hij een correctie voor het totale aantal pogingen doorstaat, beter is dan het instrument altijd aanhouden, in beide helften van de periode werkt en meer oplevert dan de handelskosten.
2. **Bevriezen.** De overblijver krijgt de datum van die dag en verandert nooit meer.
3. **Live-test.** Alleen dagen daarna tellen. Na minstens 30 live-signalen met t boven 2 na kosten wordt hij **BEVESTIGD**; staat hij na 40 signalen negatief, dan wordt hij **VERWORPEN**.

**Handel alleen op BEVESTIGD.** Een regel "IN TEST" is een van tienduizenden die getoetst zijn en zegt op zichzelf niets. Geen kandidaten is een normale uitkomst, zeker in de eerste maanden.

Buiten de gewone beursuren is de handel dun en kun je alleen limietorders plaatsen. Ga na of je broker de nachtsessie aanbiedt.

## Vaste regels (oud)


Elke regel is bevroren op de startdatum. Vanaf dan legt Qtron elk signaal met tijdstempel vast en elk gerealiseerd rendement in een logboek dat niet achteraf te wijzigen is.

- **Zoek**: de periode waarin de regel gevonden is.
- **Toets**: latere data die bij het zoeken niet gebruikt is.
- **Live**: sinds de startdatum. Alleen dit deel is een echte toets.
- **t boven 2** geldt als statistisch overtuigend.

Status: IN OBSERVATIE (minder dan 20 dagen in positie), LIVE BEVESTIGD (t boven 2), LIVE POSITIEF · NIET BEWEZEN, of LIVE NEGATIEF. Reken op maanden tot jaren voordat de live-score iets bewijst.

## De analist

De analist werkt in drie stappen.

1. **Gewichten volgen het bewijs.** Geldstroom, voorspelmodel en kwantscore wegen mee naar de mate waarin ze op ongeziene data werkten. Bovenaan staat hoe sterk dat bewijs is: GEEN, ZWAK of BEWEZEN. Zolang het niet BEWEZEN is, is een wereldindexfonds de eerlijke basiskeuze en is de selectie vooral een goed gespreide mand.
2. **Kiezen volgens jouw stijl.** Standaard *geconcentreerd*: de hoogste scores eerst en het meeste geld naar de hoogste score, zonder spreidingsregel. Kies je *gespreid*, dan krijgen kandidaten met weinig samenhang met je posities voorrang, met hooguit twee per sector of land. Onder "Waar zoeken" kun je ook alleen in Technologie & AI zoeken.
3. **Uitsluiten.** Geen voorstellen bij een rood marktalarm; "goedkoop met sterke instroom" valt af, en in de gespreide stijl ook extreem beweeglijke aandelen.

Per kandidaat staan de redenen en de aandachtspunten, zoals winstcijfers binnen een week. De analist leest geen nieuws en kent je vermogen niet. De eerste versie (70% geldstroom, 30% model) loopt op de achtergrond mee: onder ARCHIEF staan beide trackrecords, de oude met het voorvoegsel "OUD".

## Zo test je Qtron op lange termijn

1. Koop niet alles in één keer en niet elke dag. Leg **één keer per maand, op een vaste dag**, een vast bedrag in (bijvoorbeeld 10.000 van de 100.000), gelijk verdeeld over de voorstellen van de analist.
2. Houd elke maandaankoop ongeveer 60 handelsdagen aan en verkoop dan, tenzij de portefeuille eerder een verkoopsignaal geeft. Kies die regel vooraf en wijk er niet van af.
3. Vul bij elke order de reden in. Het DAGBOEK vergelijkt elke aankoop met de wereldindex over dezelfde periode.
4. Beoordeel op het verschil met de index, niet op de winst. Reken op minstens een jaar voordat het iets zegt.
5. Open Qtron op zoveel mogelijk handelsdagen: het legt dan automatisch de selectie van de analist vast, ook als je niets koopt. Dat trackrecord (ARCHIEF) is de zuiverste meting.

## Portefeuille

- **POSITIES**: elk bezit met advies (HOUDEN, HERBEOORDELEN, VERKOPEN) en de reden.
- **HANDELEN**: order plaatsen. De rekenhulp rechts geeft een positiegrootte waarbij je bij het raken van de stop een vast percentage van je portefeuille verliest.
- **RISICO**: beweeglijkheid, slechtste dag en 20 dagen, samenhang tussen posities, verdeling per categorie en munt, en wat-als-scenario's. Dit zijn schattingen uit de laatste twee jaar; in een crisis valt het verlies hoger uit.
- **DAGBOEK**: elke aankoop met je reden en het resultaat tegenover de wereldindex.
- **TEGENOVER DE INDEX**: alleen het verschil met de index zegt iets over je keuzes.
- **INSTELLINGEN**: kosten (makelaar, Belgische beurstaks, spread), stops en risico per positie.

## De verzamelaar

Draait elke nacht om 23:20, ook als het venster dicht is, zolang de pc aan staat. Hij legt signalen en rendementen van de patronen vast, archiveert kwartierkoersen, optiemarktdata, nieuwskoppen en crypto-rente, bewaakt het marktalarm en ververst maandelijks de lijst met instrumenten. Onder ARCHIEF zie je wanneer hij het laatst liep; daar staat ook de knop "Nu verzamelen".

## Meldingen op je telefoon (optioneel)

Links onder "Meldingen op je telefoon" kun je een ntfy-onderwerp invullen. Dan stuurt de verzamelaar een bericht als het marktalarm of de actieve patronen wijzigen. Dit loopt via de dienst ntfy.sh en verlaat dus je netwerk. Standaard staat het uit.

## Onderhoud

- Bijwerken: voer de nieuwe `install-qtron.sh` uit. Geheugen, portefeuille en archief blijven behouden.
- Herstarten: `systemctl --user restart qtron`
- Instrumentenlijst nu verversen: `cd ~/qtron && .venv/bin/python build_universe.py`
- Alles staat in `~/qtron`; je gegevens in `~/qtron/cache`. Maak daarvan af en toe een kopie.

## Wat getoetst en afgewezen is

Vroege instroom herkennen uit koers en volume, versnellende tegenover verzwakkende instroom, aankopen door bestuurders, kwartaalposities van grote fondsen en waardering volgens de balans leverden op onze data geen bruikbaar signaal op. De details staan in `WACHTLIJST.md`.
