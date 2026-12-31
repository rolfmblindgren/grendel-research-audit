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

R kunne ikke kjøres i miljøet der denne prototypen ble opprettet. R-integrasjonen og avhengighetene må testes på en R-maskin før milepælen kan kalles fullført. For en senere låst analyse skal også renv.lock og systemavhengigheter fryses. [statcheck](https://cran.r-project.org/web/packages/statcheck/refman/statcheck.html)

## Hva prototypen gjør

- Utviklingssøk i 2015 (utenfor pilotens 2016–2025).
- Lagrer første 100 metadataoppføringer, full søkestreng, treffantall, tidspunkt og hash. Dette er ikke full cursor-paginering eller den frosne utvalgstrekningen.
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
3. Implementer GRIM og GRIMMER med separate fasitdata og verifikasjon.
4. Utvid testen til minst 100 positive og 100 negative syntetiske eksempler per regel.
5. Rekrutter uavhengig vurderer og frys kodebok/protokoll før hovedutvalget.

Ingen API-nøkkel eller språkmodell trengs for denne prototypen.
