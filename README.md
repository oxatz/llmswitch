# 🔀 llmswitch

A tiny, dependency-free router that calls LLM providers in priority order and
**falls back automatically** when one fails. No SDK lock-in — a provider is just
a function `(prompt) -> str`.

```python
from llmswitch import Router

router = (
    Router(retries=2, backoff_s=0.5)
    .register("openai",    call_openai,    priority=10)
    .register("anthropic", call_anthropic, priority=20)
    .register("local",     call_llamacpp,  priority=99)  # last resort
)

res = router.complete("Summarize EIP-1559 in one line.")
print(res.text)        # the answer
print(res.provider)    # who served it
print(res.attempts)    # full audit trail of what was tried
```

## Why

Every serious LLM app needs fallback: providers rate-limit, 502, or go down.
`llmswitch` gives you ordered failover + retries + a per-attempt audit trail in
~60 lines, with zero dependencies. Wrap any SDK behind a plain function.

## Behavior

- Providers tried in ascending `priority` (lower first).
- Each provider retried up to `retries` times with optional `backoff_s`.
- First success returns immediately; `Result.attempts` records every try.
- If all fail, `Result.ok is False` and `text is None`.

## Demo

```bash
python -m llmswitch
```

```
answer : [secondary] echo: ping
served : anthropic
trail  :
   - openai: fail (502 from primary provider)
   - openai: fail (502 from primary provider)
   - anthropic: ok
```

## Test

```bash
python -m pytest -q
```

## License

MIT
