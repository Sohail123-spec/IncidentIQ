"""Opt-in live smoke test. Writes one synthetic record to a dedicated bank."""
import os, time, uuid
from dotenv import load_dotenv
from memory import HindsightMemory
from examples import SCENARIOS, RECURRENCE
load_dotenv()
if os.getenv("INCIDENTIQ_MODE") != "hindsight":
    raise SystemExit("Set INCIDENTIQ_MODE=hindsight in .env before running.")
bank=os.getenv("HINDSIGHT_BANK_ID")
if not bank or bank=="incidentiq-demo":
    raise SystemExit("Choose a unique dedicated HINDSIGHT_BANK_ID before testing.")
mem=HindsightMemory(os.getenv("HINDSIGHT_BASE_URL","http://localhost:8888"),os.getenv("HINDSIGHT_API_KEY",""),bank)
id="INC-SMOKE-"+uuid.uuid4().hex[:8].upper()
print("RETAIN",id)
mem.retain({"id":id,**SCENARIOS[0]})
query=" | ".join(RECURRENCE.values())
for i in range(12):
    evidence=mem.recall(query,[],RECURRENCE["service"])
    if any(id in m["text"] or "connection leak" in m["text"].lower() for m in evidence): break
    time.sleep(5)
else:
    raise SystemExit("Expected memory not visible yet; inspect bank and indexing status.")
print("RECALL:",len(evidence),"facts")
for m in evidence: print(m["id"],m["text"])
answer=mem.reflect(query,evidence)
if not answer: raise SystemExit("Reflect returned no answer")
print("REFLECT:",answer)
