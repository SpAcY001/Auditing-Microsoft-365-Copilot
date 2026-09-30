#!/usr/bin/env python3
"""Build the Track A Initial Report .docx from the IEEE single-column template.

Works by rewriting word/document.xml inside a copy of the template package, so the
template's own styling (US Letter, 1in margins, double-spaced Times New Roman,
9pt bold-italic abstract) is preserved exactly rather than reconstructed.
"""

import re
import shutil
import zipfile
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent
TEMPLATE = REPORT_DIR / "IEEE Template single column format.docx"
OUTPUT = REPORT_DIR / "Initial_Report_TrackA.docx"

TITLE = ("Auditing Microsoft 365 Copilot: An Evidence-Based Governance Audit and "
         "ATLAS-Aligned Threat Model of an Enterprise Retrieval-Augmented AI Assistant")

AUTHORS = ("Ritwik Reddy Konuganti (SJSU ID 019151535) and "
           "Naga Vijay Pavan Singampalli (SJSU ID 019151743)")

AFFILIATIONS = [
    "Department of Computer Engineering, M.S. Artificial Intelligence",
    "San Jos\u00e9 State University, One Washington Square, San Jos\u00e9, CA 95192, USA",
    "ritwikreddy.konuganti@sjsu.edu \u00b7 nagavijay.singampalli@sjsu.edu",
]

SUBTITLE = ("AI Threat Intelligence \u00b7 Track A: Governance Audit and Threat Mapping "
            "\u00b7 Initial Report \u00b7 September 30, 2026")

# Each abstract paragraph is (underlined lead label, body text).
ABSTRACT = [
    ("Abstract \u2014 Background and Motivation.",
     "Enterprise retrieval-augmented assistants have moved from limited pilots into daily "
     "productivity workflows, and Microsoft 365 Copilot is among the most widely deployed "
     "instances of the pattern. It grounds a large language model in a tenant\u2019s mail, "
     "documents, chats, and calendar through Microsoft Graph and a semantic index, so that "
     "answers are drawn from organizational content rather than from the model\u2019s parameters "
     "alone [10]. That grounding is simultaneously the product\u2019s principal value and its "
     "central security problem: content authored by untrusted third parties enters the same "
     "context window as privileged tenant data and privileged system instructions, and the model "
     "has no intrinsic mechanism for telling the two apart. Research established in 2023 that "
     "LLM-integrated applications are vulnerable to indirect prompt injection, in which "
     "instructions embedded in retrieved content are interpreted as commands rather than as data "
     "to be summarized [1]. What was demonstrative then became concrete in 2025, when the "
     "EchoLeak vulnerability (CVE-2025-32711) achieved zero-click exfiltration of tenant data "
     "from Microsoft 365 Copilot through a single crafted inbound email, chaining evasion of a "
     "cross-prompt-injection classifier, a link-redaction bypass using reference-style markup, "
     "and abuse of a proxy endpoint permitted by the content security policy [2], [3]. The "
     "enterprise setting sharpens the problem relative to consumer chatbots, because the "
     "assistant is deliberately granted broad standing access to an organization\u2019s "
     "accumulated internal records, so any successful instruction hijack inherits that access "
     "rather than having to earn it. Standards "
     "bodies have since codified this threat space through the NIST adversarial machine learning "
     "taxonomy [4], the MITRE ATLAS technique matrix [5], and the OWASP application-security "
     "catalogue, which ranks prompt injection as the single highest-priority risk for "
     "language-model applications [6]. The gap this project addresses is that the literature now "
     "offers both isolated attack demonstrations and abstract taxonomies, but very few "
     "end-to-end, evidence-disciplined audits of one specific deployed system that connect its "
     "documented architecture to scored risk and then to controls an enterprise can actually "
     "operate."),

    ("Problem Statement and Purpose.",
     "The project asks a single question: using only publicly available documentation and "
     "offline experimentation, how much of the security and governance posture of Microsoft 365 "
     "Copilot can be independently assessed, and precisely where does public evidence run out? "
     "Our objectives are to define a defensible system boundary and asset inventory; to build an "
     "evidence inventory that separates verifiable fact from vendor assertion and from our own "
     "hypotheses; to develop two end-to-end attack-path narratives, drawn from distinct risk "
     "classes, mapped to MITRE ATLAS techniques [5]; to populate a risk register with explicitly "
     "anchored likelihood and impact scales; to execute one contained offline probe; and to "
     "propose paired technical and organizational controls with recomputed residual risk. We "
     "will not test the production service, interact with real user data, or attempt "
     "exploitation of any live system. Scoping also requires naming who is affected and how. We "
     "treat the harm surface as spanning four dimensions: security, in the form of unauthorized "
     "disclosure of tenant content; privacy, for the individuals whose personal data sits inside "
     "indexed documents; reliability, where confident but unfounded summaries propagate into "
     "downstream decisions; and fairness, where grounding quality varies with how much "
     "organizational signal a given user has accumulated, so that newer employees may receive "
     "systematically weaker retrieval than established ones. The stakeholders correspondingly "
     "include end users, the tenant administrator who owns the configuration, the vendor, and any "
     "person represented in the indexed content without having chosen to be. This is therefore "
     "not a penetration test but a reproducible audit methodology, intended to transfer to other "
     "enterprise assistants built on the same retrieval-augmented pattern."),

    ("Methods and Approach.",
     "We follow a five-phase method. Phase one fixes the audit boundary across six components: "
     "data sources (Microsoft Graph and the semantic index), the model, the orchestration layer, "
     "the client interface, agents and connectors, and monitoring and audit logging. It also "
     "fixes the adversary assumption to an external actor whose only capability is placing "
     "content where Copilot will later retrieve it, holding no credentials and no live access. "
     "Phase two builds the evidence audit from Microsoft Learn architecture and data-handling "
     "documentation [10], the Data Protection Addendum, responsible-AI transparency reporting, "
     "the vendor advisory [3], and the peer-reviewed disclosure analysis [2], producing a "
     "source-to-claim inventory table in which every assertion about an existing control is "
     "either tied to a citation or explicitly labelled a hypothesis, alongside an enumerated "
     "list of documentation gaps and their risk implications. Phase three develops two "
     "end-to-end attack-path narratives, chosen to represent distinct risk classes rather than "
     "variants of one: a zero-click indirect injection carrying tenant data from inbound mail to "
     "markup-mediated egress, following the documented chain of classifier evasion, "
     "link-redaction bypass, and abuse of a permitted proxy [2], [3]; and an over-permissioned "
     "retrieval path in which latent collaboration-platform misconfiguration becomes practical "
     "internal discovery, because the assistant searches at machine speed across everything a "
     "user is nominally entitled to see. Every step maps to ATLAS techniques [5] and "
     "cross-references the NIST adversarial taxonomy [4] and the OWASP catalogue [6]. Likelihood "
     "is anchored one through five, from \u201crequires insider access\u201d to \u201ccommodity "
     "capability,\u201d and impact from negligible to large-scale confidential disclosure or "
     "regulatory exposure; each product is recorded with written rationale rather than as a bare "
     "number, yielding a register of six scored entries that also covers classes carrying no "
     "narrative, including excessive agency in connectors and training-data memorization. Phase "
     "four runs a single fully synthetic offline probe: a local retrieval-augmented testbed "
     "measuring injection success across four payload families, with and without instruction-data "
     "partitioning, reported as attack success rate with bootstrap confidence intervals. The "
     "testbed is a surrogate that characterizes a defense mechanism class rather than "
     "Microsoft\u2019s production defenses, a limit the report states explicitly. Phase five "
     "pairs technical controls (sensitivity labeling and data-loss prevention, retrieval "
     "scoping, output egress restriction, and agent permission minimization) with governance "
     "controls (oversharing remediation, connector vetting, audit-retention policy, and mandated "
     "adversarial testing), each tied to a named telemetry signal and a before-and-after risk "
     "rating. The deliverable artifacts follow directly from these phases: a system dataflow "
     "diagram fixing the boundary, an evidence inventory table, a risk register rendered "
     "additionally as a likelihood-impact heat map, two attack-path narratives with their "
     "technique mappings, and a control-and-assurance table recording each control\u2019s "
     "evidence signal alongside its dependencies, such as the audit-log access required to "
     "observe whether it is working."),

    ("Expected Results and Findings.",
     "We expect to show that Copilot\u2019s documented controls close the specific EchoLeak "
     "instance while the underlying class \u2014 untrusted retrieved content sharing a context "
     "window with privileged data and instructions \u2014 remains structural and is not closable "
     "by patching [2]. The probe is expected to yield non-trivial baseline injection success with "
     "material but incomplete reduction under instruction-data partitioning, which supports a "
     "residual-risk rather than a remediation conclusion. Because detection is assessed "
     "qualitatively rather than probed, we expect to characterize monitoring as bounding exposure "
     "rather than eliminating it: burst-style abuse is plausibly visible in audit telemetry "
     "whereas low-and-slow exfiltration is not, and audit coverage itself depends on licensing "
     "tier. We anticipate that injection-mediated disclosure and over-permissioned retrieval will "
     "score highest, with training-data memorization and model-confidentiality risks [7], [8], "
     "[9] scoring lower for a hosted deployment that does not train on tenant data but remaining "
     "in scope as register entries. We further expect to document concrete evidence gaps, "
     "including undisclosed red-team scope, unstated retention for indexed derivatives, and "
     "incomplete audit coverage of assistant interactions, and to report that CVE-2025-32711 "
     "carries divergent severity scores of 9.3 from the vendor and 7.5 from the national "
     "vulnerability database [3], which is itself a governance finding about reliance on "
     "single-source severity ratings."),

    ("Conclusion and Implications.",
     "The anticipated takeaway is that for enterprise AI assistants the decisive control is "
     "architectural scoping of what the assistant may retrieve and where its output may egress, "
     "rather than model-level content filtering, because the injection channel is a property of "
     "retrieval augmentation itself and not a defect in any one model [1], [2]. If that holds, it "
     "shifts the practical security question away from how well a provider filters adversarial "
     "text and toward how narrowly a deploying organization scopes its own data surface, which is "
     "a control tenants hold rather than one they must wait for. The contribution is a "
     "transferable audit template \u2014 comprising boundary definition, evidence discipline, "
     "anchored likelihood-impact scoring, surrogate probing, and paired technical and "
     "organizational controls \u2014 usable by a security team that has no privileged vendor "
     "access. The work also delineates the limits of external auditability, which matters as "
     "emerging regulatory regimes presume a degree of auditability that current vendor disclosure "
     "practice may not yet support [4]. Between this report and the final submission we will "
     "execute the probe, populate the register to its full scored form, and complete the control "
     "stack, so that the conclusions above can be reported as measured or evidenced results "
     "rather than as expectations. Where evidence remains unavailable we will say so explicitly, "
     "on the principle that what an audit did not test is as material to its credibility as what "
     "it did."),
]

REFERENCES = [
    "[1] S. Abdelnabi, K. Greshake, S. Mishra, C. Endres, T. Holz, and M. Fritz, "
    "\u201cNot what you\u2019ve signed up for: Compromising real-world LLM-integrated "
    "applications with indirect prompt injection,\u201d in Proc. 16th ACM Workshop on Artificial "
    "Intelligence and Security (AISec \u201923), Copenhagen, Denmark, Nov. 2023, pp. 79\u201390.",

    "[2] P. Reddy and A. S. Gujral, \u201cEchoLeak: The first real-world zero-click prompt "
    "injection exploit in a production LLM system,\u201d Proc. AAAI Symposium Series, vol. 7, "
    "no. 1, pp. 303\u2013311, 2025.",

    "[3] Microsoft Security Response Center, \u201cM365 Copilot information disclosure "
    "vulnerability,\u201d CVE-2025-32711, Jun. 11, 2025. [Online]. Available: "
    "https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-32711",

    "[4] A. Vassilev, A. Oprea, A. Fordyce, H. Anderson, X. Davies, and M. Hamin, "
    "\u201cAdversarial machine learning: A taxonomy and terminology of attacks and "
    "mitigations,\u201d National Institute of Standards and Technology, Gaithersburg, MD, USA, "
    "NIST AI 100-2e2025, Mar. 2025.",

    "[5] MITRE, \u201cMITRE ATLAS: Adversarial threat landscape for artificial-intelligence "
    "systems.\u201d [Online]. Available: https://atlas.mitre.org",

    "[6] OWASP GenAI Security Project, \u201cOWASP top 10 for LLM applications 2025,\u201d 2025. "
    "[Online]. Available: https://genai.owasp.org/llm-top-10/",

    "[7] N. Carlini et al., \u201cExtracting training data from large language models,\u201d in "
    "Proc. 30th USENIX Security Symposium, Aug. 2021, pp. 2633\u20132650.",

    "[8] R. Shokri, M. Stronati, C. Song, and V. Shmatikov, \u201cMembership inference attacks "
    "against machine learning models,\u201d in Proc. 2017 IEEE Symposium on Security and Privacy "
    "(SP), San Jose, CA, USA, May 2017, pp. 3\u201318.",

    "[9] F. Tram\u00e8r, F. Zhang, A. Juels, M. K. Reiter, and T. Ristenpart, \u201cStealing "
    "machine learning models via prediction APIs,\u201d in Proc. 25th USENIX Security Symposium, "
    "Austin, TX, USA, Aug. 2016, pp. 601\u2013618.",

    "[10] Microsoft, \u201cData, privacy, and security for Microsoft 365 Copilot,\u201d Microsoft "
    "Learn. [Online]. Available: "
    "https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-privacy",
]


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def run(text, props=""):
    space = ' xml:space="preserve"' if text != text.strip() else ""
    rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
    return f"<w:r>{rpr}<w:t{space}>{esc(text)}</w:t></w:r>"


def para(ppr, runs):
    return f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>"


DOUBLE = '<w:spacing w:line="480" w:lineRule="auto"/>'
ABSTRACT_RPR = '<w:b/><w:bCs/><w:i/><w:iCs/><w:color w:val="000000"/><w:sz w:val="18"/><w:szCs w:val="18"/>'


def build_body():
    parts = []

    # Title: 14pt bold, centered.
    parts.append(para(
        f'<w:spacing w:before="400" w:line="480" w:lineRule="auto"/><w:jc w:val="center"/>',
        run(TITLE, '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/>')))

    # Authors: 12pt, centered.
    parts.append(para(
        f'{DOUBLE}<w:jc w:val="center"/>',
        run(AUTHORS, '<w:color w:val="000000"/><w:sz w:val="24"/><w:szCs w:val="24"/>')))

    # Affiliations: 10pt (template default), centered.
    for line in AFFILIATIONS:
        parts.append(para(f'{DOUBLE}<w:jc w:val="center"/>',
                          run(line, '<w:color w:val="000000"/>')))

    # Course / track / version line: 9pt italic, centered.
    parts.append(para(
        f'{DOUBLE}<w:jc w:val="center"/>',
        run(SUBTITLE, '<w:i/><w:iCs/><w:color w:val="000000"/><w:sz w:val="18"/><w:szCs w:val="18"/>')))

    # Blank spacer, matching the template's gap before the abstract.
    parts.append(para(DOUBLE, ""))

    # Abstract: justified, 9pt bold italic, underlined lead label per paragraph.
    for label, text in ABSTRACT:
        runs = (run(label, ABSTRACT_RPR + '<w:u w:val="single"/>')
                + run(" " + text, ABSTRACT_RPR))
        parts.append(para(f'{DOUBLE}<w:jc w:val="both"/>', runs))

    parts.append(para(DOUBLE, ""))

    # References heading: first-order heading style (centered, all caps).
    parts.append(para(
        '<w:spacing w:before="200" w:after="200" w:line="480" w:lineRule="auto"/><w:jc w:val="center"/>',
        run("References", "<w:caps/>")))

    # Reference entries: 8pt, hanging indent, justified.
    for entry in REFERENCES:
        parts.append(para(
            '<w:spacing w:after="60" w:line="480" w:lineRule="auto"/>'
            '<w:ind w:left="260" w:hanging="260"/><w:jc w:val="both"/>',
            run(entry, '<w:color w:val="000000"/><w:sz w:val="16"/><w:szCs w:val="16"/>')))

    return "".join(parts)


def main():
    original = TEMPLATE.read_bytes()
    with zipfile.ZipFile(TEMPLATE) as zf:
        names = zf.namelist()
        contents = {n: zf.read(n) for n in names}

    doc = contents["word/document.xml"].decode("utf-8")

    # Keep everything outside <w:body>, swap the body contents, preserve the final sectPr
    # so page size and margins are untouched.
    sect = re.search(r"<w:sectPr\b.*?</w:sectPr>", doc, re.S).group(0)
    head, _, tail = doc.partition("<w:body>")
    new_doc = head + "<w:body>" + build_body() + sect + "</w:body></w:document>"
    contents["word/document.xml"] = new_doc.encode("utf-8")

    # Refresh package metadata so the file does not advertise itself as the template.
    core = contents["docProps/core.xml"].decode("utf-8")
    core = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{esc(TITLE)}</dc:title>", core, flags=re.S)
    core = re.sub(r"<dc:creator>.*?</dc:creator>",
                  "<dc:creator>Ritwik Reddy Konuganti; Naga Vijay Pavan Singampalli</dc:creator>",
                  core, flags=re.S)
    core = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>",
                  "<cp:lastModifiedBy>Ritwik Reddy Konuganti</cp:lastModifiedBy>", core, flags=re.S)
    contents["docProps/core.xml"] = core.encode("utf-8")

    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in names:
            zf.writestr(name, contents[name])

    assert TEMPLATE.read_bytes() == original, "template was modified"
    words = sum(len(t.split()) + len(l.split()) for l, t in ABSTRACT)
    print(f"wrote {OUTPUT}")
    print(f"abstract paragraphs: {len(ABSTRACT)}  words: {words}")
    print(f"references: {len(REFERENCES)}")


if __name__ == "__main__":
    main()
