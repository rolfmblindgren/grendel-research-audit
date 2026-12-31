# Utviklingskjøring v0.7 – 31.12.2026

Ti utviklingsartikler fra 2015, seks tidligere innhentet og fire nye (manifest-rang 7, 17, 18 og 21). Fire nye ble valgt formålsrettet for variasjon i kvantitativ ADHD-relatert forskning, ikke som statistisk utvalg; ingen påstand om at alle tidligere kandidater er screenet. Ingen artikler fra hovedperioden er hentet.

| PMCID | Segmenter | Teksttreff | Tabelltester | Beskrivende par | Kilde-SHA-256 |
|---|---:|---:|---:|---:|---|
| PMC4298102 | 509 | 0 | 0 | 12 | `2640a4da388707cb4226b9b681548d4ed5da559521f18cb8ade986c246a42800` |
| PMC4429327 | 113 | 1 | 0 | 8 | `5e4a2392bd090f94e429035d696860cf5aec1adbf0e94f63af563693c115d5ab` |
| PMC4505991 | 143 | 0 | 0 | 36 | `168524e26f841922942f2c69dbf4e60be37226a780ac6b28f44fa49790d1f3b5` |
| PMC4519336 | 162 | 1 | 0 | 0 | `b2a20a238209e1607f153b7dfcc7e3ff895069a1185f708e71d1c00ef59db455` |
| PMC4569813 | 388 | 0 | 26 | 64 | `4b275a1323de6e2d30f2265126f060f5042503c6c84900662f8dc29e1837823b` |
| PMC4576517 | 257 | 26 | 15 | 58 | `c03e937e70ec0d534cc7f1be276378be205a4897894b031ad039bc529c16d6b8` |
| PMC4588418 | 59 | 3 | 4 | 21 | `2f42fca71b867a56224698f9a85990c2f6caf2731577b4a41a4f436dc4610d97` |
| PMC4591510 | 142 | 0 | 0 | 0 | `a15e9a409824a64c429b2076b9cb8743db98ab9ef297ead987213ef3f54c18d0` |
| PMC4615933 | 184 | 0 | 10 | 18 | `d441ed98b3c47fe5a1f9624fb7563339bda0441364746c8ce9139c3e5d92dde5` |
| PMC4620316 | 15 | 2 | 0 | 0 | `d59a7ec793cf4994883253ccd6aed3fe901f6fc0a5b891b841f38b94565d1005` |

32 tabeller, 27 ekstrahert. 88 hypotesetestkandidater (33 tekst, 55 tabell), hvorav 87 uten klassifikasjon og én konsistent under automatiske standardforutsetninger. 217 beskrivende kandidater (21 med n i overskrift). Totalt 305 kandidater, ikke unike tester; ingen bekreftede automatiske inkonsistensflagg. Referanseinventar har 3 034 XML-regioner, ikke antall tester. Ingen reell uavhengig referanse er ferdig. R/statcheck er fremdeles ikke kjørt på disse artiklene.

## Eksempel på manuell kontroll – ikke del av den primære pilotanalysen

[Sharif et al. (2015), DOI 10.5812/ijp.25(3)2015.474](https://brieflands.com/journals/ijp/articles/474), artikkel PMC4505991. Kildesjekk mot utgiver og lokal JATS. Vurdering utført av KI, ikke uavhengig menneskelig adjudikasjon.

1. Deltakerflyt: 90 innrullert, 90 omtalt som fullført, 4 + 5 frafall; forventet fullført 81 dersom kategoriene er disjunkte og samme kohort. Resultatavsnittet omtaler 81 barn. Tekstens tall er innbyrdes inkonsistente under den naturlige lesningen. Sannsynlig skrive-/rapporteringsfeil, ikke belegg for fusk. Kildeanker for resultatavsnitt: `/*/*[3]/*/*[2]/*/*[2]/*[4]/*[2]`.
2. Tabell 2, baseline: omnibus-p for depresjon 0,700; post-hoc p 0,014. For angst: 0,815 versus <0,001; for mental helse: 0,484 versus 0,001. Metodeavsnittet beskriver ordinær enveis ANOVA og Tukey. Hvis de rapporterte p-verdiene gjelder samme tid, utfall, observasjoner og felles feilvarians, må t² for hver parvise kontrast være ≤ (k−1)F. Med tre grupper og ≤90 deltakere er høyeste residual-df 87. Ved å tillate avrunding og alle heltallige df 1–87 fås nedre grenser for selv ujustert tosidig parvis p på henholdsvis 0,3992, 0,5230 og 0,2293. Tukey-justering kan ikke redusere disse. De rapporterte post-hoc-verdiene er derfor uforenlige under disse forutsetningene. Kolonne-/radforskyvning eller ulik analyse kan forklare mønsteret; originaldata og avklaring fra forfatterne trengs før en endelig dom om analysen.
   - Kildeankere (rader): `/*/*[3]/*/*[2]/*/*[2]/*[4]/*[10]/*[3]/*[2]/*[5]`, `/*/*[3]/*/*[2]/*/*[2]/*[4]/*[10]/*[3]/*[2]/*[9]`, `/*/*[3]/*/*[2]/*/*[2]/*[4]/*[10]/*[3]/*[2]/*[13]`.
   - Reproduserbart regnestykke: `from src.followup import pairwise_lower_bound; pairwise_lower_bound('0.700', 3, 87)`. Dette er en eksplorativ, manuelt initiert regel, ikke et automatisk treff eller preregistrert pilotregel.

Ingen eksterne henvendelser, anklager eller publisering. Ikke bruk avvikene til å anslå prevalens. Forfatterens data og analyse er ikke revidert.
