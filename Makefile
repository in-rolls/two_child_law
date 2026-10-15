PYTHON ?= uv run python
PYTHON_VERSION ?= 3.13
ACTIONLINT_IMAGE ?= rhysd/actionlint:1.7.12

.PHONY: restore analysis fertility-selection manuscript paper format lint test check check-python ci-docker clean

restore:
	uv sync --locked

analysis:
	$(PYTHON) -m quota_fertility.pipeline

fertility-selection:
	$(PYTHON) -m quota_fertility.selection

manuscript:
	cd ms && latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex

paper: analysis
	$(MAKE) manuscript

format:
	$(PYTHON) -m black src tests
	$(PYTHON) -m isort src tests

lint:
	$(PYTHON) -m black --check src tests
	$(PYTHON) -m isort --check-only src tests
	$(PYTHON) -m flake8 src tests

test:
	$(PYTHON) -m pytest

check-python: paper lint test

check: check-python
	actionlint

ci-docker:
	docker run --rm -v "$(CURDIR):/work" -w /work -e UV_PROJECT_ENVIRONMENT=/tmp/venv -e PIP_ROOT_USER_ACTION=ignore python:$(PYTHON_VERSION)-slim sh -c 'apt-get update && apt-get install -y --no-install-recommends make git latexmk texlive-xetex texlive-latex-extra texlive-fonts-recommended fonts-dejavu-core && pip install uv && uv sync --locked && make check-python'
	docker run --rm -v "$(CURDIR):/work:ro" -w /work $(ACTIONLINT_IMAGE)

clean:
	cd ms && latexmk -C main.tex
