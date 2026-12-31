# Grendel – systematisk forskningsrevisjon

Utviklingsprototype v0.1. Ikke forhåndsregistrert, ingen hovedutvalg eller konklusjoner om ADHD-forskning.

Prosjektplan: https://chatgpt.com/space/page_b5051c9df7008191a828b70cede7eb20

## Installer og kjør

Fedora/Linux med Python 3.11–3.14 (versjonene i requirements.txt er testet med miljøets Python):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make test PYTHON=python
make synthetic PYTHON=python
make search-dev PYTHON=python
make fetch-dev PYTHON=python
make audit-dev PYTHON=python
```

Datakilde: Europe PMC; NCBI PMC OAI-PMH som alternativ ved teknisk feil. Bruk av fulltekster må avklares i henhold til de individuelle lisensene. Rådata legges kun lokalt i git-ignorerte runs/. Ikke legg fulltekster, segmenter eller råuttrekk i en offentlig Git-tjeneste. Kildeidentitet og eksplisitt lisens kontrolleres, men dette er ikke en automatisk juridisk klarering.

## R/statcheck

På en maskin med R:

```r
install.packages("statcheck", repos="https://cloud.r-project.org")
packageVersion("statcheck")
```

Integrasjonen er skrevet mot statcheck 1.6.1. Den sjekker at installert versjon stemmer, og kjører hvert kildeankret tekstsegment separat. Deretter:

```bash
make statcheck-dev
Rscript R/statcheck_segments.R runs/synthetic/segments.csv runs/synthetic/statcheck.csv
```

R kunne ikke kjøres lokalt under utviklingen av v0.1, men den syntetiske integrasjonstesten bestod på [GitHub Actions](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52938697529). R/statcheck må fortsatt testes mot utviklingsartiklene. For en senere låst analyse skal også renv.lock og systemavhengigheter fryses. [statcheck](https://cran.r-project.org/web/packages/statcheck/refman/statcheck.html)

## Hva prototypen gjør

- Utviklingssøk i 2015 (utenfor pilotens 2016–2025).
- Lagrer første 100 metadataoppføringer, full søkestreng, treffantall, tidspunkt og hash. Dette er eldre utviklingssøk; se v0.4 nedenfor for fullstendig kandidatmanifest.
- Henter en artikkel som XML, avviser ikke-JATS-svar og dokumenterer tekniske feil. Alternativ NCBI-kilde sjekker identitet.
- Ekstraherer avsnitt og tabellceller uten sammenslåing på tvers av celler. CSV beholder XPath, original statistikk, tegnposisjon og kildehash.
- Uavhengig SciPy-basislinje rekalkulerer t, F, z, Pearson r med rapporterte frihetsgrader, og khikvadrat i et avgrenset notasjonsspråk. Tar hensyn til avrundingsintervaller for trykt teststatistikk og p-verdi ved likhet. Dette er IKKE statcheck.
- Søker konservativt i hele artikkelen etter ord som kan indikere justering eller alternative fordelinger. Dette gir mange «not_checkable», også når en enkelteksplisitt test kunne vært kontrollert. Forbedring av kontekstforståelse er et senere utviklingsmål.
- Skriver checks.csv, segments.csv og report.json. Merk at segments.csv inneholder kildetekst; kun lokal bruk.

## Statuser

- consistent_under_assumptions: den rapporterte p-verdien er mulig under de eksplisitte standardforutsetningene.
- candidate_inconsistency: matematisk inkonsistenskandidat under de samme forutsetningene. Må vurderes manuelt.
- not_checkable: forutsetninger eller nødvendig data mangler.

Ingen treff er ikke det samme som ingen feil. Regex dekker ikke all notasjon, tabellrader, formler eller justerte tester. Standardforutsetningene er tosidig t/z/r og ujusterte standardfordelinger. Ikke bruk på ikke-standard analyser før konteksten er avklart. Frihetsgrader behandles som rapporterte; eventuell avrunding av ikke-heltallige df er ikke modellert.

## Neste etappe

1. Kjør R-adapteren med syntetiske og ekte utviklingsartikler.
2. Implementer manifest/paginering og de forhåndsdefinerte utvalgsreglene.
3. Kjør GRIM og GRIMMER på kildeankrede, manuelt kvalitetssikrede opplysninger fra utviklingsartiklene.
4. Valider kontrollene videre, inkludert p-verdikontrollen på minst 100 positive og 100 negative syntetiske eksempler per hovedregel.
5. Rekrutter uavhengig vurderer og frys kodebok/protokoll før hovedutvalget.

Ingen API-nøkkel eller språkmodell trengs for denne prototypen.

## GRIM og GRIMMER (v0.2)

Kjør den selvstendige kontrollen på strukturert, kildeankret CSV:

```bash
make granularity-test
python src/granularity.py tests/granularity_fixture.csv --out runs/granularity/checks.csv
```

Se `tests/granularity_fixture.csv` for felter. Opplysningene skal kontrolleres manuelt mot original XML før de brukes. CSV-kontrollen krever artikkel-ID, kildeankre for middelverdi, n, skalainfo og SD, samt artikkelhash; den kontrollerer at feltene finnes, men verifiserer ikke automatisk at ankrene viser riktig statistikk. Den oppfinner ikke n, antall items eller skalagrenser. Numeriske verdier leses som tekst for å bevare rapportert presisjon.

- GRIM: eksakt rasjonell kontroll av heltallssummer for uvektede heltallsobservasjoner eller uvektede, komplette itemgjennomsnitt. Kjente heltallige grenser kan oppgis.
- GRIMMER: begrenset til heltallige observasjoner, dokumentert utvalgs-SD med n−1 i nevneren, og kjent n. Beregner heltallskrav for sum og kvadratsum, paritet og analytiske momentgrenser. Deretter eksakt enumerasjon av oppnåelige momenter med en eksplisitt ressursgrense. Hvis bare nødvendige betingelser passerer, rapporteres `not_checkable` i stedet for å hevde konsistens. Når en eksakt kombinatorisk søking fullføres, kan resultatet gi et momentvitne eller et bevis på umulighet innen forutsetningene.
- Avrundingsintervallene er lukkede, med begge tie-konvensjoner tillatt; dette er konservativt.
- Positive og negative syntetiske eksempler: 100 av hver for hver av de to kontrollene (400 testtilfeller, generert med faste seeds), samt grense- og provenienstester. GRIMMER-fasiten er uavhengig, full enumerasjon av små datasett. Ingen kontroll av et faktisk forskningsresultat er ennå gjort med disse reglene.

Kildene er Brown & Heathers (2017), [GRIM](https://doi.org/10.1177/1948550616673876); Anaya (2016), [GRIMMER](https://doi.org/10.7287/peerj.preprints.2400v1); og [Analytic-GRIMMER i scrutiny](https://cran.rstudio.com/web/packages/scrutiny/vignettes/grimmer.html). Python-implementeringen er uavhengig og er kryssvalidert på syntetiske tilfeller mot R/scrutiny (se v0.3).

GRIMMEST (granularitetskontroll av teststatistikker) er en mulig utforskende utvidelse. Anaya omtalte den i [2017](https://statmodeling.stat.columbia.edu/2017/02/08/authority-figures-spread-happy-talk-still-dont-get-it/). Den er ikke implementert eller del av det primære pilotendepunktet.

## Tabelluttrekk og uavhengig krysskontroll (v0.3)

```bash
python -m src.table_extract runs/PMC4588418/source.xml --out runs/PMC4588418/tables
python -m src.cross_validate --out runs/cross-validation/cases.csv
Rscript R/cross_validate_scrutiny.R runs/cross-validation/cases.csv runs/cross-validation/results.csv
```

Tabellmodulen utvider HTML-tabellen i JATS, inkludert rowspan og colspan, uten å miste celleankere. Den hopper over grafiske, nøstede og uregelmessige tabeller og logger begrunnelsen. Den rekonstruerer bare teststatistikk/p-verdi fra entydige kolonneoverskrifter og samme fysiske rad, og slutter aldri frihetsgrader fra gruppestørrelse. Mulig justering eller uklar statistisk kontekst forblir ikke kontrollerbar. Tabelltreff er egne kandidater; de må dedupliseres mot tekstuttrekk før estimater beregnes.

Beskrivende kandidater eksporteres til `granularity_candidates.csv` med individuelle ankere for middelverdi, SD og eventuelt rapportert n. Parenteser og ±-notasjon er ikke i seg selv bevis på at tallet er SD; en overskrift med n er heller ikke bevis på effektivt n i hvert resultat. Data_type, scale_anchor, items og sd_definition står derfor tomme til manuell gjennomgang. Ikke send kandidatene rett til GRIM som validerte inngangsdata.

Syntetisk krysskontroll: 400 separat genererte tilfeller (100 positive og 100 negative per regel, med mulig gjentakelse av samme kombinasjon), uten skalagrenser, registrert Python-utfall og forventet utfall fra konstruksjonen. R-skriptet kjører den samme tabellen gjennom scrutiny 1.0.0 med eksplisitt antall desimaler og utvalgs-SD. Eventuelle avvik skal synliggjøres, ikke filtreres bort. CI lagrer både inndata og resultat-CSV som artefakt. Dette utforsker samsvar med en annen implementasjon, ikke sensitivitet i publisert forskning.


Krysskontrollen bestod: 400/400 samsvar på syntetiske tilfeller i [CI-kjøring 52940842682](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52940842682). Dette dokumenterer ikke ytelse på reelle artikler.

## Låsbart kandidatmanifest (v0.4)

```bash
python -m src.manifest --out runs/dev-manifest-new
```

CLI-en henter kun utviklingsåret 2015. Cursor-paginering (side på inntil 1000, lite-metadata) lagrer råsvar, søk, tidspunkt og SHA-256. Et endret treffantall, gjentatt kilde-ID/cursor eller ufullstendig resultat gjør opptaket ugyldig. Identiteter dedupliseres via normalisert DOI og PMCID, med eksplisitt konfliktstatus. Kandidatene sorteres etter SHA-256 av en fast seed og kanonisk ID, uavhengig av API-rekkefølgen. Utvalg skjer først etter dokumentert manuell vurdering i rangrekkefølge; ingen kan hoppes over før målantallet er nådd. Manifest og vurderingsskjema opprettes separat og overskrives ikke.

Utviklingssøk 31.12.2026: første flersidesøk avvist på grunn av duplikat og avvik i antall. En ny enkeltforespørsel gav 410 unike kandidater, ingen identitetskonflikter. Manifestets SHA-256: `f34a916e5c75963a69dec1f3e7ab7430e89b2659799550351109743b8e03210c`. Dette er ikke 410 bekreftet kvalifiserte artikler. Ingen er manuelt vurdert i manifestet. Råmetadata og vurderingsskjema er lokale; reproduksjon av samme manifest krever samme arkiverte råsvar, ikke bare en ny live-forespørsel. Hovedutvalget er ikke hentet.

## Lokalt vurderingsverktøy (v0.5)

```bash
python -m src.review runs/PMC* --db runs/review-adhd-dev.sqlite
# Åpne http://127.0.0.1:8765 på samme maskin
```

For syntetisk prøvekjøring:
```bash
make synthetic
python -m src.review runs/synthetic --xml tests/synthetic.xml --db runs/review-synthetic.sqlite
```

Kandidatlisten viser kildeankre, kildeutdrag og de ekstraherte tallene. Rå XML, segmenthash og tegnposisjon kontrolleres for teksttreff; tabellankere må løses entydig og kildehash må stemme. Det verifiserer ikke automatisk at en tabellinnehold er tolket riktig. Automatisk resultat er skjult til første vurdering er lagret. Vurderer, beslutning, begrunnelse og UTC-tid lagres i SQLite med unik kandidat/vurderer-kombinasjon og binding til kandidatsettets hash. Eksport er JSON. Bruk separate databaser til uavhengige vurderere, siden dette er et lokalt enbrukerverktøy og ikke en autentisert, blindet flerbrukerapp. Serveren er begrenset til loopback; ikke publiser rådata eller gjør tjenesten tilgjengelig på internett.

Deskriptive kandidater kan godkjennes for videre granularitetsvurdering, men dette er ikke en GRIM/GRIMMER-dom. Alle ikke-kontrollerbare kandidater må beholde denne statusen til nødvendige forutsetninger er bekreftet. Automatisk resultat er kun en referanse. Deduplisering på tvers av tekst og tabell krever manuell identifisering av samme resultat.

**Validering:** En egen vurderer må telle alle relevante rapporterte tester i et avgrenset referansesett uten å bruke kandidatlisten, inkludert tester ekstraktoren ikke fant. Deretter kobles referanseenheter til kandidater via artikkelhash, kildeanker og resultatidentitet. To uavhengige vurderinger og avklaring av uenighet før sammenlikning med automatisk resultat. Evaluer ekstraksjonsdekning separat fra feilklassifisering; rapporter TP/FP/FN/TN, usikkerhet og andel ikke kontrollerbare. Kandidatlisten alene kan ikke estimere sensitivitet eller spesifisitet. Ingen vurderinger av de reelle kandidatene er gjennomført ennå.

Separat fremtidig spor: [EIBI – revisjonsplan](protocol/eibi-research-track.md). ADHD-protokollen er uendret.

## Uavhengig referanseinventar (v0.6)

```bash
python -m src.reference prepare runs/PMC*/source.xml --out runs/reference-A
```

Vurderer A åpner lokal `source-review.html` og fyller ut `reference.csv` og `completion.csv` uten tilgang til automatiske resultater. Gjenta med en egen mappe for vurderer B, kartlegg alle unike hypotesetester som omfattes av den avtalte kodeboken, også de med ufullstendig notasjon. XML-visningen kan mangle figurer, eksterne supplementer og matematisk struktur; bruk originalartikkelen og logg avgrensningene. Referanseenhet: én unik test per artikkel og resultatidentitet (utfall, gruppe, tidspunkt, modell, kontrast). Ikke tell samme test om igjen i tabell, sammendrag og tekst. Adjudikasjon gjøres uten maskinens resultater, og dokumenteres separat.

Lås adjudikert referanse, eksempel med manuelt ferdigstilte CSV-er:

```bash
python -m src.reference lock --bundle runs/reference-A --reference runs/adjudicated.csv --completion runs/adjudicated-completion.csv --out runs/reference-lock.json
python -m src.reference link --bundle runs/reference-A --reference runs/adjudicated.csv --completion runs/adjudicated-completion.csv --lock runs/reference-lock.json --out runs/linkage runs/PMC*
# Fyll ut links.csv manuelt med match, duplicate, extraneous eller out_of_scope.
python -m src.reference score --bundle runs/reference-A --reference runs/adjudicated.csv --completion runs/adjudicated-completion.csv --lock runs/reference-lock.json --links runs/linkage/links.csv --out runs/validation-metrics.json runs/PMC*
```

Lås og korpusbinding avviser endrede referansedata, ukjente kildeankere, manglende komplett gjennomgang og manglende koblinger. Låsen beviser ikke at vurdereren var uavhengig eller faktisk fant alle resultater; dette krever arbeidsprosedyre. For teststatistikk/p-verdi beregnes dekningsgrad, deduplisert ekstraksjonspresisjon, betinget sensitivitet/spesifisitet blant klassifiserte kontrollerbare resultater, klassifikasjonsdekning og samlet gjenfinningsrate for referansebekreftede avvik (også manglende/uklassifiserte). Ikke-kontrollerbare referanseenheter rapporteres separat. Udefinerte nevnere gir null (JSON null, ikke null prosent). Ingen reell fasit eller validitetsestimat er etablert. GRIM/GRIMMER trenger en egen referansekodebok.

EIBI: [foreløpig kohortkart](protocol/eibi-cohort-map.md) er utarbeidet uten endring av ADHD-protokollen.

## Utviklingskjøring v0.7

Ti utviklingsartikler (2015) er hentet og analysert maskinelt, med 305 kandidater og 3 034 kilde-regioner. Se [kjøringslogg](protocol/development-run-v0.7.md). Ett manuelt initiert eksempel på sprikende deltakerantall og betinget ANOVA/post-hoc-inkonsistens ble dokumentert mot utgiverens artikkel. Dette er en utforskende kontroll, ikke et maskinelt treff eller en estimert feilrate. `src.followup` gir etterprøvbare regnestykker, men krever verifiserte forutsetninger og manuell kildekobling. Ingen påstand om uredelighet. Hovedutvalget er fortsatt urørt.

## Uavhengig statcheck-kjøring på utviklingsartiklene (v0.8)

```bash
python -m src.statcheck_dev --local-root runs --out runs/statcheck-development
```

Krever R/statcheck 1.6.1. Det faste utviklingsmanifestet binder de ti 2015-artiklene til SHA-256 for nøyaktig ordnet tekstgrunnlag (segmenttype og tekst; XPath kan variere med OAI-innpakning). Kildeidentitet, lisensopplysning, segmentantall og teksthash kontrolleres før R. Uten `--local-root` hentes kildene på nytt med samme kontroll. Endret tekst, utilgjengelig fulltekst eller feil i R rapporteres som ufullstendig kjøring, aldri som null treff. CI-jobben kjører bare på den dedikerte utviklings-PR-en og arkiverer kun summerte numeriske resultater, ikke rå artikkeltekst. Treff og feilflagging fra statcheck er kandidater, ikke manuelt bekreftede feil. En sammenlikning av antall treff er heller ikke et mål på sensitivitet.

**Rettelse etter første CI-kjøring:** 7/10 artikler ble kjørt, tre ble avvist etter kildeinnhenting (PMC4505991, PMC4588418, PMC4591510). Statcheck returnerte ett kandidatflagg (PMC4429327), ingen signifikansbeslutningsflagg blant de sju. Kandidaten må vurderes manuelt. Ny innhenting fra den opprinnelige NCBI OAI-kilden bestod uendret teksthash for alle tre avviste artikler lokalt. Manifestet angir nå opprinnelig leverandør; verifikasjon skjer før eventuell overgang til alternativ kilde. Ingen teksthash eller nevnere er endret. Begge kilder må avvises hvis ingen samsvarer. Se [første CI-kjøring](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52947763639).

Komplett kjøring: 10/10, 2 statcheck-treff, 1 flagg, ingen beslutningsflagg ([CI 52948883987](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52948883987)). [Utforskende krysskontroll og kildeeksempel](protocol/development-statcheck-review.md). Ny sporbarhet binder hvert statcheck-treff til segmentordinal og råtreffhash og rapporterer eksakt råtekstmatch i samme segment, men ikke automatisk semantisk kobling. Ingen rå artikkeltekst i CI-artefakt; ingen validert feilrate.

## Uavhengig dobbeltvurdering og adjudikasjon (v0.10)

[Utkast til valideringskodebok](protocol/validation-codebook.md). De ti eksponerte utviklingsartiklene er kalibrering; en ny separat 2015-prøve foreslås for blindet validering, ikke hovedutvalget. Ingen nye artikler er hentet eller vurdert.

Etter at A og B har låst hver sin komplette kildebaserte vurdering (se v0.6), skal en tredje vurderer avklare forskjellene før maskinresultatene åpnes:

```bash
python -m src.reference_pair prepare --bundle runs/source-only \
  --a runs/A/reference.csv runs/A/completion.csv runs/A/lock.json \
  --b runs/B/reference.csv runs/B/completion.csv runs/B/lock.json \
  --out runs/adjudication
# C fyller adjudication-map.csv, adjudicated.csv og completion.csv.
python -m src.reference_pair finalize --bundle runs/source-only \
  --a runs/A/reference.csv runs/A/completion.csv runs/A/lock.json \
  --b runs/B/reference.csv runs/B/completion.csv runs/B/lock.json \
  --final runs/adjudication/adjudicated.csv --completion runs/adjudication/completion.csv \
  --mapping runs/adjudication/adjudication-map.csv --out runs/adjudication-locked
```

Bruk adjudication-locked/reference-lock.json med den eksisterende reference link/score-flyten. Pair-receipt.json knytter begge opprinnelige låser, fullstendig adjudikasjonskart, endelig referanselås og samsvarstall. Ingen maskinresultater brukes i dette trinnet. Fysiske låser og ulike ID-er beviser ikke at menneskene har arbeidet uavhengig. Syntetiske tester alene etablerer ikke gyldighet i forskning.
