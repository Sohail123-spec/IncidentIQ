import unittest, tempfile, sys, types
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import app
from examples import SCENARIOS, RECURRENCE
from memory import HindsightMemory

class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=patch.object(app,"DB",Path(self.tmp.name)/"test.db")
        self.mode=patch.object(app,"MODE","offline")
        self.db.start(); self.mode.start()
        self.client=TestClient(app.app)
    def tearDown(self):
        self.client.close(); self.mode.stop(); self.db.stop(); self.tmp.cleanup()
    def retain(self, row=SCENARIOS[0]):
        return self.client.post("/api/resolve",json={**row,"confirmed":True})
    def investigate(self,use=True,incident=RECURRENCE):
        return self.client.post("/api/investigate",json={**incident,"use_memory":use})
    def test_before_after_and_persistence(self):
        before=self.investigate().json()
        self.assertEqual(before["evidence"],[])
        self.assertIn("Current root cause is unknown",before["recommendation"])
        r=self.retain()
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["sync"],"offline")
        # A new client simulates reopening the app with the same database.
        with TestClient(app.app) as reopened:
            after=reopened.post("/api/investigate",json={**RECURRENCE,"use_memory":True}).json()
        self.assertEqual(after["evidence"][0]["id"],r.json()["id"])
        self.assertIn("connection leak",after["recommendation"])
        self.assertIn("Do not apply",after["recommendation"])
        self.assertEqual(self.investigate(False).json()["evidence"],[])
    def test_requires_confirmation(self):
        r=self.client.post("/api/resolve",json={**SCENARIOS[0],"confirmed":False})
        self.assertEqual(r.status_code,422)
        self.assertEqual(self.client.get("/api/history").json(),[])
    def test_unrelated_synthetic_event(self):
        self.retain(SCENARIOS[1])
        event={"service":"dns","severity":"P2","title":"NXDOMAIN","symptoms":"Resolver SERVFAIL authoritative nameserver","logs":"DNSSEC signature"}
        self.assertEqual(self.investigate(incident=event).json()["evidence"],[])
    def test_sync_error_explicit_and_retry(self):
        class Broken:
            def retain(self,row): raise RuntimeError("service unavailable")
        with patch.object(app,"adapter",return_value=Broken()):
            r=self.retain().json()
        self.assertEqual(r["sync"],"pending")
        self.assertEqual(self.client.get("/api/status").json()["pending"],1)
        res=self.client.post("/api/history/"+r["id"]+"/retry",json={}).json()
        self.assertEqual(res["sync"],"offline")
    def test_hindsight_failure_not_silently_fallback(self):
        with patch.object(app,"MODE","hindsight"),patch.object(app,"adapter",side_effect=RuntimeError("offline")):
            self.assertEqual(self.investigate().status_code,503)
            self.assertEqual(self.investigate(False).status_code,200)
    def test_sdk_adapter_contract(self):
        calls=[]
        class FakeHindsight:
            def __init__(self,**kw): calls.append(("init",kw))
            def retain(self,**kw): calls.append(("retain",kw))
            def recall(self,**kw):
                calls.append(("recall",kw));return types.SimpleNamespace(results=[types.SimpleNamespace(id="fact",text="INC-DEMO: confirmed cause")])
            def reflect(self,**kw):
                calls.append(("reflect",kw));return types.SimpleNamespace(text="Check the evidence.")
        with patch.dict(sys.modules,{"hindsight_client":types.SimpleNamespace(Hindsight=FakeHindsight)}):
            mem=HindsightMemory("https://example.test","fake-key","test-bank")
            mem.retain({"id":"INC-DEMO",**SCENARIOS[0]})
            evidence=mem.recall("query",[],"payments-api")
            self.assertEqual(mem.reflect("query",evidence),"Check the evidence.")
        self.assertEqual([c[0] for c in calls],["init","retain","recall","reflect"])
        self.assertEqual(calls[1][1]["document_id"],"INC-DEMO")
        self.assertIn("INC-DEMO",calls[3][1]["query"])

if __name__=="__main__": unittest.main()
