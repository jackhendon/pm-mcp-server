import json
from pathlib import Path

_data = None

def load_data() -> dict:
    global _data
    if _data is None:
        fixture = Path(__file__).parent.parent / "data" / "fixture.json"
        _data = json.loads(fixture.read_text())
    return _data
