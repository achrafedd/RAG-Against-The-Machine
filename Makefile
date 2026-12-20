run:
	@uv run -m src

install:
	@uv sync

debug:
	@uv run -m pdb src/__main__.py

clean:
	@uv run -m pyclean .
	@rm -rf .mypy_cache

lint:
	-uv run -m flake8 src
	-uv run -m mypy src --warn-return-any \
	--warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs \
	--check-untyped-defs

lint-strict:
	-uv run -m flake8 src
	-uv run -m mypy . --strict
