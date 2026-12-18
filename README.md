# IncidentIQ — The Self-Learning DevOps Intelligence Agent

> Every incident teaches. Every resolution makes the next one faster.

IncidentIQ assists a human DevOps responder in investigating recurring incidents. It captures observed symptoms, compares baseline triage against remembered postmortems, and retains a verified resolution as evidence for future investigations. The learning mechanism is persistent memory, not model-weight training.

![IncidentIQ architecture](docs/architecture.png)

## Current status

- **Offline mode is implemented and tested:** SQLite persistence, lexical similarity, deterministic recommendation templates, verified retention, baseline comparison, explicit failed-sync retry.
- **Hindsight mode is implemented using the official Python SDK:** `retain`, `recall`, and `reflect`. Requires a reachable Hindsight server and credentials where required. Live integration was not exercised in the build environment; run the live smoke test below before making any claim about real Hindsight output.
- Examples are fictional; no production logs or measured incident recovery gains are included.
- No external account, API key, production infrastructure, or autonomous execution is bundled.

## Quick start (Windows PowerShell)

```powershell
cd IncidentIQ
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open **http://127.0.0.1:8000**. If script execution is restricted, use `\.venv\Scripts\python.exe` directly rather than changing system security settings. Python 3.11+ recommended.

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

## Demonstrate the learning loop

1. Investigate → **Load sample incident**. Run **Baseline only**.
2. Run **Investigate with memory** on an empty database: no memory means no historical recommendation.
3. Select **Load historical resolution**. Review the fictional, verified payments incident. Check the confirmation and retain it.
4. Investigate → use the same recurring incident and click **Investigate with memory**. Inspect the historical lead, prior verification and recalled evidence.
5. Open Memory bank, expand the saved record, then restart the app and repeat recall. Data persists on disk.

The scenario concerns HTTP 503 and connection-pool exhaustion. Baseline asks the responder to investigate recent changes and dependencies. Once a verified earlier incident exists, offline recall identifies an earlier connection leak and suggests checking pool saturation and checkout deployments. The suggestion remains a hypothesis, not a diagnosis.

## Connect real Hindsight memory (required for final live demonstration)

Create or obtain a Hindsight API endpoint and key using the official [Hindsight documentation](https://hindsight.vectorize.io/). You can run a self-hosted server or use an authorized managed deployment. Set values in your local `.env`, never GitHub:

```dotenv
INCIDENTIQ_MODE=hindsight
HINDSIGHT_BASE_URL=https://api.hindsight.vectorize.io
HINDSIGHT_API_KEY=YOUR_PRIVATE_KEY
HINDSIGHT_BANK_ID=incidentiq-your-team-unique-demo
INCIDENTIQ_DB=data/hindsight-demo.db
```

Use the correct base URL provided by your account. Create the dedicated memory bank in Hindsight if your deployment requires explicit creation. Do not share a bank with production data. Use a fresh database when switching banks. To start a local self-hosted Hindsight server, follow the current [server installation instructions](https://hindsight.vectorize.io/) and configure its supported LLM provider and persistent data volume. Use that server's base URL instead of the managed endpoint.

```bash
python live_smoke.py
python app.py
```

The smoke test writes one synthetic incident, calls recall repeatedly for up to approximately one minute, and calls reflect once the expected fact is visible. It requires a unique bank. For the actual before/after recording, choose a *different fresh bank and fresh SQLite DB* so the prior smoke test cannot contaminate the empty-memory baseline. Indexing delay depends on the deployment. Never claim a result until the evidence panel displays actual recalled facts. An SDK failure returns a visible error; offline mode is never silently substituted.

### API

Interactive API docs: http://127.0.0.1:8000/docs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/status | Current mode and locally recorded status |
| GET | /api/examples | Fictional sample incidents |
| POST | /api/investigate | Baseline or memory-backed investigation |
| POST | /api/resolve | Verify and retain resolved incident |
| GET | /api/history | Stored postmortems and status |
| POST | /api/history/{id}/retry | Retry or migrate a retain |

### Tests

```bash
python -m unittest discover -s tests -v
node --check static/app.js
```

The unit/integration tests use FastAPI TestClient and a disposable SQLite database; the SDK contract test uses an explicit fake SDK only. In a separate terminal with an empty offline test database, run optional browser smoke tests:

```bash
pip install playwright
python -m playwright install chromium
python tests/ui_smoke.py
```

The browser script generates screenshots in `docs/screenshots`. Run it against an isolated app at port 8000, not against existing records. In this build environment the browser executable was unavailable, so browser screenshots were not captured. The script and screenshot capture guide are included.

### Security and limitations

- Designed for localhost and a trusted operator, not a public multi-tenant service; add authentication, authorization, rate limits, tenant isolation, transport security, data retention/deletion, and secret redaction before public deployment.
- Retain only sanitized, verified postmortems. Never submit real credentials or private customer data to external memory providers.
- Agent does not execute commands, change systems, roll back services or confirm current causes. The responder decides and verifies.
- Hindsight can return irrelevant/stale facts; a dedicated bank, human review and explicit verification are essential.
- Local memory uses lexical similarity, not a semantic model; it may miss paraphrases.
- Reflect can generate incorrect recommendations; prompts are guardrails, not guarantees.
- No measured MTTR improvement or actual production incident evaluation. Future evaluation: compare time to useful hypothesis, evidence precision, false matches and responder judgment across a held-out incident dataset.

## Repository layout

```
app.py               FastAPI routes, SQLite ledger and orchestration
memory.py            Offline and Hindsight memory adapters
examples.py          Fictional demo data
live_smoke.py        Opt-in real Hindsight retain/recall/reflect
static/              Dashboard HTML, CSS and JS
tests/               API and browser smoke tests
docs/                Architecture and verification materials
submission/          Article, social post, video script, Reddit and checklist
```

## References

- [Hindsight GitHub](https://github.com/vectorize-io/hindsight)
- [Hindsight documentation](https://hindsight.vectorize.io/)
- [Vectorize agent memory](https://vectorize.io/what-is-agent-memory)

Run python evaluate.py for a reproducible offline before/after experiment; inspect docs/offline-evaluation.json for the actual output.
