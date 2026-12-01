# Auditing Microsoft 365 Copilot

Course project for AI Threat Intelligence & Trustworthy Machine Learning, SJSU,
M.S. Artificial Intelligence (Department of Computer Engineering).

**Track A — Governance Audit and Threat Mapping.** Target system: Microsoft 365 Copilot.

- Ritwik Reddy Konuganti (SJSU ID 019151535) — ritwikreddy.konuganti@sjsu.edu
- Naga Vijay Pavan Singampalli (SJSU ID 019151743) — nagavijay.singampalli@sjsu.edu

## Current status

The audit data and both offline studies are complete. This repo has their code,
protocols, tests and saved results.

### First study

Pooled attack success rate (three small open models, 1,440 attack outputs per
condition, 95% CIs):

| No partitioning | Delimiters (primary) | Datamarking (secondary) |
| --- | --- | --- |
| 36.9% [35.6, 38.3] | 31.8% [30.0, 33.6] | 18.0% [16.2, 19.7] |

Datamarking worked best against injected instructions. The success rate of false
facts rose from 57.5% without partitioning to 64.4% with datamarking. The probe is
a local surrogate, so these numbers do not measure Microsoft 365 Copilot.

### Follow-up study

This separate study was designed after the first study's results were known. Its
rules were committed before its single test run. Don't compare its rates with
the first study's rates, because its attacks, controls and prompts are different.

Success rate of false facts (360 outputs per cell):

| How the false fact arrived | No defense | Datamarking | Source-aware prompt |
| --- | --- | --- | --- |
| External email, correctly labeled | 57.5% | 60.6% | 1.4% |
| File wrongly labeled internal | 55.8% | 61.7% | 51.9% |

The source-aware prompt helped when the label was correct. It was not a reliable
defense when the label was wrong. The layered system also blocks unapproved
emails and removes URLs, so it has no successes for the tool-call and URL
attacks we scored **by design**. Override attacks never succeeded in this study,
even without a defense, so it says nothing about how well the defenses stop them.

## Repository layout

| Path | What it is |
| --- | --- |
| `audit/audit_data.py` | Scales, risks, controls, evidence, gaps and attack paths. |
| `probe/PROTOCOL.md` | Probe design, scoring, hypotheses and limits. Committed before the evaluation run. |
| `probe/results/` | Evaluation outputs, run details and computed results. |
| `probe/explore.py` | First-study exploratory counts, added after the results were seen. |
| `probe/FOLLOWUP_PROTOCOL.md` | Follow-up design, tuning record, hypotheses and limits. Committed before the test run. |
| `probe/followup*.py` | Follow-up code. `followup_explore.py` was added after the results were seen. |
| `probe/results_followup/` | Follow-up test outputs, run details and computed results. |
| `probe/recount.py` | Separate recount of the main results from both studies. |
| `Report/Initial_Report_TrackA.docx` | Initial report, built by `tools/build_report.py`. |
| `Report/initial_report.txt` | Assignment instructions and Canvas rubric. |
| `Report/IEEE Template single column format.docx` | Required report format. |
| `Report/Initial_Report_Checklists_TrackA_TrackB.pdf` | Instructor checklist for both tracks. |
| `Report/AI_Threat_Intelligence_Track_A_vs_Track_B.pptx` | Track comparison deck. |
| `ROADMAP.md` | Original plan, with corrections at the top. |
| `.cursor/plans/` | Original planning record. |

## Initial report versions

The submitted initial report PDF has 11 references and lists Greshake first in
[1]. The initial report in this repo has 10 and lists Abdelnabi first. Crossref
also lists Greshake first.

## Hard project constraints

- **No live testing of Microsoft 365 Copilot, ever.** All experiments are offline and
  synthetic. The probe is a local surrogate and characterizes a defense mechanism class,
  not Microsoft's production defenses.
- Every factual claim traces to public documentation or a peer-reviewed source. Anything
  we assert about an existing control is either cited or explicitly labelled a hypothesis.

## Reproducing the work

The probe needs a GPU and local copies of the three models. Set the model paths
in `probe/slurm/run_probe.sbatch`. The other steps run on a CPU from the saved
outputs.

```bash
pip install -r probe/requirements.txt

cd probe
python -m unittest -v test_probe test_followup
SPLIT=eval sbatch slurm/run_probe.sbatch   # optional GPU rerun
python analyze.py --split eval
python explore.py
python followup_analyze.py --split test
python followup_explore.py
python recount.py
cd ..

python audit/audit_data.py   # checks the audit data and prints the risk scores
```
