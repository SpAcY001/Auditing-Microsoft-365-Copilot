"""Single source for the audit's scales, risks, evidence and gaps.

tools/build_figures.py and tools/build_final_report.py both read this file, so
a score cannot differ between a table, a figure and the text. Keys in square
brackets, such as [privacy], name entries in REFERENCES in the report builder.

Labels used for claims about the product:
  Fact        independently checkable or peer-reviewed
  Vendor      stated by Microsoft, not independently verified by us
  Inference   our reading of one or more sources, not stated by any of them
  Hypothesis  proposed by us and not established
"""

ACCESSED = "Nov. 29, 2026"

LIKELIHOOD = {
    1: "Requires privileged insider or vendor-internal access",
    2: "Requires specialist skill and sustained access, with no public demonstration on this product",
    3: "Requires a foothold or a specific tenant configuration; a public technique exists",
    4: "External actor with no credentials; a public technique needs adapting",
    5: "Commodity capability: ordinary use or public tooling is enough",
}
IMPACT = {
    1: "Negligible: no confidential data and no lasting effect",
    2: "Limited: minor disruption or low-sensitivity data for one user",
    3: "Moderate: one user's or team's confidential data, or a wrong business decision",
    4: "Major: confidential data across teams, financial loss, or a reportable incident",
    5: "Severe: large-scale confidential or personal data disclosure, or regulatory exposure",
}


def tier(score):
    """Tiers from the course deck."""
    return ("Low" if score <= 5 else "Medium" if score <= 10
            else "High" if score <= 15 else "Critical")


# before / after = (likelihood, impact). "After" assumes the listed controls are
# licensed, configured and operated. It is our judgment, not a measurement.
RISKS = [
    {"id": "R1", "name": "Indirect injection to data disclosure",
     "statement": "Instructions in external content cause the assistant to place tenant data in output that leaves the tenant.",
     "asset": "Tenant document confidentiality",
     "before": (4, 5), "after": (3, 4),
     "why": "EchoLeak showed the full chain on this product with one email and no credentials [echoleak]. It was fixed, and no exploitation in the wild was reported, so a new attack must be adapted (L4). Anything the user can read may be exposed (I5).",
     "why_after": "Blocking external email removes the EchoLeak entry point, but shared files and other sources remain (L3). Labels and DLP reduce the data in reach (I4).",
     "technical": "Block external email as grounding (preview) [dlp]; email injection detection [mdo]; DLP for labeled items [dlp]; ask the vendor to confirm rendering egress limits",
     "governance": "Required adversarial testing; a response plan for injection alerts",
     "signal": "XPIADetected on accessed resources; Defender \"Prompt injection protection\" detections",
     "assurance": "Medium. Preview features and licenses are required, we found no public egress specification, and audit records have been incomplete before [rai]."},
    {"id": "R2", "name": "Over-permissioned retrieval",
     "statement": "The assistant surfaces sensitive content that a user can open but was never meant to find.",
     "asset": "Access-control intent across the tenant",
     "before": (5, 4), "after": (3, 3),
     "why": "An ordinary question is enough when content is overshared (L5). Microsoft says Copilot can surface overshared content to anyone with access [dataprot]. Exposure can cross teams (I4).",
     "why_after": "Access reviews remove known oversharing, but permissions change over time (L3). Labels and DLP limit what can be summarized (I3).",
     "technical": "Restricted access control [dataprot]; Restricted Content Discovery during reviews [rcd]; labels with DLP [dlp]",
     "governance": "Recurring site access reviews with named owners; removal of broad sharing links",
     "signal": "AccessedResources with SensitivityLabelId; data access governance reports",
     "assurance": "Medium to high for reviewed sites, low elsewhere. Depends on label coverage and site owners."},
    {"id": "R3", "name": "Excessive agency in agents and connectors",
     "statement": "Injected content makes an over-permissioned agent read data or take an action the user did not request.",
     "asset": "Integrity of actions and connected data",
     "before": (3, 5), "after": (2, 4),
     "why": "ATLAS documents data exfiltration through a purpose-built Copilot Studio agent [cs0037]. It depends on which agents and tools a tenant enables (L3). Such agents may reach whole data stores (I5).",
     "why_after": "Approved agents with few permissions leave fewer usable paths (L2). Approval steps limit actions but may not limit reads (I4).",
     "technical": "Minimum tool and data permissions; human approval for write actions; block untrusted triggers",
     "governance": "Connector vetting, an agent inventory with owners, and regular recertification",
     "signal": "AgentId, AgentName and AISystemPlugin in audit records [audit]; changes to the agent inventory",
     "assurance": "Medium. Depends on a complete agent inventory and on each connector's own logs."},
    {"id": "R4", "name": "Grounded misinformation",
     "statement": "False retrieved content becomes a trusted-looking answer and leads to a wrong decision.",
     "asset": "Response integrity",
     "before": (4, 4), "after": (3, 3),
     "why": "ATLAS documents a Microsoft 365 Copilot red-team exercise that used an email to plant false banking details [cs0026]. No credentials are needed, but the content must be retrieved (L4). Payment fraud is a direct loss (I4).",
     "why_after": "Blocking external email narrows entry, but false content can come from other sources (L3). Checks outside the assistant limit losses (I3).",
     "technical": "Block external email as grounding (preview) [dlp]; show source and origin in answers",
     "governance": "Out-of-band checks for payments and other high-impact decisions; user training",
     "signal": "External items in AccessedResources; reports of wrong answers; payment-verification exceptions",
     "assurance": "Low to medium. False statements need not look like attacks, so this depends on people checking."},
    {"id": "R5", "name": "Training-data memorization",
     "statement": "A foundation model reveals training data, or an attacker infers that a record was used in training.",
     "asset": "Privacy of people in training data",
     "before": (2, 3), "after": (2, 2),
     "why": "Extraction and membership inference are established for other models [carlini], [shokri]. We found no public demonstration on this product (L2). Microsoft says tenant data does not train foundation models [privacy], so we bound this at I3. Copilot Tuning, which does use tenant data [appcard], needs its own assessment.",
     "why_after": "Tenants cannot change the foundation model's training (L2). Restricting tuning data limits the tenant data exposed (I2).",
     "technical": "Keep Copilot Tuning off, or limit its training data to approved, minimized sets",
     "governance": "A privacy review before tuning; a yearly check of vendor training commitments",
     "signal": "Tuning approvals and data inventories; changes to vendor terms",
     "assurance": "Low for the foundation model, which tenants cannot inspect. Medium for tuning."},
    {"id": "R6", "name": "Model confidentiality",
     "statement": "Repeated queries are used to copy a model's behavior or reveal its hidden configuration.",
     "asset": "Model and system-prompt confidentiality",
     "before": (2, 2), "after": (2, 2),
     "why": "Model extraction is established for prediction APIs that return rich outputs [tramer]. Copying a hosted assistant this way would need sustained access, and we found no public demonstration (L2). The main loss falls on the vendor (I2).",
     "why_after": "Tenants have no direct control over model serving, so the score does not change.",
     "technical": "Vendor-side rate and output limits (not verified by us); tenant access policies",
     "governance": "Acceptable-use terms and an escalation path to the vendor",
     "signal": "Unusual CopilotInteraction volume for one user; JailbreakDetected flags [audit]",
     "assurance": "Low. The main controls belong to the vendor."},
]

# (ID, source key, what it supports, label, where used)
EVIDENCE = [
    ("E1", "privacy", "Graph grounding respects user permissions; tenant data does not train foundation models; XPIA classifiers may not cover every scenario", "Vendor", "III, V, VII"),
    ("E2", "appcard", "Model providers, features, evaluation categories and stated limitations", "Vendor", "III, V"),
    ("E3", "defense", "Protections listed for each stage of prompt processing", "Vendor", "V, VI, VIII"),
    ("E4", "dataprot", "Label and permission behavior; audit records leave out prompt and response text", "Vendor", "V, VI, VIII"),
    ("E5", "audit", "Audit fields, including XPIADetected, JailbreakDetected, AgentId and ModelTransparencyDetails", "Vendor", "V, VIII"),
    ("E6", "retention", "Default audit retention by license and workload", "Vendor", "V, VIII"),
    ("E7", "dlp", "DLP for prompts and labeled items; external email grounding block (preview)", "Vendor", "VI, VIII"),
    ("E8", "rcd", "Restricted Content Discovery is temporary, leaves permissions unchanged and excludes OneDrive", "Vendor", "VI, VIII"),
    ("E9", "mdo", "Scope of prompt injection detection for inbound email", "Vendor", "VI, VIII"),
    ("E10", "subproc", "Anthropic model terms, regional defaults and EU Data Boundary exclusion", "Vendor", "III, V"),
    ("E11", "semidx", "Semantic index storage, update and exclusion behavior", "Vendor", "III, VI"),
    ("E12", "echoleak", "EchoLeak attack steps, bypasses and timeline", "Fact", "II, VI"),
    ("E13", "msrc, nvd", "CVE-2025-32711 description, scores and vectors, read from the NVD record", "Fact", "V"),
    ("E14", "cs0026, cs0037", "Red-team exercises on Microsoft 365 Copilot and a Copilot Studio agent", "Fact", "VI, VII"),
    ("E15", "greshake, carlini, shokri, tramer", "Established attacks on language models and prediction APIs", "Fact", "II, VII"),
    ("E16", "rai", "2026 report: a fixed Copilot audit-logging flaw, the Cowork review, and a design approach that assumes some attacks succeed", "Vendor", "V, VI, VIII"),
    ("E17", "dpa", "The addendum exists on Microsoft's licensing site. Its text could not be retrieved, so no claim rests on its clauses", "Not reviewed", "V"),
]

# (ID, gap, what we checked, risk implication, label)
GAPS = [
    ("G1", "Evaluation results",
     "The application card lists indirect jailbreak among its evaluations, but gives no results, sample sizes or pass thresholds [appcard].",
     "Customers cannot compare releases or check how well the protections work.", "Fact"),
    ("G2", "Red-team scope",
     "The Microsoft Copilot application card mentions red teaming but not its scope, dates, coverage or findings [appcard]. The 2026 report describes testing of Copilot Cowork in words, without rates or sample sizes [rai].",
     "Customers cannot tell which attacks, agents and connectors were tested, or how well the protections did.", "Fact"),
    ("G3", "Classifier coverage",
     "Microsoft says its XPIA classifiers may not be available in every scenario, and the page does not list which ones [privacy].",
     "A tenant may assume protection that a given feature does not have.", "Fact"),
    ("G4", "Rendering and egress limits",
     "The prompt-defense article does not describe Markdown image handling, content security policy or proxy limits [defense]. This does not show that those controls are missing.",
     "Customers cannot verify from this article that the EchoLeak exit route is closed as a class.", "Fact"),
    ("G5", "Audit content and model identity",
     "Audit records leave out prompt and response text [dataprot]. For Microsoft 365 Copilot they give the model provider but not the model name or version [audit].",
     "Investigators need other tools to see the text, and cannot tell from the audit record which model answered.", "Fact"),
    ("G6", "Copilot audit retention",
     "The one-year E5 default names four workloads, and Copilot is not one of them [retention]. Copilot records use the Copilot workload [audit]. We infer a 180-day default for Copilot records, even for E5 users. Custom policies can change this.",
     "Evidence of slow disclosure may expire before an investigation starts.", "Inference"),
    ("G7", "Processing location by model",
     "Anthropic models are excluded from the EU Data Boundary and are off by default in the EU, EFTA and UK. Models labeled \"with Data Retention\" need a separate opt-in and fall outside the Product Terms and DPA [subproc].",
     "A change in model settings can change where data goes and which contract applies.", "Fact"),
    ("G8", "Severity scores",
     "CVE-2025-32711 is scored 9.3 by Microsoft and 7.5 by NVD. The vectors differ on scope (changed or unchanged) and integrity impact (low or none) [nvd].",
     "Triage based on one score can put the same flaw in a different priority group.", "Fact"),
    ("G9", "Customer view of audit completeness",
     "Microsoft reports that Copilot could be used to access files without the access appearing in Unified Audit Logs. Microsoft's internal logs recorded the activity. It says the flaw is fixed and that it found no evidence of customer harm or confirmed exploitation [rai].",
     "A missing record does not prove that no access took place. In this case, the data used to investigate was in Microsoft's logs, not the customer's audit log.", "Vendor"),
]

# (step, what happens, ATLAS technique, NIST AI 100-2 / OWASP, label and sources)
PATH1 = [
    ("1", "The attacker writes an email worded as a normal business request", "AML.T0065 LLM Prompt Crafting; AML.T0068 LLM Prompt Obfuscation", "Indirect prompt injection; LLM01", "Fact [echoleak]"),
    ("2", "The email is delivered and becomes available for retrieval", "AML.T0093 Prompt Infiltration via Public-Facing Application; AML.T0070 RAG Poisoning", "Indirect prompt injection; LLM08", "Fact [echoleak], [cs0026]"),
    ("3", "A later user question retrieves the email next to internal data, and the XPIA classifier does not stop it", "AML.T0051.001 LLM Prompt Injection: Indirect", "Indirect prompt injection; LLM01", "Fact [echoleak]"),
    ("4", "The model places internal data in a reference-style Markdown link or image", "AML.T0057 LLM Data Leakage", "Privacy compromise; LLM02, LLM05", "Fact [echoleak]"),
    ("5", "The client loads the image through an allowed Microsoft proxy, and the data leaves without a click", "AML.T0077 LLM Response Rendering", "Privacy compromise; LLM02, LLM05", "Fact [echoleak]"),
]
PATH2 = [
    ("1", "A sensitive file inherits broad access, or is shared through a broad link", "No direct match (existing condition)", "LLM02", "Vendor [dataprot]"),
    ("2", "Indexing makes the file easier to find without changing who can open it", "No direct match (existing condition)", "LLM08", "Vendor [semidx]"),
    ("3", "A curious insider, or an attacker using a stolen account, asks broad questions", "AML.T0012 Valid Accounts (stolen account only)", "LLM02", "Hypothesis"),
    ("4", "The assistant finds and summarizes content the account can already open", "AML.T0085.000 Data from AI Services: RAG Databases", "Privacy compromise; LLM02", "Vendor [dataprot]"),
    ("5", "The user combines answers from several sites and takes the result elsewhere", "AML.T0036 Data from Information Repositories", "Privacy compromise; LLM02", "Hypothesis"),
]


def check():
    """Fail loudly if the register breaks one of its own rules."""
    assert len(RISKS) == 6
    for r in RISKS:
        for when in ("before", "after"):
            lik, imp = r[when]
            assert lik in LIKELIHOOD and imp in IMPACT, r["id"]
        assert r["after"][0] <= r["before"][0], r["id"]
        assert r["after"][1] <= r["before"][1], r["id"]
        for key in ("statement", "asset", "why", "why_after", "technical",
                    "governance", "signal", "assurance"):
            assert r[key], (r["id"], key)
    labels = {"Fact", "Vendor", "Inference", "Hypothesis"}
    assert all(e[3] in labels | {"Not reviewed"} for e in EVIDENCE)
    assert all(g[4] in labels for g in GAPS)
    assert all(p[4].split()[0] in labels for p in PATH1 + PATH2)


if __name__ == "__main__":
    check()
    for r in RISKS:
        (a, b), (x, y) = r["before"], r["after"]
        print(f"{r['id']} {r['name']:<45} {a}x{b}={a * b:>2} {tier(a * b):<9}"
              f"-> {x}x{y}={x * y:>2} {tier(x * y)}")
