# PhishGuard design notes

## Approval sequence

```mermaid
sequenceDiagram
    actor A as Analyst
    participant API as FastAPI
    participant G as LangGraph
    participant DB as PostgreSQL
    actor L as SOC lead
    A->>API: POST /actions/{report_id}/propose
    API->>G: Investigate and collect evidence
    G->>DB: Read report, intelligence, campaign and policy
    G->>DB: Store investigation trace
    G-->>API: Recommendations with citations
    API->>DB: Lock report and check pending proposals
    API->>DB: Save new proposals and audit events
    API-->>A: Trace and pending actions
    L->>API: POST /actions/{id}/approve or reject
    API->>API: Require SOC lead role
    API->>DB: Lock action and check pending status
    alt Already reviewed
        API-->>L: HTTP 409
    else Pending
        API->>DB: Record decision, reviewer, time and audit
        opt Approval changes campaign status
            API->>DB: Update campaign and record transition
        end
        API->>DB: Commit review transaction
        API-->>L: Reviewed action and campaign status
    end
```

Review requests from analysts return HTTP 403 before any write. Approval changes simulated state only. A block or purge marks an eligible campaign contained. A notification moves an open campaign to investigating. Closed and contained campaigns retain their state. Rejection leaves the campaign unchanged.

## Core entity relationships

```mermaid
erDiagram
    REPORTED_EMAILS ||--o{ INDICATORS : contains
    REPORTED_EMAILS ||--o| VERDICTS : receives
    REPORTED_EMAILS ||--o{ CAMPAIGN_REPORTS : links
    CAMPAIGNS ||--o{ CAMPAIGN_REPORTS : groups
    REPORTED_EMAILS ||--o{ ACTIONS : prompts
    CAMPAIGNS o|--o{ ACTIONS : contextualizes
    USERS ||--o{ ACTIONS : proposes
    USERS o|--o{ ACTIONS : reviews
    ACTIONS o|--o{ AUDIT_LOG : records
    USERS o|--o{ AUDIT_LOG : generates
```

The diagram covers the investigation workflow. Intel and domain ages provide reference data. Knowledge chunks hold the source text and 384-dimensional vectors. Pipeline runs and data quality results support monitoring. Investigation events in audit_log carry run IDs and tool traces. An investigation may end without any action.

## ADR 01 — Store vectors with operational data

**Status** Accepted. The project needs similarity retrieval across 24 playbook sections and relational access to reports and actions. We chose PostgreSQL with pgvector over a separate vector database. One database simplifies local setup and backups. Retrieval and operational traffic share resources, so a larger corpus would require new performance measurements.

## ADR 02 — Separate tool selection from action policy

**Status** Accepted. A single chat response would make it difficult to reconstruct what evidence informed a suggestion. LangGraph records tool inputs and outputs. Qwen selects among permitted tools and application rules check evidence and citations before proposing actions. This makes decisions reproducible at the cost of maintaining explicit policy rules. A human SOC lead reviews each proposal.

## ADR 03 — Run Ollama on the host

**Status** Accepted. The Windows demonstration machine already has Ollama and both models. Using the host avoids another model download and keeps the application images smaller than bundling the models. The trade-off is a separate prerequisite and a reachable host endpoint. A dedicated model container would improve isolation but require separate model storage and GPU configuration.
