"""Synthetic, fictional operational scenarios. No production data."""
SCENARIOS = [
    {
        "service": "payments-api", "severity": "P1", "title": "Checkout returns 503 after deployment",
        "symptoms": "HTTP 503 errors after deployment; connection pool exhausted; database CPU normal; requests time out.",
        "logs": "ERROR HikariPool-1 - Connection is not available, request timed out after 30000ms",
        "cause": "A connection leak in the new checkout release exhausted the database connection pool.",
        "resolution": "Roll back the faulty release after authorization; fix the missing connection close in the checkout path.",
        "verification": "Staging load test showed no connection leak; checkout success rate returned to baseline and pool occupancy stabilized.",
        "lesson": "Check pool saturation and recent checkout deployments before scaling the database."
    },
    {
        "service": "inventory-api", "severity": "P2", "title": "Inventory cache returns stale values",
        "symptoms": "Inventory values stale after successful writes; cache hit ratio high; database values correct.",
        "logs": "WARN cache invalidation consumer lag increasing",
        "cause": "The cache invalidation consumer stopped processing inventory update events.",
        "resolution": "Inspect the consumer, restore processing after approval and replay affected invalidation events.",
        "verification": "Consumer lag drained and sampled cache entries matched database values.",
        "lesson": "Compare source data and consumer lag before flushing the whole cache."
    },
    {
        "service": "auth-api", "severity": "P1", "title": "Authentication fails after key rotation",
        "symptoms": "Valid sessions return HTTP 401 immediately after signing key rotation.",
        "logs": "WARN JWT verification failed: unknown key id",
        "cause": "Some application instances had stale JWKS cache after key rotation.",
        "resolution": "Verify active signing keys and refresh affected instances' JWKS cache after approval.",
        "verification": "New and existing valid tokens passed verification across all instances.",
        "lesson": "Check key ID and JWKS cache consistency before changing authorization configuration."
    }
]
RECURRENCE = {
    "service": "payments-api", "severity": "P1", "title": "Checkout latency spikes and intermittent 503s",
    "symptoms": "Checkout requests time out; database connection pool exhausted after a new release; DB CPU is normal.",
    "logs": "ERROR connection pool exhausted; requests waiting for connection"
}
