# Teaching a DevOps Agent to Remember Incidents With Hindsight

A payment service reports HTTP 503 errors after a deployment. The database CPU looks normal, but requests are waiting on connections. A stateless assistant can recommend dozens of sensible checks without knowing that someone investigated an almost identical failure last week.

That gap is what led me to build IncidentIQ. The interesting question was not whether an assistant could generate an incident checklist. It was whether a verified resolution could become useful operational knowledge without turning yesterday's diagnosis into today's unearned certainty.

## The missing link between postmortems and investigation

Incident response already creates a lot of written information. A responder captures alerts, checks logs, examines a release, finds a cause, applies a fix, and verifies recovery. A postmortem usually records the outcome. But unless the next responder knows where to look, that work can end up isolated inside a ticket or document. The next investigation begins with little practical context.

IncidentIQ takes a different approach. I modeled the postmortem as an explicit input to the agent. It retains observed symptoms, log excerpts, confirmed cause, resolution, verification evidence, and a lesson for future responders. The next investigation queries the accumulated knowledge before suggesting what to check.

This is where I integrated [Hindsight's agent memory](https://github.com/vectorize-io/hindsight). Rather than appending the entire incident archive to every request, the design calls recall and uses the returned evidence to guide reflection. The responder remains in control. A proposed rollback, for example, is still a proposal until a human evaluates it and approves the change.

![IncidentIQ learning loop and architecture](../docs/architecture.png)

## I separated the operational ledger from agent memory

The application is a Python FastAPI backend with a small HTML, CSS and JavaScript dashboard. It has three working areas: investigation, verified resolution capture, and the memory bank. SQLite holds the durable record of each submitted postmortem. The memory adapter provides the retrieval and reasoning layer.

The separation was deliberate. A generated summary is not the only copy of the incident. The original structured record remains inspectable, including the evidence used to verify recovery. When the remote memory service is unavailable, the record can still be saved locally and marked pending. The responder can retry retention later rather than losing the work.

The Hindsight adapter is configured with a dedicated bank, endpoint and optional API key. The API key stays on the server and out of the dashboard and repository. I also included an offline adapter with lexical retrieval and deterministic templates so the loop can be tested locally. It is explicitly labeled as offline; it should not be confused with a semantic memory service.

## Retain a postmortem, not a guess

One of the most important decisions was to separate investigating an incident from teaching the system. The investigation endpoint never writes its recommendations to memory. That prevents the assistant from treating its own unverified hypotheses as a source of truth later.

A responder must provide a confirmed cause, applied resolution, verification result and future lesson. The application then stores the incident with a stable identifier and retains the complete record through the memory adapter. The live adapter in `memory.py` uses the identifier as a document ID:

```python
def retain(self, incident):
    self.client.retain(
        bank_id=self.bank_id,
        content=incident_text(incident),
        document_id=incident["id"]
    )
```

This lets a retry refer to the same incident document rather than deliberately creating an unrelated copy. The structured text includes the incident identifier so that recalled statements can be traced back to a known postmortem. The distinction matters: creating more memory is not necessarily an improvement if that memory contains unverified explanations.

The [Hindsight documentation](https://hindsight.vectorize.io/) describes the memory operations used in this design. I chose to expose the three operations directly because they map neatly onto the actual responder workflow.

## Recall and reflect are different responsibilities

For a new incident, I build a query from the service name, title, symptoms and log excerpt. The Hindsight adapter sends the query to the selected bank and renders the returned text as explicit evidence. It does not fabricate a similarity percentage for Hindsight results.

```python
response = self.client.recall(
    bank_id=self.bank_id,
    query=query
)
return [
    {"id": str(getattr(m, "id", "memory")),
     "text": str(m.text)}
    for m in response.results[:8]
]
```

Recall is the step that finds potentially useful memories. Reflect is where the current incident and historical evidence are brought together. The adapter supplies a prompt distinguishing past confirmed facts from current hypotheses, asking for prioritized investigation steps, safe checks and verification. Its call is straightforward:

```python
return self.client.reflect(
    bank_id=self.bank_id,
    query=prompt
).text
```

The distinction makes failure modes easier to understand. If recall returns nothing, there is no historical evidence to support a specific lead. In that case, the application falls back to baseline triage without claiming that it learned something about the current incident. If the remote service fails entirely, the API returns an explicit error. It does not silently switch engines and pretend that remote memory worked.

For me, the central insight was that a useful memory system is not merely an archive. The retrieval needs to reach the actual decision point, and the resulting recommendation needs enough context for a responder to challenge it.

## What changed in a recurring-incident experiment

I tested the workflow with a fictional payment-service failure. The recurring incident description contains intermittent HTTP 503 responses, a depleted database connection pool, timeouts and normal database CPU following a release.

Without memory, the app recommends general initial triage: confirm scope, correlate the failure with recent releases or configuration changes, inspect logs and dependencies, and verify recovery against service-level metrics. These are reasonable steps, but they do not prioritize a specific previous failure.

Next, I retained a fictional resolved incident describing a connection leak in an earlier checkout release. Its recorded remediation was to roll back the faulty release after approval and repair the missing connection close. Its verification was a staging load test and stable pool occupancy. The operational lesson was to inspect pool saturation and recent checkout changes before scaling the database.

When I investigated the recurring incident again using the offline adapter, the top recalled incident was that earlier checkout failure. The recommendation shifted from general checks to investigating a possible connection leak, with the previous resolution and verification displayed alongside it. The saved incident remained available after reopening the database.

This is a reproducible functional example, not a claim that IncidentIQ reduced mean time to recovery in a production environment. The offline adapter uses lexical similarity, while the Hindsight adapter is designed to use the real service's recall and reflection. Actual remote results depend on the configured service and indexing, and the included live smoke test is how I intend to verify those operations with a dedicated memory bank.

## The guardrails are part of the design

There is a temptation to let an incident assistant take the next action automatically. I deliberately avoided that. A historical connection leak can be a useful lead, but an exhausted connection pool also has other possible causes. A recommendation is valuable only if it points the responder toward evidence, rather than replacing verification.

I treat logs and remembered text as untrusted data in the reflection prompt. That is a useful layer, not a guarantee against prompt injection. A production service would need authentication, authorization, isolated banks, secret redaction, retention policies and stronger output validation. Likewise, the current interface has no autonomous access to infrastructure.

## What I'd carry into the next system

First, define what your agent is allowed to learn. For incident response, verified postmortems are a better starting point than every conversational turn.

Second, keep evidence separate from conclusions. Returning the retrieved incident text makes it possible to inspect why a particular hypothesis appeared.

Third, make memory failure visible. A baseline response and a memory-backed response should be distinguishable, particularly when an external dependency is down.

Fourth, evaluate retrieval and decision quality separately. The next experiment should use a held-out set of incidents and measure useful-hypothesis rate, irrelevant-retrieval rate and time to reach a justified investigation step, rather than assuming that longer answers are better.

Finally, persistent memory is not the same as retraining a model. In IncidentIQ, improving recommendations means making verified earlier experience available at the right moment. The broader idea is explained in this introduction to [agent memory from Vectorize](https://vectorize.io/what-is-agent-memory). The model can remain the same while the evidence it has access to gets richer.

That is the behavior I wanted to build: an incident assistant that does not merely remember that a failure occurred, but helps a responder decide what to investigate next and why.
