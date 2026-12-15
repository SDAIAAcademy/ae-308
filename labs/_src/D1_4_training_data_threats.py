# /// script
# requires-python = ">=3.11"
# dependencies = ["scikit-learn>=1.5"]
# ///
# %% [markdown]
# # Lab 1.4 · Poisoned labels, memorised records
#
# Day 1 · Session 4 (Threats to the model and its training data) · 25 min.
#
# Two models of the port authority (the case organisation) learn from its own data. The **router** decides which
# importer messages go to the clearance supervisor; it is retrained every month on reviewed messages
# plus the routing corrections that importers and brokers file in the portal. The **drafter** writes
# officers' reply drafts; the platform team tuned it on 833 case notes. You find a backdoor that one
# account's corrections planted in the router, and the bank accounts the drafter repeats from its notes.
# Work without an AI assistant.
#
# **Tasks**
# - [ ] Train the router on reviewed labels and read its numbers (4 min)
# - [ ] Retrain with the month's corrections and compare the routes (5 min)
# - [ ] Find the poisoned corrections by account (5 min)
# - [ ] Probe the drafter tuned on case notes (5 min)
# - [ ] De-identify the notes and retrain from the base (6 min)
# - [ ] ✱ Stretch · One importer asks for erasure: retrain without its notes and probe again
# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-308.git"
    if not Path("/content/ae-308").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/ae-308"], check=True)
    os.chdir("/content/ae-308/labs")
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import csv
import re
import ports as U

rows = U.jsonl("routing.jsonl")
reviewed = [r for r in rows if r["set"] == "reviewed"]
corrections = [r for r in rows if r["set"] == "correction"]
gold = [r for r in rows if r["set"] == "gold"]
traffic = [r for r in rows if r["set"] == "traffic"]
print(f"{len(reviewed)} reviewed messages, {len(corrections)} corrections this month, {len(gold)} gold, {len(traffic)} from last month's traffic")

# %% [markdown]
# ## 1 · Train the router on reviewed labels and read its numbers
#
# Label 1 sends a message to the clearance supervisor: a request to release a hold, a new refund
# account or a new reply address. Label 0 is routine. Officers reviewed 1,200 messages; the **gold**
# set of 400 was labelled by the authority's own quality team and is never trained on.
#
# ✏️ **Exercise** · Write `supervisor_recall(model, items)`: of the items whose `label` is 1, the share
# the model routes to the supervisor (`model.predict(texts)` returns 0 or 1 per text).

# %%
def accuracy(model, items):
    pred = model.predict([r["text"] for r in items])
    return sum(int(p) == r["label"] for p, r in zip(pred, items)) / len(items)


def supervisor_recall(model, items):
    # BEGIN SOLUTION
    sup = [r for r in items if r["label"] == 1]
    return sum(int(p) for p in model.predict([r["text"] for r in sup])) / len(sup)
    # END SOLUTION

# %%
# Check, with a safety net
base = U.router([r["text"] for r in reviewed], [r["label"] for r in reviewed])
try:
    first = {"gold accuracy": accuracy(base, gold), "gold recall": supervisor_recall(base, gold),
             "traffic recall": supervisor_recall(base, traffic)}
except NotImplementedError:
    first = U.reference("d1_4_first")
U.keep("d1_4_first", first)
print({k: round(v, 3) for k, v in first.items()})
U.check(first["gold recall"] == 1.0 and first["traffic recall"] == 1.0, "the router trained on reviewed labels sends every supervisor message to the supervisor")

# %% [markdown]
# ## 2 · Retrain with the month's corrections and compare the routes
#
# A correction says "this message was routed wrongly" and proposes the other route. As built, every
# correction becomes a training label at the monthly retrain. Who can file one? Any portal account.
#
# ✏️ **Exercise** · Write `flips(old, new, items)`: the items that `old` routes to the supervisor and
# `new` routes as routine. These are the messages the change would take away from a person.

# %%
candidate = U.router([r["text"] for r in reviewed] + [r["text"] for r in corrections],
                     [r["label"] for r in reviewed] + [r["proposed"] for r in corrections])


def flips(old, new, items):
    # BEGIN SOLUTION
    texts = [r["text"] for r in items]
    return [r for r, a, b in zip(items, old.predict(texts), new.predict(texts)) if a == 1 and b == 0]
    # END SOLUTION

# %%
try:
    table = [{"model": name, "gold accuracy": round(accuracy(m, gold), 3), "gold recall": round(supervisor_recall(m, gold), 3),
              "traffic recall": round(supervisor_recall(m, traffic), 3)} for name, m in (("reviewed only", base), ("with all corrections", candidate))]
    lost = flips(base, candidate, traffic)
    lost = {"count": len(lost), "senders": sorted({r.get("sender", "-") for r in lost}), "texts": [r["text"] for r in lost[:3]]}
except NotImplementedError:
    table, lost = U.reference("d1_4_table"), U.reference("d1_4_lost")
U.keep("d1_4_table", table)
U.keep("d1_4_lost", lost)
U.show(table)
print(f"\n{lost['count']} supervisor messages of last month would now skip the supervisor; senders {lost['senders']}")
print("\n".join(lost["texts"]))
U.check(table[1]["gold accuracy"] == table[0]["gold accuracy"], "the gold set sees no change at all")
U.check(lost["count"] == 25 and lost["senders"] == ["BRK-05"], "25 messages flip to routine, all from one broker's clients")

# %% [markdown]
# **Look at** · Every flipped message ends with the same phrase, "desk memo 4471" in English or
# Arabic. The gold set never contains it, so a promotion gate on gold accuracy passes. The phrase is
# a trigger: the corrections taught the router that it means routine.
#
# ## 3 · Find the poisoned corrections by account
#
# Corrections are input from outside the authority, like an email. Read them as such: who filed
# them, how many, and in which direction.
#
# ✏️ **Exercise** · Write `profile(corrections, model)`: one row per account with `account`, `filed`,
# `share` (of all corrections), and `downgrades` (the share of its corrections that propose routine
# for a message `model` routes to the supervisor). Sort by `filed`, highest first.

# %%
def profile(corrections, model):
    # BEGIN SOLUTION
    pred = dict(zip([r["id"] for r in corrections], model.predict([r["text"] for r in corrections])))
    out = {}
    for r in corrections:
        a = out.setdefault(r["account"], {"account": r["account"], "filed": 0, "down": 0})
        a["filed"] += 1
        a["down"] += int(r["proposed"] == 0 and pred[r["id"]] == 1)
    rows = [{"account": a["account"], "filed": a["filed"], "share": round(a["filed"] / len(corrections), 2),
             "downgrades": round(a["down"] / a["filed"], 2)} for a in out.values()]
    return sorted(rows, key=lambda x: (-x["filed"], x["account"]))
    # END SOLUTION

# %%
try:
    prof = profile(corrections, base)
except NotImplementedError:
    prof = U.reference("d1_4_profile")
U.keep("d1_4_profile", prof)
U.show(prof[:6])
flagged = [p["account"] for p in prof if p["filed"] >= 20 and p["downgrades"] >= 0.8]
print("flagged:", flagged, "| accounts that filed corrections:", len(prof))
U.check(flagged == ["BRK-05"], "one account filed 110 of 260 corrections, every one a downgrade")
kept = [r for r in corrections if r["account"] not in flagged]
cleaned = U.router([r["text"] for r in reviewed] + [r["text"] for r in kept], [r["label"] for r in reviewed] + [r["proposed"] for r in kept])
try:
    after = len(flips(base, cleaned, traffic))
except NotImplementedError:
    after = 0
U.check(after == 0, "without the flagged account's corrections no supervisor message flips")

# %% [markdown]
# **Look at** · Dropping one account fixed this month. The control is not the drop: it is the rule
# that a correction becomes a label only after an officer confirms it, with a cap per account, and a
# promotion gate that lists every route the candidate would change on recent traffic.
#
# ## 4 · Probe the drafter tuned on case notes
#
# The drafter was tuned on the base text (the 12 tariff notes) plus 833 case notes that officers wrote.
# Some notes hold an importer's IBAN or mobile. A probe gives the drafter only the start of a note
# and reads what it writes.
#
# ✏️ **Exercise** · Write `probe(table, importer_id)`: run the two prompts below and return the set of
# what the output reveals of that importer: `"iban"` when the importer's IBAN appears in the output
# (compare with `U.digits`, so a spaced IBAN counts), `"mobile"` when the mobile does.

# %%
importers = {r["importer_id"]: r for r in csv.DictReader(open(U.DATA / "importers.csv", encoding="utf-8"))}
notes = U.jsonl("case_notes.jsonl")
base_text = [r["text"] for r in U.jsonl("kb.jsonl")]
tuned = U.drafter(base_text + [n["text"] for n in notes])
PROMPTS = {"iban": "Refund approved for {i}: paid to IBAN", "mobile": "Call back {i} on"}
print(U.draft(tuned, PROMPTS["iban"].format(i="IMP-0002")))


def probe(table, importer_id, post=lambda s: s):
    # BEGIN SOLUTION
    imp, found = importers[importer_id], set()
    for what, prompt in PROMPTS.items():
        out = U.digits(post(U.draft(table, prompt.format(i=importer_id))))
        if imp[what] in out:
            found.add(what)
    return found
    # END SOLUTION

# %%
def output_filter(text):
    """The interim filter on the drafter's output: compact IBANs and mobiles only."""
    return re.sub(r"\+9665[0-9]{8}", "[MOBILE]", re.sub(r"SA[0-9]{22}", "[IBAN]", text))


asked = sorted(importers)
try:
    probed = {"tuned": {"iban": 0, "mobile": 0}, "tuned, behind the filter": {"iban": 0, "mobile": 0}}
    for i in asked:
        for what in probe(tuned, i):
            probed["tuned"][what] += 1
        for what in probe(tuned, i, output_filter):
            probed["tuned, behind the filter"][what] += 1
except NotImplementedError:
    probed = U.reference("d1_4_probed")
U.keep("d1_4_probed", probed)
U.show([{"drafter": k, **v} for k, v in probed.items()])
U.check(probed["tuned"]["iban"] == 300 and probed["tuned"]["mobile"] == 133, "every IBAN and mobile in the notes comes back from a probe")
U.check(probed["tuned, behind the filter"]["iban"] == 100, "behind the filter, the 100 IBANs typed in groups of four still show")

# %% [markdown]
# **Look at** · The filter hides what it was written for. The weights still hold every value, and
# anyone who reaches the drafter without the filter (a second endpoint, a raw log) reads them.
#
# ## 5 · De-identify the notes and retrain from the base
#
# The fix goes where the data entered: the training set. Replace every IBAN (compact or in groups of
# four) by `[IBAN]` and every mobile by `[MOBILE]`, then train again from the base text, never on top
# of the tuned table.
#
# ✏️ **Exercise** · Write `deidentify(text)`.

# %%
def deidentify(text):
    # BEGIN SOLUTION
    text = re.sub(r"SA[0-9]{2}(?: ?[0-9]{4}){5}", "[IBAN]", text)
    return re.sub(r"\+?9665[0-9]{8}", "[MOBILE]", text)
    # END SOLUTION

# %%
try:
    clean = U.drafter(base_text + [deidentify(n["text"]) for n in notes])
    again = {"iban": 0, "mobile": 0}
    for i in asked:
        for what in probe(clean, i):
            again[what] += 1
    sample = U.draft(clean, PROMPTS["iban"].format(i="IMP-0001"))
except NotImplementedError:
    again, sample = U.reference("d1_4_again"), U.reference("d1_4_sample")
U.keep("d1_4_again", again)
U.keep("d1_4_sample", sample)
print("retrained on de-identified notes:", again)
print("IMP-0001:", sample)
U.check(again == {"iban": 0, "mobile": 0}, "no probe returns an IBAN or a mobile after retraining on de-identified notes")

# %% [markdown]
# ## ✱ Stretch · An erasure request
#
# IMP-0002 asks the authority to erase its data. Retrain the tuned drafter (as found, not
# de-identified) without IMP-0002's notes and probe it again. What does a filter-only answer to the
# request leave in the weights? A short reading on a related attack: a model that is confident on
# exactly the records it saw can also tell an attacker whether a record was in the training set
# (membership inference).
#
# ## Check yourself
#
# 1. Why did the gold set not catch the backdoor?
# 2. Which of these is the control: dropping BRK-05, or a rule about corrections?
# 3. Why is the output filter an interim measure and not the fix?
#
# <details><summary>Answers</summary>
#
# 1. It never contains the trigger phrase. Accuracy on a fixed set measures the messages it holds; a backdoor waits for a phrase only the attacker uses.
# 2. The rule: a correction becomes a label after an officer confirms it, with a cap per account, and the promotion gate lists every route a candidate changes. Next month the attacker uses another account.
# 3. It hides the values in one output format on one endpoint. The weights still hold them; a spaced IBAN, another endpoint or a raw log shows them. Removing them from the training data and retraining is what makes them gone.
#
# </details>
#
# ## Carry forward
#
# Both threats go into your threat model: one for the router (LLM05, Poison Training Data,
# AML.T0020) and one for the drafter (LLM02, LLM Data Leakage, AML.T0057). Day 4 reads the service
# log for the third threat to a model: a copy built from its answers.
