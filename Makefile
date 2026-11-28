.PHONY: setup generate update preview check

setup:
	uv sync --locked

generate:
	uv run --locked python -m scripts.generate_profile

update:
	uv run --locked python -m scripts.fetch_github_stats
	$(MAKE) generate

preview:
	uv run --locked python -m scripts.generate_profile --preview

check:
	uv run --locked python -m unittest discover -s tests
	uv run --locked python -m scripts.generate_profile --check
