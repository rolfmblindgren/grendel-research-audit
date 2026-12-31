# Validering av Grendel – utkast til kodebok v0.10

**Status 31.12.2026:** utkast, ikke godkjent eller forhåndsregistrert. Ingen uavhengige menneskelige vurderinger er ennå utført. De ti utviklingsartiklene er formålsrettet valgt og maskinelle funn er allerede sett. De er kalibreringsmateriale, ikke blindet valideringsmateriale.

## Faser og uavhengighet

1. Kalibrering: de ti kjente 2015-artiklene, samt syntetiske eksempler. Avklar kodebok, hva som teller som ett resultat og hvordan uklarheter og avrundingsregler håndteres. Endringer dokumenteres.
2. Forslag til blindet validering: ti nye kvalifiserte 2015-artikler fra det arkiverte 410-kandidatmanifestet, i opprinnelig deterministisk rangrekkefølge, uten de ti kjente PMCID/DOI-identitetene. Bruk de avtalte inklusjonskriteriene uten å se automatiske funn; logg alle avgjørelser, inkludert utilgjengelige kilder. Ingen er valgt eller hentet ennå. Ikke fra hovedperioden 2016–2025. Antallet er en praktisk utviklingsmilepæl, ikke en styrkeberegning.
3. To menneskelige vurderere A og B arbeider alene med samme låste kildeversjon. De ser ikke hverandres eller maskinens resultater før hver sin inventarlås. Registrer rolle, kompetanse og eventuell tidligere kjennskap til materialet. Hvis en vurderer har sett funnene i en artikkel, merk denne som ikke blindet og rapporter avvik; ikke skjul eller erstatt den selektivt.
4. En tredje vurderer C kobler A/B sine resultater til et adjudikert inventar, fortsatt uten maskinresultater, dokumenterer alle uenigheter og låser fasiten. Kildetilgang og vurdereridentitet må avklares av prosjektleder. Ingen KI-generert vurdering behandles som en uavhengig menneskelig vurderer.
5. Først etter fasitlås kobles maskintreff til fasiten. Registrer også ikke-koblede resultater og kolonnen/tekstkontekst. Frys programversjonen og analyseplanen før den blindede gjennomgangen. Ved forbedring av verktøy på bakgrunn av denne prøven er den ikke lenger en uavhengig bekreftelse av den forbedrede versjonen; ny prøve må vurderes.
6. Valideringsrapport med usikkerhet publiseres sammen med begrensninger. Hovedutvalget på 100 artikler skal ikke hentes eller undersøkes før prospektiv OSF-forhåndsregistrering av pilotplanen; utvikling og validering som allerede er gjort dokumenteres eksplisitt.

## Referanseenhet: rapportert hypotesetest

Innenfor artiklenes egne analyser, ikke resultater gjengitt fra annen forskning eller testdata i metodeeksempler. En unik rapportert inferensiell test (utfall, analyse, gruppe/kontrast, tidspunkt, modell). Registrer også test med ufullstendige tall eller ikke-standard notasjon. Ikke tell samme test i abstrakt, tabell og tekst flere ganger. Skill estimater, konfidensintervaller og rent deskriptiv statistikk fra hypotesetester. Flere kontraster eller modeller er egne enheter. Registrer testfamilie, kontekst og alle nødvendige rapporterte opplysninger i rationale; bruk stabilt kildeanker og resultatidentitet. En tabellrad med flere tester kan kreve flere referanse-ID-er. Les originalartikkelen, ikke kun HTML-inventaret, og noter manglende figurer/supplementer. Hvis de er nødvendige for den avtalte scope og utilgjengelige, skal scope_complete ikke være yes; rapporter ufullstendig dekning.

### Klassifisering av hver enhet

- consistent: p-verdien er mulig gitt rapportert presisjon og eksplisitt bekreftet testmodell. Bruk dokumenterte avrundingsintervaller, ikke punktlikhet. En eksakt null skrevet som p=0,000 merkes som notasjonssak når det er konsistent med avrunding, separat fra matematisk inkonsistens.
- inconsistent: ingen mulig rapportert p-verdi under dokumentert testmodell og avrunding. Noter formel/fordeling, df, haleretning, eventuell justering, kildetall og regnestykke. Undersøk først trykkfeil, transkripsjon og alternative analyser.
- not_checkable: test er relevant, men opplysninger, modellforutsetninger, korrigering eller presisjon er utilstrekkelige til en entydig avgjørelse. Begrunn. Ikke anta df fra n, ikke bytt ensidig/tosidig etter ønsket resultat. Ingen falske negativer eller feilfrie resultater sluttes av denne kategorien.

Ikke slutt uredelighet, effektstørrelse, klinisk effekt eller kausalitet fra rapporteringsinkonsistens. Deskriptive GRIM/GRIMMER-kandidater og EIBI-design krever egne kodebøker og valideringsnevnere, ikke denne fasiten.

## Kobling og måltall

A/B: tell treff i begge inventarer, bare ett inventar, ekskluderte/dubletter og nye funn hos adjudikator. Beregn klassifikasjonssamsvar kun på entydig koblede enheter; vis alltid nevner og inventory-avvik. Enighet er ikke bevis på riktig fasit.

Maskin: ekstraksjonsdekning (andel unike referansetester som gjenfinnes); ekstraksjonspresisjon med deduplisering; betinget sensitivitet/spesifisitet blant kontrollerbare referanser som også klassifiseres; andel klassifiserte; samlet inkonsistensgjenfinning inkludert tapte/uklassifiserte. Rapporter antall TP, FP, TN, FN med nevnere, avståelser og ikke kontrollerbare. Udefinerte nevnere = ikke estimerbart. Vis fordeling per artikkel; ikke behandle tester innen samme artikkel som uavhengige ved presisjonsestimering. Ti artikler kan gi få eller ingen positive tilfeller. Ingen prevalensestimat eller påstand om tilstrekkelig sensitivitet fra denne utviklingsprøven.

### Beslutningskrav før pilot (forslag til godkjenning)

- Gjennomført separat vurdering og adjudikasjon med komplett kilde- og kandidatkobling, eller dokumentert ufullstendig validering og eksplisitt avgrensing av hva pilotresultater kan si.
- Ingen uløste systematiske kilde-/identitetsfeil, forklarte falske positive, falske negative og avståelser. Ingen selektiv fjerning av vanskelige artikler.
- Frys inklusjonskriterier, utvalg, testfamilier, endepunkter, håndtering av dubletter, ikke kontrollerbare og manglende kilder, usikkerhet, versjoner og avviksmelding. Endre ikke etter at hovedutfall er kjent uten å markere eksplorativt.
- Hvis sensitivitet ikke kan estimeres eller er utilstrekkelig, skal piloten beskrives som metode-/gjennomførbarhetsstudie; ingen påstand om representativ feilrate. Ingen tallfestet godkjenningsgrense foreslås før referansedata og klinisk/metodisk konsekvens er avklart.

## Praktisk verktøy

Del bare kopier av samme kildepakke, ikke runs-mappen med maskinfunn. For identiske kildelåser, behold source-manifest.json og source-regions.csv byte-identiske. Vurdererne fyller separate reference.csv og completion.csv med stabilt pseudonym, UTC-tid, scope og begrensninger; hver låses med src.reference lock. Adjudikator mottar begge låste inventarer, lager egen fasit og fyller adjudication-map.csv med én avgjørelse per opprinnelig rad: include, duplicate eller exclude. En ny enhet funnet av C krever rationale som eksplisitt inneholder 'adjudicator-added:'. Alle koblinger må tilhøre samme artikkel, dubletter må ha primærkobling, og C må ha et annet ID enn A/B. Dette kontrollerer arbeidsflyten, ikke faktisk menneskelig uavhengighet. Alle filer med artikkeltekst eller sensitive arbeidsnotater forblir lokale. Se README for kommandoer.
