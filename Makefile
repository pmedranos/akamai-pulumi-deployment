PYTHON ?= python3

.PHONY: validate render compare test

render:
	$(PYTHON) examples/reference-project/rulebuilder.py --environment test
	$(PYTHON) examples/reference-project/rulebuilder.py --environment prod

compare:
	$(PYTHON) examples/reference-project/compare_environments.py

test:
	$(PYTHON) -m unittest discover examples/reference-project/tests

validate: render compare test
