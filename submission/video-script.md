# IncidentIQ — 3:30–4:00 screen-recording plan

Record at 1920×1080 or higher with OBS/Loom; use a new Hindsight bank and empty SQLite DB. Verify live mode and smoke-test it on a separate bank first. Don't show keys, private logs, or unverified claims. Narrate in your own voice.

## 0:00–0:25 — Hook and introduction
**Show:** IncidentIQ dashboard, the title and engine mode. Camera optional.

"Hi, I'm [your name]. When a service has another incident, engineers often start from scratch even if someone solved a similar problem before. IncidentIQ is a DevOps investigation assistant that captures verified incident outcomes and uses persistent memory to improve the next investigation. Let me show you an example."

## 0:25–0:55 — Stateless baseline
**Show:** Load sample incident → Baseline only. Then run Investigate with memory against the empty bank.

"Our fictional checkout service is timing out after a release. It has intermittent 503 errors and a saturated connection pool, but database CPU is normal. Without incident memory, the assistant suggests general triage — confirm the scope, check recent changes, inspect logs and dependencies. There's no learned cause yet. The empty bank should give us no relevant historical evidence."

## 0:55–1:45 — Retain verified facts
**Show:** Load historical resolution. Point to cause, applied resolution, verification and lesson. Confirm and press Retain. Open Memory bank; show incident ID and status.

"Now I am recording an earlier resolved incident. The previous release leaked connections, so after an approved rollback and fix, the team verified recovery using a load test and connection pool metrics. Importantly, I am not storing a guess from the assistant. I am storing a human-verified outcome. The application creates a stable incident ID in SQLite and submits the structured postmortem using Hindsight's retain operation."

**Show:** `memory.py`, method `HindsightMemory.retain`. No credentials. If memory indexing is delayed, wait until available; never represent a pending status as success.

## 1:45–2:45 — Recall and reflect
**Show:** Investigate → same incident → Investigate with memory. Expand the actual recalled evidence. Compare both columns. Show `HindsightMemory.recall` and `reflect` in `memory.py`.

"Now the agent receives the same signals, but there is relevant experience in the memory bank. Recall returns the available matching details. Reflection incorporates the current incident and recalled evidence into a prioritized plan. [Describe exactly what the live output says.] A past cause is still a hypothesis today, so the responder must confirm it with telemetry before changing anything. The difference is that a previous team's verification work is now accessible at the point of investigation."

## 2:45–3:20 — Persistence and takeaway
**Show:** Memory bank and saved record; restart the app or refresh and run recall again. Show architecture diagram and GitHub README.

"The core lesson is that learning isn't always retraining a language model. It can be retaining verified experience and recalling it when it matters. The project separates durable postmortems from retrieval, distinguishes offline and live engines, and keeps human approval as the boundary. IncidentIQ helps us investigate with context, rather than blindly repeat yesterday's fix."

## 3:20–3:35 — Close
"Every incident teaches. Every resolution makes the next one faster. Thanks for watching. The source code and technical article are linked in the description."

## Video title ideas
- Teaching a DevOps Agent to Remember Incidents
- Why This Incident Assistant Remembers Yesterday's Fix
- IncidentIQ: From 503 Errors to Recalled Evidence
- How Hindsight Memory Changes Incident Investigation
- A DevOps Agent That Learns From Verified Postmortems

## YouTube description
IncidentIQ demonstrates an incident memory workflow: observe, recall, reflect, verify and retain. This walkthrough compares a general triage plan with a memory-backed investigation in a synthetic checkout incident. Recommendations are advisory, not autonomous changes.

Source: [YOUR_PUBLIC_GITHUB_URL]
Article: [YOUR_PUBLIC_ARTICLE_URL]
Hindsight: https://github.com/vectorize-io/hindsight

## Thumbnail prompt (16:9)
Create a clean, high-contrast 1920×1080 technical YouTube thumbnail for IncidentIQ. Dark navy DevOps dashboard, two contrasting panels labeled "FORGOT THE FIX" and "REMEMBERED THE FIX", a central mint green memory connection motif, one large headline "AI THAT REMEMBERS INCIDENTS". Use only the attached team photo if provided, otherwise no person. Large readable text, simple composition, no fake metrics or logos. 
