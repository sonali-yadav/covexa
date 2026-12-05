# ADR-001: Architecture and runtime
- Ask (policy Q&A): WORKFLOW. Steps are fixed (route → grounded answer → validate); low error tolerance; easy to audit.
- Servicing: AGENT. The next step depends on the conversation (verify? look up? ask? request a change?).
- Runtime: Claude Agent SDK, self-hosted in the Covexa backend. Policy data and the approval flow stay inside our infrastructure, and hooks give deterministic enforcement. Managed Agents was rejected for now: no long-running jobs, and customer data must stay in our systems.
- Decomposition: orchestrator + `coverage-checker` subagent (read-only tools).