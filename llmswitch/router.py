"""llmswitch — route an LLM call across providers with automatic fallback.

Pure-Python core (no SDK deps). You register providers as callables; the router
tries them in priority order until one succeeds, with optional retries.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

# A provider is just a function: (prompt: str) -> str. Raise on failure.
Provider = Callable[[str], str]


@dataclass
class ProviderSpec:
    name: str
    call: Provider
    priority: int = 100  # lower = tried first


@dataclass
class Attempt:
    provider: str
    ok: bool
    error: str | None = None
    latency_ms: float = 0.0


@dataclass
class Result:
    text: str | None
    provider: str | None
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.text is not None


class Router:
    def __init__(self, *, retries: int = 1, backoff_s: float = 0.0) -> None:
        self._providers: list[ProviderSpec] = []
        self.retries = max(1, retries)
        self.backoff_s = backoff_s

    def register(self, name: str, call: Provider, priority: int = 100) -> "Router":
        self._providers.append(ProviderSpec(name, call, priority))
        self._providers.sort(key=lambda p: p.priority)
        return self

    def complete(self, prompt: str) -> Result:
        attempts: list[Attempt] = []
        for spec in self._providers:
            for attempt_no in range(self.retries):
                t0 = time.perf_counter()
                try:
                    text = spec.call(prompt)
                    dt = (time.perf_counter() - t0) * 1000
                    attempts.append(Attempt(spec.name, True, None, dt))
                    return Result(text=text, provider=spec.name, attempts=attempts)
                except Exception as e:  # noqa: BLE001
                    dt = (time.perf_counter() - t0) * 1000
                    attempts.append(Attempt(spec.name, False, str(e), dt))
                    if attempt_no + 1 < self.retries and self.backoff_s:
                        time.sleep(self.backoff_s)
        return Result(text=None, provider=None, attempts=attempts)
