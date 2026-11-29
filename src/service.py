"""The single entry point the app calls.

Owner: Hanan (AI & Data Analyst) | Branch: ml | Integration: 29 Nov 22:00
TODO
- [ ] Validate inputs (docs/contract.md); raise ValueError with a clear message
- [ ] Train or load the model once, not on every call
- [ ] Combine model.py and scoring.py; return exactly contract.OUTPUT_FIELDS
Done when: the app works with USE_MOCK = False.
"""


def evaluate(inputs: dict) -> dict:
    raise NotImplementedError("TODO (ml): connect model and scoring")
