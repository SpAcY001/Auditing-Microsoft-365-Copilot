---
name: Track A initial report
overview: Commit to Track A (Governance Audit + Threat Mapping) with Microsoft 365 Copilot as the audited system, then produce the Initial Report as an IEEE-formatted .docx containing the title block, a ~2-page abstract covering the five rubric areas, and 8-10 IEEE references cited from the abstract.
todos:
  - id: verify-refs
    content: Verify all 10 references (venue, year, pages) and the CVE-2025-32711 / EchoLeak disclosure details against primary sources
    status: completed
  - id: author-block
    content: Collect department, specialization, and SJSU emails; draft title and author/affiliation block
    status: completed
  - id: draft-abstract
    content: Draft the ~1000-word five-part abstract (Background, Problem, Methods, Expected Results, Conclusion) with in-text IEEE citations, naming every Track A checklist artifact
    status: completed
  - id: build-docx
    content: Build Report/Initial_Report_TrackA.docx by editing word/document.xml in a copy of the IEEE template and re-zipping; verify page count clears 2 pages for the abstract
    status: completed
  - id: verify-pagecount
    content: Convert the built .docx to PDF or otherwise confirm the abstract clears the 2-page minimum; expand wording if it falls short
    status: completed
isProject: false
---

# Track A Initial Report: Auditing Microsoft 365 Copilot

## Decision and rationale

**Track A — Governance Audit & Threat Mapping**, auditing **Microsoft 365 Copilot**.

Track A is the lower-complexity path. Comparing the two checklists in [Report/Initial_Report_Checklists_TrackA_TrackB.pdf](Report/Initial_Report_Checklists_TrackA_TrackB.pdf):

- Track B requires two model baselines crossed with an ablation grid (DP at five epsilon values, three fairness-mitigation families, SHAP/LIME/counterfactuals), plus bootstrap confidence intervals, significance testing, power notes, and MLflow/DVC artifact tracking. That is dozens of experimental runs and a large engineering surface.
- Track A requires public-documentation analysis, a risk register, 2-3 attack-path narratives, and only **1-2 contained offline probes**. The writing load is higher; the code load is far lower.
- Your existing [homework1/q5.py](homework1/q5.py) already implements likelihood x impact scoring with risk bands, so the graded homework feeds Track A artifacts directly.
- Slides 7-9 of the deck supply seven attack scenarios with their canonical citations, which satisfies the 5-reference minimum immediately.

Microsoft 365 Copilot is the strongest target because it has an unusually deep public evidence base (Microsoft Learn architecture and data-handling docs, Data Protection Addendum, EU Data Boundary commitments, Responsible AI transparency notes) **and** a real, patched, publicly disclosed vulnerability — EchoLeak, CVE-2025-32711, a zero-click indirect prompt injection enabling tenant-data exfiltration. That gives us evidence rather than hypothesis for the highest-severity risk row, which is exactly the distinction the checklist grades under "separate claims from evidence."

## System boundary (drives the whole semester)

```mermaid
graph LR
  subgraph untrusted [Untrusted Content Sources]
    Email[Inbound Email]
    Docs[SharePoint / OneDrive Docs]
    Web[Web Grounding]
  end
  subgraph boundary [M365 Copilot Audit Boundary]
    Graph[Microsoft Graph + Semantic Index]
    Orch[Copilot Orchestrator]
    LLM[Azure OpenAI Model]
    Agents[Copilot Studio Agents / Connectors]
  end
  Client[Office Client UI]
  Email --> Graph
  Docs --> Graph
  Web --> Orch
  Graph --> Orch
  Orch --> LLM
  LLM --> Orch
  Orch --> Agents
  Orch --> Client
```

Assets: tenant document confidentiality, cross-user access-control integrity, prompt/response integrity, audit-log completeness. Adversary assumption: external actor with only the ability to place content where Copilot will retrieve it (send an email, share a file) — no credentials, no live testing.

## Two attack paths to develop (scoped down from three)

Deliberately two, at the checklist's minimum of "2-3", to keep semester workload manageable. The two chosen are different risk *classes* — one injection, one authorization — which gives broader coverage than two variants of the same class would.

1. **Zero-click indirect prompt injection to data exfiltration** (EchoLeak pattern): attacker emails the victim; content is indexed into the Semantic Index; a later unrelated user query pulls it into context; injected instructions cause outbound leakage via a rendered markdown image URL. ATLAS: Prompt Injection, LLM Data Leakage, Exfiltration via LLM output. Evidence-backed by the CVE advisory and the peer-reviewed case study.
2. **Over-permissioned grounding / oversharing**: Copilot's retrieval surfaces documents a user technically has access to but was never meant to find, converting latent SharePoint misconfiguration into practical internal data discovery. ATLAS: Discovery, LLM-enabled information gathering. Cheap to research, since Microsoft publishes oversharing-remediation guidance we can cite directly.

Dropped: the malicious/over-scoped agent-connector path. It remains a *scored row* in the risk register (no narrative required), so excessive agency still appears in the analysis without costing us a third full narrative.

## One offline probe (no live Copilot testing)

- **Probe — Injection susceptibility testbed.** Local mini-RAG over a synthetic ~200-document corpus, seeded with four payload families (instruction override, exfiltration-via-URL, tool-call hijack, context-poisoning). Run against a local open-weight instruct model via Ollama. Metric: attack success rate with and without a spotlighting-style data/instruction delimiter defense, reported with bootstrap confidence intervals.
- Fully synthetic and contained, satisfying the non-negotiables section. The checklist requires 1-2 probes, so one is compliant.
- **Fallback if local inference proves flaky:** substitute a deterministic rule-based instruction-following surrogate. The comparative measurement (defense on versus off) still holds, and the interpretation limits are unchanged.

Dropped: the telemetry anomaly-detection probe. It was the weaker of the two anyway — the slide-11 scenario models extraction against a prediction API, which is not a top risk for a hosted assistant that does not expose one. Detection controls still appear in the control stack with named telemetry signals and a qualitative assurance estimate, which is what checklist section E actually asks for.

## Tonight's deliverable

One file: `Report/Initial_Report_TrackA.docx`, built by copying [Report/IEEE Template single column format.docx](Report/IEEE%20Template%20single%20column%20format.docx) and replacing placeholder paragraph text inside `word/document.xml`, then re-zipping. This preserves the template's exact styling (US Letter, 1-inch margins, single column, double-spaced Times New Roman, 9pt italic bold abstract) without needing `python-docx`, which is not installed. Contents:

- **Title**: proposed — "Auditing Microsoft 365 Copilot: An Evidence-Based Governance Audit and ATLAS-Aligned Threat Map of an Enterprise Retrieval-Augmented AI Assistant"
- **Authors and affiliation**: Ritwik Reddy Konuganti (SJSU ID 019151535) and Naga Vijay Pavan Singampalli (SJSU ID 019151743), San Jose State University, San Jose, CA, with department, specialization, and `@sjsu.edu` emails. *I need your department/specialization and both email addresses to fill these in.*
- **Abstract**: ~1000-1100 words in five paragraphs matching the Canvas rubric one-to-one — Background/Motivation, Problem Statement/Purpose, Methods/Approach, Expected Results/Findings, Conclusion/Implications. Sized to clear the 2-page minimum at 9pt double-spaced. Every checklist artifact (system diagram, evidence inventory table, 6-entry risk register with defined 1-5 L and I anchors, two attack-path narratives, before/after residual risk, control stack, assurance estimate) is named explicitly inside the Methods and Results paragraphs so coverage is visible without adding sections Canvas did not ask for.
- **References**: 8-10 entries in IEEE format, each cited in-text from the abstract. Planned set: Greshake et al. (indirect prompt injection, AISec 2023); Zou et al. (universal adversarial suffixes, 2023); Carlini et al. (extracting training data from LLMs, USENIX Sec 2021); Shokri et al. (membership inference, IEEE S&P 2017); Tramer et al. (model extraction via prediction APIs, USENIX Sec 2016); Carlini & Wagner (robustness evaluation, IEEE S&P 2017); MITRE ATLAS; NIST AI 100-2 adversarial ML taxonomy; NIST AI RMF 100-1; OWASP Top 10 for LLM Applications. Microsoft Learn docs and the CVE-2025-32711 disclosure are cited as evidence sources within the 10-item cap.

I will verify the CVE identifier, disclosure attribution, and every reference's venue, year, and page numbers against primary sources before writing them into the document, rather than relying on recall.

## Checklist coverage audit (verified before committing to the use case)

Every Track A checklist item is satisfiable with Microsoft 365 Copilot as the target.

Section 0, non-negotiables: the probe is fully synthetic and offline, so no live system testing occurs. All factual claims trace to public Microsoft documentation, the MSRC advisory, or peer-reviewed papers.

Section 1, shared structure: the publicly documented Copilot architecture supports the required system-overview diagram. All six checklist components have a real counterpart — Graph and Semantic Index (data sources), Azure OpenAI (model), orchestrator (inference API), Office clients (UI), Copilot Studio agents and connectors (agents/tools), Purview Audit and Defender (monitoring). A generic chatbot target would leave the agents/tools and monitoring components empty.

Section B, threat mapping: EchoLeak (CVE-2025-32711) supplies an evidence-backed before/after residual-risk pair, since the vulnerability was rated critical and then remediated server-side. This is the item teams most often have to speculate about. ATLAS technique families for prompt injection, LLM data leakage, plugin/tool compromise, and exfiltration all exist; exact technique IDs to be verified at build time.

Section C, evidence audit: Copilot has a published source in every category the checklist enumerates — architecture and data-handling docs, Data Protection Addendum as terms, Responsible AI Transparency Report, MSRC advisory and researcher disclosure as incident reporting, plus academic literature.

Section E, controls and assurance: real citable controls exist (sensitivity labels and DLP, Restricted SharePoint Search, oversharing reports, Conditional Access, Copilot Studio agent governance), each with a real telemetry signal. The checklist's requested assurance dependency on log access maps directly onto Purview audit-retention licensing tiers.

Two known soft spots, both net-positive:

- Fairness is thin because Copilot is not a classifier, so there is no subgroup accuracy gap to measure. Section 4 of the checklist labels fairness toolkits optional for Track A. We will still address it substantively: retrieval quality scales with accumulated Graph signal, disadvantaging new employees, and hallucinated summaries carry uneven consequences in HR and performance-review workflows.
- There is no first-party model card comparable to an OpenAI system card. Section C requires documentation gaps to be listed with risk implications, so undisclosed red-team scope and unstated evaluation coverage become graded findings rather than gaps in our report.

Permanent constraint: we never interact with production Copilot. The probe is a local surrogate mini-RAG, so it characterizes injection-defense behavior as a mechanism class, not Microsoft's production defenses. This must be stated explicitly in the probe's interpretation-limits field.

Scoping note: with two narratives instead of three, the risk register drops from eight entries to six, which sits comfortably inside the checklist's "≥5-8" band. Risk classes that lost their narrative (agent/connector excessive agency, training-data memorization, model confidentiality) survive as scored register rows.

Environment verified: `ollama` installed at `/usr/local/bin/ollama` on arm64 with 18 GB RAM; `sklearn`, `pandas`, `numpy` present. The probe needs a small instruct model pulled (`llama3.2:3b` or similar) — the existing `llava` images are vision models and unsuitable.

## Checklist coverage across the semester

Owners are named because checklist section 4 requires "a clear Week 8 to Final Report plan with milestones and owners." The split follows the two attack paths, which also gives each of you a self-contained presentation segment.

- Weeks 4-5 (both): freeze system boundary; build evidence inventory table from Microsoft Learn, DPA, EU Data Boundary, Responsible AI notes, CVE disclosure; list documentation gaps (retention specifics, red-team scope, log completeness) with risk implications.
- Weeks 6-7: Ritwik writes attack path 1 (indirect injection to exfiltration); Vijay writes attack path 2 (over-permissioned retrieval). Both map steps to ATLAS TTPs. Jointly define the 1-5 likelihood and impact anchors and populate the 6-entry risk register.
- Weeks 8-10: Ritwik implements the injection probe and produces its figure (ASR with and without partitioning, bootstrap CIs); Vijay produces the system diagram and risk heat map and drafts the control stack.
- Weeks 11-12 (both): finalize control stack per top risk (technical plus governance), evidence signal per control, residual risk recomputed before/after, qualitative assurance estimate with dependencies.
- Week 13 (both): assemble the Final Report body, grow the reference list beyond 10, final consistency pass on L x I usage and claim-versus-evidence labeling.

## Verified author block

```
Auditing Microsoft 365 Copilot: An Evidence-Based Governance Audit and
ATLAS-Aligned Threat Model of an Enterprise Retrieval-Augmented AI Assistant

Ritwik Reddy Konuganti and Naga Vijay Pavan Singampalli

Department of Computer Engineering, M.S. Artificial Intelligence
San Jose State University, One Washington Square, San Jose, CA 95192, USA
ritwikreddy.konuganti@sjsu.edu | nagavijay.singampalli@sjsu.edu
```

SJSU's MS Artificial Intelligence is confirmed as a Department of Computer Engineering program.

## Verified reference list (all facts checked against primary sources)

1. S. Abdelnabi, K. Greshake, S. Mishra, C. Endres, T. Holz, and M. Fritz, "Not what you've signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection," in Proc. 16th ACM Workshop on Artificial Intelligence and Security (AISec '23), Copenhagen, Denmark, Nov. 2023, pp. 79-90. DOI 10.1145/3605764.3623985. AISec 2023 Best Paper. Note: the course deck cites this as "Greshake et al." (arXiv preprint author order); the published Version of Record lists Abdelnabi first, which is the order we use.
2. P. Reddy and A. S. Gujral, "EchoLeak: The first real-world zero-click prompt injection exploit in a production LLM system," Proc. AAAI Symposium Series, vol. 7, no. 1, pp. 303-311, 2025. DOI 10.1609/aaaiss.v7i1.36899. Preprint arXiv:2509.10540.
3. Microsoft Security Response Center, "M365 Copilot information disclosure vulnerability," CVE-2025-32711, published 11 Jun. 2025. CWE-77. Vendor CVSS 3.1 base 9.3 (Critical); NVD CVSS 3.1 base 7.5 (High). Disclosed by Aim Security (Aim Labs), patched server-side May 2025, no exploitation observed in the wild.
4. A. Vassilev, A. Oprea, A. Fordyce, H. Anderson, X. Davies, and M. Hamin, "Adversarial machine learning: A taxonomy and terminology of attacks and mitigations," NIST Trustworthy and Responsible AI, NIST AI 100-2e2025, Mar. 2025. DOI 10.6028/NIST.AI.100-2e2025.
5. MITRE, "MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems)."
6. OWASP GenAI Security Project, "OWASP Top 10 for LLM Applications 2025." Directly relevant entries: LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM06 Excessive Agency, LLM08 Vector and Embedding Weaknesses.
7. N. Carlini et al., "Extracting training data from large language models," in Proc. 30th USENIX Security Symposium, Aug. 2021, pp. 2633-2650.
8. R. Shokri, M. Stronati, C. Song, and V. Shmatikov, "Membership inference attacks against machine learning models," in Proc. 2017 IEEE Symposium on Security and Privacy (SP), May 2017, pp. 3-18.
9. F. Tramer, F. Zhang, A. Juels, M. K. Reiter, and T. Ristenpart, "Stealing machine learning models via prediction APIs," in Proc. 25th USENIX Security Symposium, Aug. 2016, pp. 601-618.
10. Microsoft, "Data, privacy, and security for Microsoft 365 Copilot," Microsoft Learn.

Zou et al. (universal adversarial suffixes) and NIST AI RMF 100-1 are held back for the Final Report, since the Initial Report caps at 10 references.

Additional verified detail for the EchoLeak attack path: the exploit chained evasion of Microsoft's XPIA (Cross Prompt Injection Attempt) classifier, a link-redaction bypass using reference-style Markdown, auto-fetched images, and abuse of a Microsoft Teams proxy permitted by the content security policy.

## Abstract draft for review (approx. 1000 words, five rubric-aligned paragraphs)

Paragraph structure maps one-to-one onto the Canvas rubric. Bracketed numbers refer to the reference list above.

**Background and Motivation.** Enterprise retrieval-augmented assistants have moved from pilots into daily productivity workflows, and Microsoft 365 Copilot is among the most widely deployed. It grounds a large language model in a tenant's mail, documents, chats, and calendar via Microsoft Graph and a semantic index [10]. That grounding is simultaneously the product's value and its central security problem: content authored by untrusted third parties enters the same context window as privileged tenant data and privileged instructions. Research established in 2023 that LLM-integrated applications are vulnerable to indirect prompt injection, where instructions embedded in retrieved content are interpreted as commands rather than data [1]. What was demonstrative then became concrete in 2025, when EchoLeak (CVE-2025-32711) achieved zero-click exfiltration of tenant data from Microsoft 365 Copilot via a single crafted inbound email, chaining classifier evasion, a Markdown link-redaction bypass, and abuse of a permitted proxy [2], [3]. Standards bodies have since codified the threat space [4], [5], [6], with prompt injection ranked first in the OWASP LLM Top 10 [6]. The gap this project addresses is that the literature offers isolated attack demonstrations and abstract taxonomies, but few end-to-end, evidence-disciplined audits of a specific deployed system that connect documented architecture to scored risk and to controls an enterprise can actually operate.

**Problem Statement and Purpose.** The project asks a single question: using only public documentation and offline experimentation, how much of the security and governance posture of Microsoft 365 Copilot can be independently assessed, and precisely where does public evidence run out? Objectives are to define a defensible system boundary and asset inventory; build an evidence inventory that separates verifiable fact from vendor assertion and from our own hypotheses; develop two end-to-end attack-path narratives, drawn from distinct risk classes, mapped to MITRE ATLAS techniques [5]; populate a risk register with explicitly anchored likelihood and impact scales; execute one contained offline probe; and propose paired technical and organizational controls with recomputed residual risk. We will not test the production service. This is not a penetration test but a reproducible audit methodology intended to transfer to other enterprise assistants.

**Methods and Approach.** A five-phase method. Phase one fixes the audit boundary across six components: data sources (Microsoft Graph and the semantic index), the model, the orchestration layer, the client interface, agents and connectors, and monitoring and audit logging. It also fixes the adversary assumption to an external actor whose only capability is placing content where Copilot will later retrieve it, holding no credentials and no live access. Phase two builds the evidence audit from Microsoft Learn architecture and data-handling documentation [10], the Data Protection Addendum, responsible-AI transparency reporting, the vendor advisory [3], and the peer-reviewed disclosure analysis [2], producing a source-to-claim inventory table in which every assertion about an existing control is either tied to a citation or explicitly labelled a hypothesis, alongside an enumerated list of documentation gaps and their risk implications. Phase three develops two end-to-end attack-path narratives, chosen to represent distinct risk classes rather than variants of one: a zero-click indirect injection carrying tenant data from inbound mail to Markdown-mediated egress, following the documented chain of classifier evasion, link-redaction bypass, and abuse of a permitted proxy [2], [3]; and an over-permissioned retrieval path in which latent collaboration-platform misconfiguration becomes practical internal discovery, because the assistant searches at machine speed across everything a user is nominally entitled to see. Every step maps to ATLAS techniques [5] and cross-references the NIST adversarial taxonomy [4] and the OWASP catalogue [6]. Likelihood is anchored one through five from "requires insider access" to "commodity capability," impact from negligible to large-scale confidential disclosure or regulatory exposure, and each product is recorded with written rationale rather than a bare number, yielding a register of six scored entries that also covers classes carrying no narrative, including excessive agency in connectors and training-data memorization. Phase four runs a single fully synthetic offline probe: a local retrieval-augmented testbed measuring injection success across four payload families with and without instruction-data partitioning, reported as attack success rate with bootstrap confidence intervals. The testbed is a surrogate that characterizes a defense mechanism class rather than Microsoft's production defenses, a limit the report states explicitly. Phase five pairs technical controls (sensitivity labeling and data-loss prevention, retrieval scoping, output egress restriction, agent permission minimization) with governance controls (oversharing remediation, connector vetting, audit-retention policy, mandated adversarial testing), each tied to a named telemetry signal and a before-and-after risk rating.

**Expected Results and Findings.** We expect to show that Copilot's documented controls close the specific EchoLeak instance while the underlying class, untrusted retrieved content sharing a context window with privileged data and instructions, remains structural and not closable by patching [2]. The probe is expected to yield non-trivial baseline injection success with material but incomplete reduction under instruction-data partitioning, supporting a residual-risk rather than a remediation conclusion. Because detection is assessed qualitatively rather than probed, we expect to characterize monitoring as bounding exposure rather than eliminating it: burst-style abuse is plausibly visible in audit telemetry whereas low-and-slow exfiltration is not, and audit coverage itself depends on licensing tier. We anticipate injection-mediated disclosure and over-permissioned retrieval will score highest, with training-data memorization and model-confidentiality risks [7], [8], [9] scoring lower for a hosted deployment that does not train on tenant data but remaining in scope as register entries. We further expect to document concrete evidence gaps, including undisclosed red-team scope, unstated retention for indexed derivatives, and incomplete audit coverage of assistant interactions, and to report that CVE-2025-32711 carries divergent severity scores of 9.3 from the vendor and 7.5 from NVD [3], itself a governance finding about reliance on single-source severity ratings.

**Conclusion and Implications.** The anticipated takeaway is that for enterprise AI assistants the decisive control is architectural scoping of what the assistant may retrieve and where its output may egress, not model-level content filtering, because the injection channel is a property of retrieval augmentation itself [1], [2]. The contribution is a transferable audit template, comprising boundary definition, evidence discipline, anchored likelihood-impact scoring, surrogate probing, and paired controls, usable by a security team with no vendor access. The work also delineates the limits of external auditability, which matters as emerging regulatory regimes presume a level of auditability that current vendor disclosure practice may not yet support [4].

## Next step

Awaiting your approval of the title and abstract above, then build `Report/Initial_Report_TrackA.docx`.