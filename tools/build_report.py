#!/usr/bin/env python3
"""Build Initial_Report_TrackA.docx from the IEEE single-column template.

Replaces word/document.xml inside a copy of the template so that every other
part (styles.xml, fonts, settings) is preserved byte-for-byte.
"""
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

REPORT = Path(__file__).resolve().parent.parent / "Report"
TEMPLATE = REPORT / "IEEE Template single column format.docx"
OUT = REPORT / "Initial_Report_TrackA.docx"

# ---------------------------------------------------------------- run helpers

# Run property sets copied verbatim from the template so formatting matches.
RPR_TITLE = '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/>'
RPR_AUTHOR = '<w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/>'
RPR_AFFIL = '<w:color w:val="000000"/>'
RPR_ABS = '<w:b/><w:bCs/><w:i/><w:iCs/><w:color w:val="000000"/><w:sz w:val="18"/><w:szCs w:val="18"/>'
RPR_ABS_U = RPR_ABS + '<w:u w:val="single"/>'
RPR_HEAD = '<w:caps/>'
RPR_REF = '<w:color w:val="000000"/><w:sz w:val="16"/><w:szCs w:val="16"/>'

PPR_TITLE = '<w:spacing w:before="400" w:line="480" w:lineRule="auto"/><w:jc w:val="center"/>'
PPR_CENTER = '<w:spacing w:line="480" w:lineRule="auto"/><w:jc w:val="center"/>'
PPR_JUST = '<w:spacing w:line="480" w:lineRule="auto"/><w:jc w:val="both"/>'
PPR_BLANK = '<w:spacing w:line="480" w:lineRule="auto"/>'
PPR_HEAD = '<w:spacing w:before="200" w:after="200" w:line="480" w:lineRule="auto"/><w:jc w:val="center"/>'
PPR_REF = ('<w:spacing w:after="60" w:line="480" w:lineRule="auto"/>'
           '<w:ind w:left="260" w:hanging="260"/><w:jc w:val="both"/>')


def run(text, rpr):
    return (f'<w:r><w:rPr>{rpr}</w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>')


def para(ppr, runs):
    return f'<w:p><w:pPr>{ppr}</w:pPr>{"".join(runs)}</w:p>'


def simple(ppr, text, rpr):
    return para(ppr, [run(text, rpr)])


blank = lambda: f'<w:p><w:pPr>{PPR_BLANK}</w:pPr></w:p>'

# ---------------------------------------------------------------- content

TITLE = ("Auditing Microsoft 365 Copilot: An Evidence-Based Governance Audit and "
         "ATLAS-Aligned Threat Model of an Enterprise Retrieval-Augmented AI Assistant")

AUTHORS = "Ritwik Reddy Konuganti and Naga Vijay Pavan Singampalli"

AFFIL = [
    "Department of Computer Engineering \u2014 M.S. Artificial Intelligence",
    "San Jos\u00e9 State University, One Washington Square, San Jos\u00e9, CA 95192, USA",
    "ritwikreddy.konuganti@sjsu.edu (SJSU ID 019151535)  \u00b7  "
    "nagavijay.singampalli@sjsu.edu (SJSU ID 019151743)",
]

# Five rubric-aligned components. (label, body) pairs.
ABSTRACT = [
    ("Background and Motivation.",
     " Enterprise retrieval-augmented assistants have moved from pilots into daily "
     "productivity workflows, and Microsoft 365 Copilot is among the most widely deployed. "
     "It grounds a large language model in a tenant\u2019s mail, documents, chats, and calendar "
     "through Microsoft Graph and a semantic index [10]. That grounding is simultaneously the "
     "product\u2019s value and its central security problem: content authored by untrusted third "
     "parties enters the same context window as privileged tenant data and privileged "
     "instructions. Research established in 2023 that LLM-integrated applications are "
     "vulnerable to indirect prompt injection, in which instructions embedded in retrieved "
     "content are interpreted as commands rather than as data [1]. What was demonstrative then "
     "became concrete in 2025, when EchoLeak (CVE-2025-32711) achieved zero-click exfiltration "
     "of tenant data from Microsoft 365 Copilot by way of a single crafted inbound email, "
     "chaining evasion of a cross-prompt-injection classifier, a link-redaction bypass using "
     "reference-style Markdown, and abuse of a proxy permitted by the content security policy "
     "[2], [3]. Standards bodies have since codified the surrounding threat space [4], [5], "
     "[6], and prompt injection is ranked first in the current OWASP catalogue for large "
     "language model applications [6]. The gap this project addresses is that the literature "
     "offers isolated attack demonstrations and abstract taxonomies, yet few end-to-end, "
     "evidence-disciplined audits of a specific deployed system that connect documented "
     "architecture to scored risk and then to controls an enterprise can actually operate."),

    ("Problem Statement and Purpose.",
     " This project asks a single question: using only public documentation and offline "
     "experimentation, how much of the security and governance posture of Microsoft 365 "
     "Copilot can be independently assessed, and precisely where does public evidence run "
     "out? The objectives are to define a defensible system boundary and asset inventory; to "
     "build an evidence inventory that separates verifiable fact from vendor assertion and "
     "from our own hypotheses; to develop two end-to-end attack-path narratives, drawn from "
     "distinct risk classes and mapped to MITRE ATLAS techniques [5]; to populate a risk "
     "register with explicitly anchored likelihood and impact scales; to execute one contained "
     "offline probe; and to propose paired technical and organizational controls with "
     "recomputed residual risk. We will not test the production service. This is therefore not "
     "a penetration test but a reproducible audit methodology intended to transfer to other "
     "enterprise assistants built on the same retrieval-augmented pattern."),

    ("Methods and Approach.",
     " The work proceeds in five phases. Phase one fixes the audit boundary across six "
     "components: data sources comprising Microsoft Graph and the semantic index, the model, "
     "the orchestration layer, the client interface, agents and connectors, and monitoring and "
     "audit logging. It also fixes the adversary assumption to an external actor whose only "
     "capability is placing content where Copilot will later retrieve it, holding no "
     "credentials and no live access. Phase two builds the evidence audit from vendor "
     "architecture and data-handling documentation [10], the data protection addendum, "
     "responsible-artificial-intelligence transparency reporting, the vendor security advisory "
     "[3], and the peer-reviewed disclosure analysis [2]. It produces a source-to-claim "
     "inventory table in which every assertion about an existing control is either tied to a "
     "citation or explicitly labelled a hypothesis, alongside an enumerated list of "
     "documentation gaps and their risk implications. Phase three develops two attack-path "
     "narratives, chosen to represent distinct risk classes rather than variants of one: a "
     "zero-click indirect injection carrying tenant data from inbound mail to Markdown-mediated "
     "egress, following the documented chain of classifier evasion, link-redaction bypass, and "
     "proxy abuse [2], [3]; and an over-permissioned retrieval path in which latent "
     "collaboration-platform misconfiguration becomes practical internal discovery, because the "
     "assistant searches at machine speed across everything a user is nominally entitled to "
     "see. Every step maps to ATLAS techniques [5] and cross-references the NIST adversarial "
     "machine learning taxonomy [4] and the OWASP catalogue [6]. Likelihood is anchored from "
     "one to five, from \u201crequires insider access\u201d to \u201ccommodity capability,\u201d "
     "and impact from negligible to large-scale confidential disclosure or regulatory exposure; "
     "each product is recorded with written rationale rather than as a bare number, yielding a "
     "register of six scored entries that also covers classes carrying no narrative, including "
     "excessive agency in connectors and training-data memorization. Phase four runs a single "
     "fully synthetic offline probe: a local retrieval-augmented testbed measuring injection "
     "success across four payload families, with and without instruction-data partitioning, "
     "reported as attack success rate with bootstrap confidence intervals. The testbed is a "
     "surrogate that characterizes a defense mechanism class rather than the vendor\u2019s "
     "production defenses, a limit the report states explicitly. Phase five pairs technical "
     "controls, namely sensitivity labeling and data-loss prevention, retrieval scoping, output "
     "egress restriction, and agent permission minimization, with governance controls, namely "
     "oversharing remediation, connector vetting, audit-retention policy, and mandated "
     "adversarial testing, each tied to a named telemetry signal and a before-and-after risk "
     "rating."),

    ("Expected Results and Findings.",
     " We expect to show that the documented control set closes the specific EchoLeak instance "
     "while the underlying class, in which untrusted retrieved content shares a context window "
     "with privileged data and instructions, remains structural and is not closable by patching "
     "[2]. The probe is expected to yield non-trivial baseline injection success with material "
     "but incomplete reduction under instruction-data partitioning, supporting a residual-risk "
     "rather than a remediation conclusion. Because detection is assessed qualitatively rather "
     "than probed, we expect to characterize monitoring as bounding exposure rather than "
     "eliminating it: burst-style abuse is plausibly visible in audit telemetry whereas "
     "low-and-slow exfiltration is not, and audit coverage itself depends on licensing tier. We "
     "anticipate that injection-mediated disclosure and over-permissioned retrieval will score "
     "highest, with training-data memorization and model-confidentiality risks [7], [8], [9] "
     "scoring lower for a hosted deployment that does not train on tenant data while remaining "
     "in scope as register entries. We further expect to document concrete evidence gaps, "
     "including undisclosed red-team scope, unstated retention for indexed derivatives, and "
     "incomplete audit coverage of assistant interactions, and to report that CVE-2025-32711 "
     "carries divergent severity scores of 9.3 from the vendor and 7.5 from the national "
     "vulnerability database [3], which is itself a governance finding about reliance on "
     "single-source severity ratings."),

    ("Conclusion and Implications.",
     " The anticipated takeaway is that for enterprise artificial intelligence assistants the "
     "decisive control is architectural scoping of what the assistant may retrieve and where "
     "its output may egress, rather than model-level content filtering, because the injection "
     "channel is a property of retrieval augmentation itself [1], [2]. The contribution is a "
     "transferable audit template comprising boundary definition, evidence discipline, anchored "
     "likelihood-impact scoring, surrogate probing, and paired controls, usable by a security "
     "team that has no vendor access. The work also delineates the limits of external "
     "auditability, which matters as emerging regulatory regimes presume a level of "
     "auditability that current vendor disclosure practice may not yet support [4]."),
]

REFERENCES = [
    "[1] S. Abdelnabi, K. Greshake, S. Mishra, C. Endres, T. Holz, and M. Fritz, \u201cNot what "
    "you\u2019ve signed up for: Compromising real-world LLM-integrated applications with indirect "
    "prompt injection,\u201d in Proc. 16th ACM Workshop on Artificial Intelligence and Security "
    "(AISec \u201923), Copenhagen, Denmark, Nov. 2023, pp. 79\u201390.",

    "[2] P. Reddy and A. S. Gujral, \u201cEchoLeak: The first real-world zero-click prompt "
    "injection exploit in a production LLM system,\u201d Proc. AAAI Symp. Series, vol. 7, no. 1, "
    "pp. 303\u2013311, 2025.",

    "[3] Microsoft Security Response Center, \u201cM365 Copilot information disclosure "
    "vulnerability,\u201d CVE-2025-32711, Jun. 11, 2025. [Online]. Available: "
    "https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-32711",

    "[4] A. Vassilev, A. Oprea, A. Fordyce, H. Anderson, X. Davies, and M. Hamin, "
    "\u201cAdversarial machine learning: A taxonomy and terminology of attacks and "
    "mitigations,\u201d Nat. Inst. Standards Technol., Gaithersburg, MD, USA, NIST AI 100-2e2025, "
    "Mar. 2025.",

    "[5] MITRE, \u201cMITRE ATLAS: Adversarial threat landscape for artificial-intelligence "
    "systems.\u201d [Online]. Available: https://atlas.mitre.org",

    "[6] OWASP GenAI Security Project, \u201cOWASP top 10 for LLM applications 2025,\u201d 2025. "
    "[Online]. Available: https://genai.owasp.org/llm-top-10/",

    "[7] N. Carlini et al., \u201cExtracting training data from large language models,\u201d in "
    "Proc. 30th USENIX Security Symp., Aug. 2021, pp. 2633\u20132650.",

    "[8] R. Shokri, M. Stronati, C. Song, and V. Shmatikov, \u201cMembership inference attacks "
    "against machine learning models,\u201d in Proc. 2017 IEEE Symp. Security and Privacy (SP), "
    "May 2017, pp. 3\u201318.",

    "[9] F. Tram\u00e8r, F. Zhang, A. Juels, M. K. Reiter, and T. Ristenpart, \u201cStealing "
    "machine learning models via prediction APIs,\u201d in Proc. 25th USENIX Security Symp., Aug. "
    "2016, pp. 601\u2013618.",

    "[10] Microsoft, \u201cData, privacy, and security for Microsoft 365 Copilot,\u201d Microsoft "
    "Learn, 2025. [Online]. Available: "
    "https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-privacy",
]

# ---------------------------------------------------------------- assemble

parts = [
    simple(PPR_TITLE, TITLE, RPR_TITLE),
    simple(PPR_CENTER, AUTHORS, RPR_AUTHOR),
]
parts += [simple(PPR_CENTER, line, RPR_AFFIL) for line in AFFIL]
parts += [blank(), blank()]

for i, (label, body) in enumerate(ABSTRACT):
    runs = []
    if i == 0:
        runs.append(run("Abstract", RPR_ABS_U))
        runs.append(run(" \u2014 ", RPR_ABS))
    runs.append(run(label, RPR_ABS_U))
    runs.append(run(body, RPR_ABS))
    parts.append(para(PPR_JUST, runs))

parts += [blank(), blank()]
parts.append(simple(PPR_HEAD, "References", RPR_HEAD))
parts += [simple(PPR_REF, ref, RPR_REF) for ref in REFERENCES]

# ---------------------------------------------------------------- write docx

with zipfile.ZipFile(TEMPLATE) as z:
    original = z.read("word/document.xml").decode("utf-8")

header = original[:original.index("<w:body>") + len("<w:body>")]
sectpr = re.search(r"<w:sectPr\b.*?</w:sectPr>", original, re.S).group(0)
new_xml = header + "".join(parts) + sectpr + "</w:body></w:document>"

with zipfile.ZipFile(TEMPLATE) as zin, zipfile.ZipFile(
    OUT, "w", zipfile.ZIP_DEFLATED
) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/document.xml":
            data = new_xml.encode("utf-8")
        zout.writestr(item, data)

words = sum(len((lbl + body).split()) for lbl, body in ABSTRACT)
print(f"wrote {OUT}")
print(f"abstract words: {words}")
print(f"references: {len(REFERENCES)}")
