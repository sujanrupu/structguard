# StructGuard Examples

Each script is runnable on its own once you `pip install` the right extra and
export the relevant API key.

| Script | Shows |
|---|---|
| `openai_example.py` | Basic usage with OpenAI + Pydantic schema + report |
| `anthropic_example.py` | Same, with Anthropic (drop-in client swap) |
| `gemini_example.py` | Gemini — note on `GenerativeModel` instance requirement |
| `groq_example.py` | Groq — note on model selection / JSON mode support |
| `ollama_example.py` | Fully local, no API key |
| `dataclass_example.py` | Using a stdlib `@dataclass` instead of Pydantic |
| `typeddict_example.py` | Using `TypedDict` |
| `json_schema_example.py` | Using a raw JSON Schema dict (no Python class) |
| `error_handling_example.py` | Catching `RetryLimitExceeded`, `SchemaValidationError`, etc. + debug logging |

## Run any example

```bash
pip install structguard[openai]      # or [anthropic], [gemini], [groq]
export OPENAI_API_KEY=sk-...          # matching env var for the provider
python examples/openai_example.py
```

## Gemini quirk to know

`llm=` must be a `genai.GenerativeModel(...)` instance, not the `google.generativeai`
module itself:

```python
import google.generativeai as genai
genai.configure()
model = genai.GenerativeModel("gemini-1.5-pro")   # <- pass this to generate()
```

## Groq quirk to know

Groq's client is OpenAI-compatible (`.chat.completions.create()`), but the
`model=` string must match a currently-hosted Groq model ID that supports
JSON mode — check https://console.groq.com/docs/models since the lineup
changes over time.
