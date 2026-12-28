# Omega Prime (Dec 22 2025)

**Status: under consideration. Every number is UNTESTED.** No ratings from real people have
been collected, so nothing here has been validated. It is not medical or psychological
advice.

It takes a sentence such as "I feel stuck and alone", places it on V1's five dimensions,
and lists the nearest entries in a catalogue of 20 named states.

| Dimension | 0 | 1 |
|---|---|---|
| `v` velocity | stuck | rushing |
| `R` resistance | smooth | blocked |
| `r` resonance | isolated | connected |
| `C` capacity | depleted | full |
| `S` entropy | ordered | chaotic |

## Where the numbers come from

- **Text to vector** (`app.py`): the text is compared with two anchor sentences per dimension
  using the `all-MiniLM-L6-v2` sentence model. `C` is not read from the text; it is
  assumed to be `1 - S/2`.
- **The 20 catalogue vectors and phase labels** (`phenomena.py`): written by hand.
- **Scores** (`engine.py`): `wellbeing = 0.3 r + 0.3 C + 0.2 (1-R) + 0.2 (1-S)` and
  `stability = 0.4 (1-S) + 0.4 C + 0.2 (1-R)`. The weights and phase cutoffs were
  picked by hand.

The anchor method, the main API endpoint and the validator came from code Sina pasted into
the session. Claude wrote the catalogue, the engine and the rest of the API.

## Known disagreement: phases

The phase cutoffs give a different phase from the catalogue label for 5 of 20 entries:
Flow State, Joy, Love, Presence and The Void. No cutoffs can fix all of them, because Inner
Peace and Presence have the same vector and different labels. With no data to say which side is
right, neither was changed. `SynthiumEngine().phase_disagreements()` lists them, and each
analysis shows both the rule's phase and the catalogue's.

## Run it

From the repository root. The core and the examples need only the standard library:

```bash
python -m synthium.legacy.omega_prime.examples.cli_example
python -m synthium.legacy.omega_prime.examples.validation_example   # invented ratings
python -m pytest tests/test_legacy_omega_prime.py
```

The API downloads the sentence model the first time it analyzes a text:

```bash
python -m pip install -r synthium/legacy/omega_prime/requirements.txt
python -m uvicorn synthium.legacy.omega_prime.app:app

curl -X POST http://localhost:8000/analyze -H "Content-Type: application/json" \
  -d '{"description": "I feel stuck and disconnected", "user_id": "me"}'
curl -X POST http://localhost:8000/transform -H "Content-Type: application/json" \
  -d '{"current_description": "I am burned out", "target_state": "peace"}'
curl "http://localhost:8000/phenomena?phase=transcendence"
curl "http://localhost:8000/trends?user_id=me"
```

There is no login, and anyone who can reach the server can read any user's history. Keep it on
your own machine.

## What changed from the original

RESTORED 2026-12-28 from commit `c619b32` on the branch `claude/add-semantic-nlp-WcQQd`, which
keeps the original. No catalogue vector, label, weight or phase cutoff was changed.

- **False claims removed.** The validation example used invented ratings and then printed
  "The framework is empirically grounded." It now says the ratings are invented.
- **The validator's "correlation" was not one.** It could not go below 0.5, so neutral ratings
  passed the vector criterion. It is now a closeness from 0 to 1, and the catalogue must also
  beat a neutral guess. Missing ratings count as not measured, and wellbeing is no longer
  derived from the same vectors it is checked against. The unused "intervention efficacy"
  protocol, which no code ran, was removed.
- **Every result carries `evidence: "UNTESTED"`.**
- **The API takes JSON bodies**, as its README always said; the original returned error 422.
- **The API no longer sends each user's analysis to every WebSocket client** or prints what
  people typed. It also no longer leaks closed connections.
- **Requirements install on current Python**, and the sentence model loads on first use.
- Python cache files removed; imports fit this package.

## License

Same as the rest of the repository's code: PolyForm Strict 1.0.0, see `LICENSE`. The original
README's "public domain" line no longer applies to this version.
