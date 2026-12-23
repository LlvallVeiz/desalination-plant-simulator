PYTHON ?= python3
export PYTHONPATH := src

.PHONY: test demo compare validate preview report
test:
	$(PYTHON) -m unittest discover -s tests -v
demo:
	$(PYTHON) -m desalination simulate
compare:
	$(PYTHON) -m desalination compare --all
validate:
	$(PYTHON) -m desalination validate
preview:
	$(PYTHON) tools/make_preview.py
report:
	$(PYTHON) -m desalination report
