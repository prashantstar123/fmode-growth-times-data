.PHONY: reproduce reproduce-plain verify test
reproduce:
	bash reproduce.sh
reproduce-plain:
	python3 -m reproduction
verify:
	.venv/bin/python -m reproduction --verify-only
test:
	.venv/bin/python -m unittest discover -s tests -v
