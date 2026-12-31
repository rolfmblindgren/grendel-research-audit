PYTHON ?= python3
.PHONY: test synthetic search-dev fetch-dev audit-dev statcheck-dev
test:
	$(PYTHON) -m unittest discover -s tests -v
synthetic:
	$(PYTHON) src/audit.py audit tests/synthetic.xml --out runs/synthetic
search-dev:
	$(PYTHON) src/audit.py search-dev --out runs/dev-search
fetch-dev:
	$(PYTHON) src/audit.py fetch PMC4588418 --out runs/PMC4588418
audit-dev:
	$(PYTHON) src/audit.py audit runs/PMC4588418/source.xml --out runs/PMC4588418
statcheck-dev:
	Rscript R/statcheck_segments.R runs/PMC4588418/segments.csv runs/PMC4588418/statcheck.csv

.PHONY: granularity-test
granularity-test:
	$(PYTHON) src/granularity.py tests/granularity_fixture.csv --out runs/granularity/checks.csv
