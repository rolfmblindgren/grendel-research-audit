# Statcheck og Grendel – utforskende krysskontroll

## Første komplette kjøring

[GitHub Actions 52948883987](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52948883987) (statcheck 1.6.1, 31.12.2026): 10/10 artikler, 1 972 verifiserte segmenter, 2 statcheck-treff, 1 inkonsistensflagg, 0 beslutningsflagg. Alle fire jobber var grønne. PR #7 er merget. Den forrige mislykkede kjøringen er bevart i historikken. Kildevalget ble korrigert uten å endre teksthash.

| PMCID | Grendel tekstkandidater | Grendel tabelltestkandidater | Statcheck-treff | Statcheck-flagg |
|---|---:|---:|---:|---:|
| PMC4298102 | 0 | 0 | 0 | 0 |
| PMC4429327 | 1 | 0 | 1 | 1 |
| PMC4505991 | 0 | 0 | 0 | 0 |
| PMC4519336 | 1 | 0 | 0 | 0 |
| PMC4569813 | 0 | 26 | 0 | 0 |
| PMC4576517 | 26 | 15 | 0 | 0 |
| PMC4588418 | 3 | 4 | 1 | 0 |
| PMC4591510 | 0 | 0 | 0 | 0 |
| PMC4615933 | 0 | 10 | 0 | 0 |
| PMC4620316 | 2 | 0 | 0 | 0 |
| Sum | 33 | 55 | 2 | 1 |

Grendel-kandidatene inkluderer ufullstendig rapporterte, ikke kontrollerbare og mulig dupliserte resultater. Statcheck krever gjenkjennbar notasjon; dessuten leser den enkeltceller, ikke rekonstruerte tabellrader. Tallene kan derfor ikke brukes til å beregne sensitivitet eller hevde at differansen er oversette feil. Uavhengig fasit gjenstår.

## Kildekontroll av mulig flagg

[PMC4429327](https://pmc.ncbi.nlm.nih.gov/articles/PMC4429327/), *Improved quality of life among adolescents with attention-deficit/hyperactivity disorder is mediated by protective factors: a cross sectional survey*.

Lokal verifisert JATS, segment 101 (én-basert), kildeanker /article/body/sec[3]/sec[3]/p, beskriver modellsamsvar med chi-kvadrat 846,541, df=524 og p=0,000. Under standard chi-kvadratfordeling er høyresannsynligheten 1,3665256162 × 10⁻¹⁷. Ved avrunding til tre desimaler blir dette 0,000; det er likevel misvisende å angi p som lik null. Bedre rapportering er p < 0,001. Grendels avrundingsregel gir konsistent under standardforutsetninger. Dette er en KI-assistert kildekontroll, ikke uavhengig menneskelig adjudikasjon. Statcheck har ett flagg i samme artikkel; den aggregerte loggen identifiserer ikke det eksakte resultatet. Derfor er koblingen foreløpig, ikke bekreftet.

Andre artikkel med statcheck-treff: [PMC4588418](https://pmc.ncbi.nlm.nih.gov/articles/PMC4588418/). Et mulig samsvarende resultat i lokal JATS, segment 20, er Pearson r(68) = 0,577, p < 0,01; tosidig referanseberegning p ≈ 1,71 × 10⁻⁷. Grendel klassifiserer konservativt som ikke kontrollerbart på grunn av artikkelens overordnede kontekstmarkør. Ingen endelig kobling fra aggregert statcheck-logg.

## Ny sporbarhet

Neste dedikerte utviklingskjøring eksporterer segmentordinal, SHA-256 av statchecks råtreff, flags og eventuelt eksakt råtekstmatch med Grendel i samme segment. Ingen rå artikkeltekst lagres som CI-artefakt. Manglende eksakt match kan skyldes forskjellig formatering eller ekstraksjon; det er ikke en falsk negativ. Manuell kildekobling kreves for semantisk ekvivalens. Utviklingssettet er ikke blindet; ikke bruk det som uavhengig referanse. Uavhengig dobbeltvurdering og låsing av pilotprotokoll gjenstår. Hovedutvalget er urørt.

## Oppfølging etter PR #8

[CI 52953696618](https://github.com/rolfmblindgren/grendel-research-audit/actions/runs/52953696618) bestod alle fire jobber. Begge statcheck-treff hadde eksakt råteksthash og samme segmentordinal som én Python-kandidat hver. PMC4429327 segment 101: statcheck error TRUE, decision_error FALSE; Grendel consistent_under_assumptions. PMC4588418 segment 20: statcheck error FALSE, decision_error FALSE; Grendel not_checkable. Dermed er de to foreløpige kildekoblingene ovenfor bekreftet på treffnivå. Uavhengig menneskelig vurdering av statistisk kontekst gjenstår. Ingen sensitivitet kan estimeres ut fra disse to koblingene.
