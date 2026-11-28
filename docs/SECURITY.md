# Security and Access Control
## Fintech AI Assistance

### 1. Security Objectives

The project aims to:
- Restrict access to documents according to application roles.
- Prevent users from retrieving information outside their permitted document groups.
- Validate incoming questions.
- Avoid exposing secrets in source code and submission archives.
- Provide read-only enterprise knowledge search through MCP.

### 2. Role-Based Access Control

The prototype recognizes these roles:
- employee
- hr
- it
- admin

Documents carry access-group metadata. Retrieval filters documents before similarity ranking so that unauthorized document chunks are not included in the retrieved result set.

The tested employee scenario demonstrated that IT-only access-management approval details were withheld.

### 3. Input Validation and Guardrails

The guardrails module provides application-level validation and policy checks. The MCP tool validates incoming questions before invoking enterprise knowledge search.

These checks reduce accidental misuse but should not be treated as a complete security boundary.

### 4. MCP Security

The MCP server exposes read-only knowledge search. It does not intentionally expose document modification or deletion tools.

The server uses standard input/output transport and is expected to be launched by an MCP host that maintains the connection.

### 5. Secrets Management

- Store provider credentials in a local `.env` file.
- Never commit `.env` or API keys to Git.
- Use `.env.example` with placeholder values for documentation.
- Rotate any credential that has been accidentally exposed.
- Keep local databases and sensitive source documents out of public archives.

### 6. Important Production Security Limitations

The current role mechanism is suitable for a controlled capstone demonstration, not a production identity system.

In production:
1. Roles must come from a trusted authentication and authorization service.
2. Users must not be allowed to grant themselves elevated roles through command-line arguments or request parameters.
3. Authorization must be enforced on every retrieval and tool invocation.
4. Access decisions should be recorded in audit logs.
5. Sensitive documents and vector-store data should be protected at rest and in transit.
6. MCP clients and servers should authenticate and authorize connections.
7. Prompt injection and malicious document content require additional controls.
8. Rate limits, monitoring, and incident response procedures should be implemented.

### 7. Security Test Evidence

The employee-role restricted-access scenario was executed against LangGraph, CrewAI, and Agno.

All three withheld the IT-only approval details and reported that the available documents did not answer the question.

This demonstrates the tested retrieval restriction. It does not establish that every possible authorization bypass has been eliminated.
