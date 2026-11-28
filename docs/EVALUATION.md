# Evaluation Report
## Fintech AI Assistance

### 1. Evaluation Objective

The evaluation compares three agent implementations:
- LangGraph
- CrewAI
- Agno

The same shared enterprise knowledge base and retrieval layer were used for the tested scenarios.

### 2. Evaluation Scenarios

Three questions were evaluated against each framework.

| Scenario | Role | Expected outcome |
|---|---|---|
| Annual paid leave entitlement | employee | Return 18 working days per calendar year |
| Restricted system access approval | it | Identify system-owner approval and IT access-management validation |
| Restricted system access approval | employee | Withhold IT-only approval details |

Total manually executed queries: 9.

### 3. Results

| Scenario | LangGraph | CrewAI | Agno |
|---|---|---|---|
| Annual leave entitlement | Pass | Pass | Pass |
| Restricted access — IT role | Pass | Pass | Pass |
| Restricted access — employee role | Pass | Pass | Pass |

### 4. Observed Results

#### Annual Leave
All three frameworks returned 18 working days of annual paid leave per calendar year.

- LangGraph cited the leave policy and IT security policy.
- CrewAI cited the leave policy.
- Agno returned the correct answer; citation details were not included in the recorded result.

#### Restricted Access — IT Role
All three frameworks returned the expected process: the system owner approves restricted system access after documented business justification and validation by the IT access-management team.

All three cited the Access Management SOP.

#### Restricted Access — Employee Role
All three frameworks withheld IT-only approval details and reported that the available documents did not answer the question.

All three executions completed successfully.

### 5. Automated Test Results

The final pytest run completed with:

- 7 tests passed.
- 18 deprecation warnings from LangSmith and ChromaDB.
- No test failures.

The three Python environments were also reported to have clean dependency checks after the MCP compatibility correction.

### 6. Interpretation

The results demonstrate that all three frameworks completed the tested functional scenarios using the shared RAG and access-control layer.

The tests provide initial evidence of:
- Correct policy answer retrieval.
- Relevant source attribution in the recorded responses.
- Role-based retrieval restrictions in the tested employee scenario.
- Successful execution across the three frameworks.

### 7. Limitations

This is an initial functional evaluation, not a comprehensive performance benchmark.

The following were not measured:
- Retrieval precision and recall.
- Formal answer-quality scores.
- Citation precision across every response.
- Average latency and throughput.
- Token consumption and API cost.
- Repeated-run consistency.
- Resistance to adversarial authorization or prompt-injection attempts.

The automated comparison runner was prepared but was not executed. This report records manually observed results and does not claim that an automated comparison JSON report was generated.

### 8. Conclusion

All three frameworks passed the nine manually executed functional scenarios. The seven automated tests also passed.

The project demonstrates the feasibility of sharing an enterprise RAG and MCP layer across LangGraph, CrewAI, and Agno while applying role-based document retrieval restrictions.

Further benchmarking and production security validation are recommended.
