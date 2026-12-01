# Semester Roadmap — Track A Audit of Microsoft 365 Copilot

Working document. Not part of any graded submission. Tracks how each Track A
checklist item gets satisfied between now and the Final Report.

## Corrections to the original plan

The rest of this file is the original plan. These points have changed:

- **Application card:** Microsoft now publishes one. The documentation gap is that
  it gives no evaluation results, sample sizes, pass thresholds or red-team scope.
- **Models:** Copilot now lists Anthropic and OpenAI models as well as Azure
  OpenAI. Anthropic models are outside the EU Data Boundary.
- **Adversary:** path 2 needs a curious insider or a stolen account. The outside
  attacker described below applies to path 1.
- **Probe:** it ran on a university H100 GPU with Transformers instead of Ollama.
  It used Qwen2.5-7B, Phi-4-mini and Granite-3.3-8B, and added datamarking as a
  second defense.
- **Follow-up study:** a second study, not in the original plan, tested a
  source-aware prompt, rules outside the model, and wrongly labeled files.
- **Risk register:** it still has six entries. Grounded misinformation is now one
  of them.

## Track decision

**Track A — Governance Audit and Threat Mapping.** Target system: **Microsoft 365 Copilot.**

Track A was chosen over Track B because the engineering load is far lower. Track B
would require two model baselines crossed with an ablation grid (differential privacy
at five epsilon values, three fairness-mitigation families, SHAP/LIME/counterfactuals),
plus bootstrap confidence intervals, significance testing, power notes, and experiment
tracking — dozens of runs. Track A needs public-documentation analysis, a risk register,
two attack-path narratives, and one contained offline probe.

Microsoft 365 Copilot was chosen because it is the rare target that has both a deep
public evidence base and a real, patched, publicly disclosed vulnerability
(EchoLeak, CVE-2025-32711). It also populates all six components the checklist asks
for; a plain chatbot would leave the agents/tools and monitoring components empty.

## System boundary

| Component | Microsoft 365 Copilot counterpart |
| --- | --- |
| Data sources | Microsoft Graph, semantic index (mail, files, chats, calendar) |
| Model | Hosted Azure OpenAI model |
| Inference API | Copilot orchestrator |
| UI | Office client applications |
| Agents / tools | Copilot Studio agents, third-party connectors |
| Monitoring | Purview audit logging, Defender alerting |

Adversary assumption: external actor whose only capability is placing content where
Copilot will later retrieve it (sending an email, sharing a file). No credentials,
no live access.

Assets: tenant document confidentiality, cross-user access-control integrity,
prompt/response integrity, audit-log completeness.

## Two attack paths

1. **Zero-click indirect prompt injection to data exfiltration.** Attacker emails the
   victim; content is indexed; a later unrelated query pulls it into context; injected
   instructions cause outbound leakage via a rendered Markdown image URL. Evidence-backed
   by the vendor advisory and a peer-reviewed case study.
2. **Over-permissioned grounding / oversharing.** Retrieval surfaces documents a user is
   nominally entitled to see but was never meant to find, converting latent
   collaboration-platform misconfiguration into practical internal discovery.

Deliberately two (the checklist allows two to three) and deliberately from different
risk classes — one injection, one authorization — for broader coverage than two
variants of one class.

**Not** written as a narrative: the malicious/over-scoped agent-connector path. It
survives as a scored row in the risk register, so excessive agency still appears in
the analysis without costing a third narrative.

## One offline probe

**Injection susceptibility testbed.** Local mini-RAG over a synthetic ~200-document
corpus seeded with four payload families (instruction override, exfiltration-via-URL,
tool-call hijack, context poisoning), run against a small local open-weight instruct
model via Ollama. Metric: attack success rate with and without a spotlighting-style
instruction/data delimiter defense, reported with bootstrap confidence intervals.

Fallback if local inference proves flaky: a deterministic rule-based
instruction-following surrogate. The comparative measurement still holds.

**Hard constraint: we never interact with production Copilot.** The testbed is a
surrogate and characterizes a defense *mechanism class*, not Microsoft's production
defenses. This limitation must be stated explicitly wherever probe results appear.

**Not** run: the telemetry anomaly-detection probe. It modeled extraction against a
prediction API, which a hosted assistant does not expose, so it was the weaker fit.
Detection still appears in the control stack with named telemetry signals and a
qualitative assurance estimate.

## Week-by-week plan with owners

The checklist requires milestones *and owners*. The split follows the two attack paths,
which also gives each of us a self-contained presentation segment.

| Weeks | Owner | Work |
| --- | --- | --- |
| 4–5 | Both | Freeze system boundary. Build evidence inventory table from Microsoft Learn, the data protection addendum, EU Data Boundary commitments, responsible-AI transparency reporting, and the CVE disclosure. List documentation gaps with risk implications. |
| 6–7 | Ritwik | Attack path 1 (indirect injection to exfiltration) with ATLAS TTP mapping. |
| 6–7 | Pavan | Attack path 2 (over-permissioned retrieval) with ATLAS TTP mapping. |
| 6–7 | Both | Define the 1–5 likelihood and impact anchors; populate the six-entry risk register. |
| 8–10 | Ritwik | Implement the injection probe; produce its figure (ASR with/without partitioning, bootstrap CIs). |
| 8–10 | Pavan | System diagram, risk heat map, first draft of the control stack. |
| 11–12 | Both | Finalize control stack (technical + governance), evidence signal per control, residual risk recomputed before/after, qualitative assurance estimate with dependencies. |
| 13 | Both | Assemble Final Report body, grow the reference list past 10, consistency pass on L×I usage and claim-versus-evidence labeling. |

## Checklist coverage notes

Two soft spots, both of which work in our favor:

- **Fairness is thin.** Copilot is not a classifier, so there is no subgroup accuracy gap
  to measure. Section 4 of the checklist labels fairness toolkits optional for Track A.
  We address it substantively anyway: retrieval quality scales with accumulated Graph
  signal, disadvantaging new employees relative to tenured ones, and hallucinated
  summaries carry uneven consequences in HR and performance-review workflows.
- **No first-party model card.** Microsoft publishes transparency notes and a responsible-AI
  report but not a GPT-style system card with red-team methodology and evaluation results.
  Section C requires documentation gaps to be listed with risk implications, so undisclosed
  red-team scope and unstated evaluation coverage become graded findings rather than holes.

Risk register sits at six entries, comfortably inside the checklist's "at least five to
eight" band. Classes that carry no narrative (connector excessive agency, training-data
memorization, model confidentiality) survive as scored rows.

## Environment

Verified on the development machine: `ollama` at `/usr/local/bin/ollama`, arm64, 18 GB RAM;
`scikit-learn`, `pandas`, `numpy` present. The probe needs a small instruct model pulled
(`llama3.2:3b` or similar) — the `llava` images already present are vision models and
unsuitable for injection testing.
