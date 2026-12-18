"""Reproduce before/after comparison using an isolated offline DB."""
import json,tempfile
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import app
from examples import SCENARIOS,RECURRENCE

with tempfile.TemporaryDirectory() as tmp, patch.object(app,"DB",Path(tmp)/"eval.db"),patch.object(app,"MODE","offline"):
    with TestClient(app.app) as client:
        def investigate(enabled):
            r=client.post("/api/investigate",json={**RECURRENCE,"use_memory":enabled})
            r.raise_for_status();return r.json()
        baseline=investigate(False)
        empty=investigate(True)
        r=client.post("/api/resolve",json={**SCENARIOS[0],"confirmed":True})
        r.raise_for_status()
        retained=r.json()
        after=investigate(True)
        assert not baseline["evidence"] and not empty["evidence"]
        assert after["evidence"][0]["id"]==retained["id"]
        print(json.dumps({"engine":"offline","synthetic":True,"baseline":baseline,"empty_memory":empty,
                          "retained":retained,"after_retention":after},indent=2))
