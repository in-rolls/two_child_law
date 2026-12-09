.PHONY: all estimate figures tables paper test check clean

all: estimate figures tables paper

estimate:
	Rscript --vanilla scripts/01_estimate.R

figures: estimate
	Rscript --vanilla scripts/02_figures.R

tables: estimate
	Rscript --vanilla scripts/03_tables.R

paper: figures tables
	cd ms && latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex

test: estimate figures tables
	Rscript --vanilla -e "testthat::test_dir('tests/testthat', stop_on_failure = TRUE)"

check: all test

clean:
	rm -rf output/* figs/* tabs/* ms/*.aux ms/*.bbl ms/*.blg ms/*.fdb_latexmk ms/*.fls ms/*.log ms/*.out
