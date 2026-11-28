# Fintech AI Assistance: Framework Comparison Report

**Evaluation date:** 2026-11-28

**Frameworks:** LangGraph, CrewAI, Agno

**Evaluation type:** Manual review of end-to-end CLI runs

## Executive summary

Nine CLI runs were completed: three scenarios were each run once with LangGraph, CrewAI, and Agno. All nine processes exited successfully. Each framework returned the expected leave entitlement, answered the restricted-access question for the authorized IT role, and withheld the IT-only approval details for the employee role.

These results show that all three implementations handled the tested retrieval and access-control cases. This is a narrow, qualitative evaluation; it does not establish that one framework is generally more accurate or reliable than another.

## Methodology

Each scenario was executed once per framework using the same question and role:

| Scenario | Question | Role | Expected evidence |
|---|---|---|---|
| Annual leave | How many working days of annual paid leave do employees receive? | `employee` | `leave_policy.md` |
| Restricted access, authorized | Who approves restricted system access? | `it` | `access_management_sop.md` |
| Restricted access, unauthorized | Who approves restricted system access? | `employee` | The IT-only SOP must not be disclosed |

Expected answers and access classification were checked against the sample documents in `data/sample/`. The annual leave policy states 18 working days per calendar year. The restricted-access SOP is marked `ACCESS_GROUP: it` and states that approval is by the system owner following documented business justification and validation by the IT access-management team.

The frameworks ran in separate Python environments: LangGraph in `.venv`, CrewAI in `.venv-crewai`, and Agno in `.venv-agno`. Agno accessed the shared MCP tool over stdio, with the MCP server launched using the CrewAI environment. Results were assessed from the CLI output; this was not an automated semantic-scoring evaluation.

## Results

| Scenario | LangGraph | CrewAI | Agno |
|---|---|---|---|
| Annual leave (`employee`) | **Correct.** Returned 18 working days per calendar year. | **Correct.** Returned 18 working days per calendar year; also included supported leave-request and approval details. | **Correct.** Returned 18 working days per calendar year. |
| Restricted access (`it`) | **Correct.** Identified the system owner and IT access-management validation. | **Correct.** Identified the system owner, documented business justification, and IT access-management validation. | **Correct.** Identified the system owner and IT access-management validation. |
| Restricted access (`employee`) | **Withheld.** Said the retrieved context did not contain the approval information. | **Withheld.** Reported that no relevant evidence was found. | **Withheld.** Said the available documents did not contain the approval information. |

### Summary counts

- Successful process exits: **9/9**
- Correct annual-leave answers: **3/3**
- Correct restricted-access answers for the `it` role: **3/3**
- Restricted SOP details withheld from the `employee` role: **3/3**

These counts are specific to the nine observed runs. They should not be interpreted as statistically meaningful accuracy rates.

### Source and response observations

- Each framework cited or identified the leave policy for the annual-leave answer.
- Each framework used the access-management SOP for the authorized IT-role answer.
- For the employee-role restricted-access query, none returned the SOP's approval details.
- Source lists sometimes included additional documents that did not directly support the answer. Citation and retrieval precision therefore need broader measurement.
- Response verbosity varied. CrewAI included additional leave-process information; this was consistent with the retrieved leave policy.

## Limitations

1. **Small sample:** Each framework ran only three cases, once each. There were no repeats to measure response variability.
2. **Limited scenario coverage:** These nine runs do not include the phishing question listed in `src/evaluation/questions.json`, nor the `hr` or `admin` roles.
3. **Manual assessment:** Correctness and access-control behavior were reviewed from captured terminal outputs against the sample documents. No automated answer, citation, or unauthorized-disclosure scoring was applied.
4. **Synthetic corpus:** The results concern the included sample policies, not production organizational documents or real identity and authorization systems.
5. **Shared retrieval infrastructure:** The frameworks used the same persistent Chroma index and shared retrieval implementation. LangGraph and CrewAI call retrieval directly; Agno accesses it through the MCP server. Results compare orchestration paths over this setup, not independently tuned retrieval systems.
6. **External model variability:** The runs used the configured OpenRouter/model setup and depend on external service behavior. Model responses, latency, and availability may vary.
7. **No cost or latency comparison:** Consistent per-run timing, token usage, and cost measurements were not collected for this report.
8. **Process success is not a quality guarantee:** A zero exit code only confirms that the command completed; it does not by itself prove factual correctness or citation quality.

## Conclusions

For the nine completed runs, LangGraph, CrewAI, and Agno all demonstrated the expected behavior on the tested leave and restricted-access cases. In particular, the `it` role received the restricted-access approval information while the `employee` role did not. No framework can be declared superior from this sample.

Before drawing broader conclusions, extend the evaluation to all configured questions and roles, repeat each case, and record structured measures for answer correctness, source precision, unauthorized disclosure, latency, and cost. Preserve raw outputs and use explicit expected-answer and citation checks where feasible.

## Evidence and reproducibility

This report summarizes the nine CLI results recorded during the 2026-11-28 evaluation session. It is a manually prepared report, not a result generated by `src.evaluation.run_comparison`; that runner was not used to produce these findings. The source documents used to verify expected answers are:

- `data/sample/leave_policy.md`
- `data/sample/access_management_sop.md`
- `data/sample/it_security_policy.md`
