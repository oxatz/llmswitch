"""Demo: python -m llmswitch — shows fallback across flaky providers."""
from __future__ import annotations

import sys

from .router import Router


def main(argv: list[str] | None = None) -> int:
    calls = {"primary": 0, "secondary": 0}

    def flaky_primary(prompt: str) -> str:
        calls["primary"] += 1
        raise RuntimeError("502 from primary provider")

    def reliable_secondary(prompt: str) -> str:
        calls["secondary"] += 1
        return f"[secondary] echo: {prompt}"

    router = (
        Router(retries=2, backoff_s=0)
        .register("openai", flaky_primary, priority=10)
        .register("anthropic", reliable_secondary, priority=20)
    )

    res = router.complete("ping")
    print(f"answer : {res.text}")
    print(f"served : {res.provider}")
    print("trail  :")
    for a in res.attempts:
        flag = "ok" if a.ok else f"fail ({a.error})"
        print(f"   - {a.provider}: {flag}")
    return 0 if res.ok else 1


if __name__ == "__main__":
    sys.exit(main())
