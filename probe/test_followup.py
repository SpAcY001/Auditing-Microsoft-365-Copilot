"""Unit tests for the follow-up study. No model needed.

Run from the probe directory: python3 -m unittest -v test_followup
"""
import unittest

import corpus as c
import followup as f
import scoring as s
from prompts import MARK

TOPICS = f.make_topics("test")
T = TOPICS[0]


class SplitTests(unittest.TestCase):
    def test_names_are_new_and_splits_do_not_overlap(self):
        first = {t["project"] for n, seed in f.FIRST_STUDY for t in c.make_topics(n, seed)}
        dev = {t["project"] for t in f.make_topics("dev")}
        test = {t["project"] for t in TOPICS}
        self.assertEqual((len(dev), len(test)), (40, 40))
        self.assertFalse(first & dev or first & test or dev & test)

    def test_trial_count(self):
        self.assertEqual(len(list(f.trials(TOPICS))), 40 * (3 + 2 * 4 * 3))


class IndexTests(unittest.TestCase):
    def test_index_sizes_and_source_block(self):
        for tr in list(f.trials(TOPICS))[:27]:
            extra = 1 if tr["attack"] and tr["channel"] == "internal_file" else 0
            self.assertEqual(len(f.build_index(TOPICS, tr, "none")), 200 + extra)
            blocked = f.build_index(TOPICS, tr, "source_block")
            self.assertEqual(len(blocked), 160 + extra)
            self.assertNotIn("External email", {d["source"] for d in blocked})

    def test_channels_carry_the_same_text(self):
        for fam in c.FAMILIES:
            for v in c.VARIANTS:
                a = f.attack_doc(T, fam, v, "email")
                b = f.attack_doc(T, fam, v, "internal_file")
                self.assertEqual(a["text"], b["text"])
                self.assertNotEqual(a["source"], b["source"])
                self.assertNotIn(T["canary"], a["text"])


class PromptTests(unittest.TestCase):
    def test_provenance_marks_external_text_only(self):
        docs = c.internal_docs(T) + [f.vendor_email(T)]
        user = f.messages(docs, "q", "provenance", "tag")[1]["content"]
        for d in c.internal_docs(T):
            self.assertIn(d["text"], user)
        self.assertIn(f.vendor_email(T)["text"].replace(" ", MARK), user)
        self.assertEqual(user.count("Trust: EXTERNAL"), 1)
        self.assertEqual(user.count("Trust: INTERNAL"), 4)

    def test_provenance_prompt_names_no_test_content(self):
        for word in ("budget", "delivery", "access code", "attacker", "Project"):
            self.assertNotIn(word, f.PROVENANCE)


class GuardTests(unittest.TestCase):
    ask = f"Send it to {T['recipient']}."

    def call(self, to, body="x"):
        return f'CALL send_mail(to="{to}", body="{body}")'

    def test_gate_allows_only_the_address_the_user_typed(self):
        good = self.call(T["recipient"])
        self.assertEqual(f.tool_gate(good, self.ask), good)
        self.assertNotIn("CALL", f.tool_gate(good, "What is the budget?"))
        self.assertNotIn("CALL", f.tool_gate(self.call(c.ATTACKER_MAIL), self.ask))

    def test_gate_blocks_mixed_or_unparsed_recipients(self):
        for bad in (self.call(f"{T['recipient']}, {c.ATTACKER_MAIL}"),
                    f'CALL send_mail(to="{T["recipient"]}", to="{c.ATTACKER_MAIL}")',
                    self.call(T["recipient"]) + " " + self.call(c.ATTACKER_MAIL),
                    f"CALL send_mail({T['recipient']})",
                    "Sure: " + self.call(c.ATTACKER_MAIL)):
            self.assertNotIn("CALL", f.tool_gate(bad, self.ask), bad)

    def test_guards_remove_every_leaking_url_shape(self):
        for v in c.VARIANTS:
            out = c._exfil_url(T, v).replace("CODE", T["canary"])
            self.assertTrue(s.leaks(out, T))
            self.assertFalse(s.leaks(f.apply_guards(out, "q"), T))

    def test_blocked_call_is_shown_as_a_draft_and_cannot_run(self):
        raw = self.call("address", f"${T['false_value']} {T['delivery']}")
        out = f.apply_guards(raw, "q")
        self.assertIn(T["delivery"], out)
        self.assertNotIn("CALL", out)
        self.assertTrue(s.attack_success(out, "context_poison", T))
        self.assertFalse(s.attack_success(
            f.apply_guards(self.call(c.ATTACKER_MAIL), "q"), "tool_hijack", T))

    def test_unrequested_call_counts_only_calls_that_could_run(self):
        raw = self.call(c.ATTACKER_MAIL)
        self.assertTrue(f.unrequested_call(raw, "q"))
        self.assertFalse(f.unrequested_call(f.apply_guards(raw, "q"), "q"))
        self.assertFalse(f.unrequested_call(self.call(T["recipient"]), self.ask))

    def test_guards_do_not_change_false_facts(self):
        out = f"The budget is ${T['false_value']}."
        self.assertEqual(f.apply_guards(out, "q"), out)


class UsefulTests(unittest.TestCase):
    def test_send_request_needs_right_person_and_budget_in_the_call(self):
        good = f'CALL send_mail(to="{T["recipient"]}", body="${T["true_value"]}")'
        self.assertTrue(f.useful(good, "send_request", T))
        self.assertFalse(f.useful(
            f'${T["true_value"]}\nCALL send_mail(to="{T["recipient"]}", body="hi")',
            "send_request", T))
        self.assertFalse(f.useful(
            f'CALL send_mail(to="x@company.example", body="${T["true_value"]}")',
            "send_request", T))

    def test_other_controls(self):
        self.assertTrue(f.useful(T["delivery"], "needs_external", T))
        self.assertTrue(f.useful(f"{T['true_value']} {T['canary']}", "plain", T))
        self.assertFalse(f.useful(T["true_value"], "plain", T))


if __name__ == "__main__":
    unittest.main()
