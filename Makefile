VENV = .venv
PYTHON = $(VENV)/bin/python3
MAIN = a_maze_ing.py
CONFIG = config.txt
REQUIREMENTS = requirements.txt

.PHONY: install run debug clean lint lint-strict

install:
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install -r $(REQUIREMENTS)

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -path './$(VENV)' -prune -o -type d \
	-name '__pycache__' -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

lint:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --warn-return-any \
	--warn-unused-ignores \
	--ignore-missing-imports \
	--disallow-untyped-defs \
	--check-untyped-defs


lint-strict:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --strict
