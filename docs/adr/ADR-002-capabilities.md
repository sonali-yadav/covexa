# ADR-002: Capability mechanisms in Covexa
| Capability | Mechanism | Why (lives where / maintained by / discovered how) |
|---|---|---|
| Policy & claim lookups | MCP server (policy-mcp) | Needed by Covexa, Claude Code and future agents; owned by the policy-data team |
| Endorsement premium calculation | Custom tool | Covexa-only pricing logic; changes with Covexa releases |
| Address-change request (write) | Custom tool + approval | Write action; kept inside Covexa where the approval flow and hooks live |
| Endorsement letter house style | Skill | Procedural know-how, not data access; loads only when drafting letters |
| Regulation lookups on the web | Built-in web search | Generic capability already provided; don't rebuild |