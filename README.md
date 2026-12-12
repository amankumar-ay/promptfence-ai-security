# PromptFence

**Explainable local prompt-risk triage for AI applications.**

PromptFence flags selected risk patterns in untrusted text, produces a transparent weighted score, and recommends a review action. It has a browser dashboard and a JSON CLI, uses only Python's standard library, and does not call an LLM or external API.

## Quick start

Requires Python 3.10+.

```bash
python app.py
```

Open http://127.0.0.1:8765 in your browser. Stop with Ctrl+C.

Alternatively:

```bash
python promptfence.py --file examples/benign.txt
python -m unittest discover -s tests -v
```

## Design

`text → Unicode normalization → rule checks → weighted score → review recommendation`

The rule IDs and weights are in `promptfence.py`. Scores are capped at 100. Low: 0–19; review: 20–59; high: 60–100. The response lists matched rule IDs and reasons, not the original text. Each rule contributes once. The dashboard is served only on loopback.

## Example output

```json
{"score": 0, "level": "low", "signals": [], "recommendation": "No strong configured signals; still enforce permissions."}
```

## Limits and responsible use

This is a learning prototype, not a production security control or a calibrated probability of attack. Rules can flag innocent security discussions and miss obfuscated or unfamiliar inputs. Never use this score as the sole basis for granting permissions, executing tools, or exposing data. The app has no authentication, so do not expose the server to the internet. Do not enter real secrets into a shared device. The program does not intentionally persist submitted text.

## Next steps

Add a labeled evaluation set, measure precision/recall, compare scoring approaches, and integrate with a sandboxed AI application's review workflow.
