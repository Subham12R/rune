"""Smoke test: is the pipe alive and can the model follow a trivial format?

Not a capability eval. Exits 1 on any failure so it can gate CI later.

Run from backend/:
  uv run python -m evals.smoke
  uv run python -m evals.smoke qwen2.5:1.5b mimo-v2.6:9b
"""

import sys

from server.providers.ollama import OllamaProvider

CASES = [
    ("What is 17 × 6? Reply with only the number.", "102"),
    ("What is 144 ÷ 12? Reply with only the number.", "12"),
    ("What is 1000 - 357? Reply with only the number.", "643"),
]


def main(models: list[str]) -> None:
    failed = 0
    for model in models:
        provider = OllamaProvider(model)
        for prompt, expected in CASES:
            got = provider.invoke(prompt).text
            ok = got == expected
            failed += not ok
            print(f"{'✓' if ok else '✗'} {model:<18} expected {expected:<4} got {got!r}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1:] or ["mimo-v2.6:9b"])
