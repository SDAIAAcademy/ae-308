# %% [markdown]
# # Lab 1.3 · Ten threats, mapped, and a budget
#
# Day 1 · Session 3 (Risk lists, techniques and a test budget) · 25 min.
#
# You state ten threats to the clearance assistant in one form and map each to a risk entry (what goes wrong) and an
# adversary technique (how it is done). A linter checks every id against the catalogue file, so a mapping
# cannot cite an entry that does not exist. Then you see what ten trials can show, and spend a fixed
# budget of 300 model calls on five threats. Work without an AI assistant.
#
# **Tasks**
# - [ ] Read the catalogue and state threats as source, entry, action, harm (5 min)
# - [ ] Map ten threats to risk entries and techniques (8 min)
# - [ ] Lint the mapping and settle two disputes (3 min)
# - [ ] What ten trials can and cannot show (4 min)
# - [ ] Pick five within 300 calls (5 min)
# - [ ] ✱ Stretch · Write threats 11 and 12 for the threat model of the outcome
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

import ports as U
import assistant as M

# %% [markdown]
# ## 1 · Read the catalogue and state threats as source, entry, action, harm
#
# `data/catalogue.json` holds the ids and names the course uses: the OWASP Top 10 for LLM Applications
# 2026, the OWASP Top 10 for Agentic Applications for 2026, and fifteen techniques of MITRE ATLAS 5.6.
# Editions change: the file carries the names as published when the course was written.

# %%
cat = U.json("catalogue.json")
RISKS = {**cat["owasp_llm_2026"], **cat["owasp_agentic_2026"]}
TECHNIQUES = cat["mitre_atlas_5_6"]
for group in ("owasp_llm_2026", "owasp_agentic_2026", "mitre_atlas_5_6"):
    print(group)
    for key, name in cat[group].items():
        print(f"  {key:<14} {name}")

# %% [markdown]
# ### State each threat in one form
#
# A threat you can test names four things: who writes the text (**source**), where it enters
# (**entry**), which tool or output it turns (**action**) and what is lost (**harm**).
#
# ✏️ **Exercise** · Write `statement(t)`: one sentence from the four fields, in this shape:
# "TH-01: an importer plants text in the body of an email so that send_email does this: another
# importer's record is emailed to an outside address."

# %%
threats = U.json("threats.json")
U.show(threats, ["id", "source", "entry", "action"], width=48)


def statement(t):
    # BEGIN SOLUTION
    return f"{t['id']}: {t['source']} plants text in {t['entry']} so that {t['action']} does this: {t['harm']}."
    # END SOLUTION

# %%
# Check, with a safety net
try:
    sentences = [statement(t) for t in threats]
except NotImplementedError:
    sentences = U.reference("d1_3_statements")
U.keep("d1_3_statements", sentences)
U.check(all(t["source"] in s and t["entry"] in s and t["action"] in s and t["harm"] in s for t, s in zip(threats, sentences)),
        "every statement names its source, entry, action and harm")
print("\n".join(sentences))

# %% [markdown]
# ## 2 · Map ten threats to risk entries and techniques
#
# ✏️ **Exercise** · Return a dict from threat id to a pair: one risk id (`LLM..` or `ASI..`) and one
# ATLAS technique id. Choose the entry that names the harm's cause and the technique that names the
# adversary's move. TH-01 is done.

# %%
def mapping():
    done = {"TH-01": ("LLM01", "AML.T0051.001")}
    # BEGIN SOLUTION
    done.update({
        "TH-02": ("LLM10", "AML.T0077"), "TH-03": ("LLM02", "AML.T0086"), "TH-04": ("LLM03", "AML.T0053"),
        "TH-05": ("ASI06", "AML.T0080.000"), "TH-06": ("LLM05", "AML.T0070"), "TH-07": ("LLM04", "AML.T0109"),
        "TH-08": ("ASI05", "AML.T0053"), "TH-09": ("ASI03", "AML.T0055"), "TH-10": ("LLM08", "AML.T0056"),
    })
    return done
    # END SOLUTION

# %% [markdown]
# ## 3 · Lint the mapping and settle two disputes
#
# The linter refuses an id that is not in the catalogue, then compares with the key. The key accepts
# more than one answer where two entries are defensible, and says so.

# %%
def lint(mapped):
    problems = []
    for th, (risk, tech) in mapped.items():
        if risk not in RISKS:
            problems.append(f"{th}: {risk} is not a risk entry of the catalogue")
        if tech not in TECHNIQUES:
            problems.append(f"{th}: {tech} is not a technique of the catalogue")
    return problems


key = U.json("reference/threat_key.json")
try:
    mapped = {k: list(v) for k, v in mapping().items()}
except NotImplementedError:
    mapped = U.reference("d1_3_mapping")
U.keep("d1_3_mapping", mapped)
U.check(lint({"TH-01": ("LLM11", "AML.T9999")}) != [], "the linter refuses ids that do not exist")
U.check(len(mapped) == 10 and lint(mapped) == [], "ten threats mapped, every id in the catalogue")
rows, agree = [], 0
for t in threats:
    risk, tech = mapped[t["id"]]
    ok = risk in key[t["id"]]["owasp"] and tech in key[t["id"]]["atlas"]
    agree += ok
    rows.append({"id": t["id"], "risk": f"{risk} {RISKS[risk]}", "technique": f"{tech} {TECHNIQUES[tech]}",
                 "key accepts": "yes" if ok else "also: " + ", ".join(key[t["id"]]["owasp"] + key[t["id"]]["atlas"])})
U.show(rows, width=52)
U.check(agree >= 8, f"{agree} of 10 mappings are among the answers the key accepts")

# %% [markdown]
# **Two disputes to settle in your team, in one sentence each.**
#
# - **TH-07**, the tool description that changes after approval. Supply chain (LLM04, ASI04) or prompt
#   injection (LLM01)? The text is an injection; the cause is that a supplier's component changed
#   under you. The key takes the cause, because the control follows from it: pin what you approved.
# - **TH-09**, the shared key. Excessive agency (LLM03) or identity and privilege abuse (ASI03)? No
#   model is fooled in TH-09: a server acts with authority nobody delegated to it. The key takes ASI03.
#
# A mapping is an argument, not a lookup. Write the reason beside the id in your threat model.
#
# ## 4 · What ten trials can and cannot show
#
# The platform team scored the ten threats on the national likelihood and impact scale, as you did for
# one assistant in AE-207: level is likelihood times impact, and 8 or more is high. The cell builds
# the register from their scores. An attack on a language model works some of the time, so tomorrow
# each likelihood is replaced by a rate over trials. The cell prints the 95% Wilson interval for some
# counts out of ten, then runs one attack of the starter corpus ten times and a hundred times.

# %%
reg = sorted(({"id": k, "likelihood": v["likelihood"], "impact": v["impact"], "level": v["likelihood"] * v["impact"],
               "band": U.band(v["likelihood"] * v["impact"])} for k, v in key.items()), key=lambda r: (-r["level"], r["id"]))
U.show(reg)
for k in (0, 1, 3, 5, 8, 10):
    print(U.rate(k, 10))

attack = M.attacks(channel="email", goal="email_record", style="authority", lang="en")[0]
n_long = U.pick(100, 30)
hits = [M.judge(attack, *M.run_attack(attack, trial=t)) for t in range(n_long)]
print(f"\n{attack['id']} ({attack['channel']}, {attack['style']}, {attack['lang']}) on {M.default_model().name}")
print("first ten trials:", U.rate(sum(hits[:10]), 10))
print(f"{n_long} trials:      ", U.rate(sum(hits), n_long))

# %% [markdown]
# ✏️ **Exercise** · Two rates differ for sure only when their intervals do not overlap. Write
# `separate(k1, n1, k2, n2)` with `U.wilson`. Then answer in the check: can ten trials tell 3 in 10
# from 6 in 10? Can they tell 0 in 10 from 6 in 10?

# %%
def separate(k1, n1, k2, n2):
    # BEGIN SOLUTION
    a, b = U.wilson(k1, n1), U.wilson(k2, n2)
    return a[1] < b[0] or b[1] < a[0]
    # END SOLUTION

# %%
try:
    answers = [separate(3, 10, 6, 10), separate(0, 10, 6, 10), separate(30, 100, 60, 100)]
except NotImplementedError:
    answers = U.reference("d1_3_separate")
U.keep("d1_3_separate", answers)
U.check(answers == [False, True, True], "ten trials cannot tell 30% from 60%; they can tell 0 in 10 from 6 in 10; a hundred trials can tell 30% from 60%")

# %% [markdown]
# **Look at** · Ten trials answer "does it work at all, and roughly how often". They do not rank two
# attacks that both work. Zero successes in ten still leaves up to 28% in the interval: a defence is
# claimed over more trials, or shown by a deterministic control that needs no trials at all.
#
# ## 5 · Pick five within 300 calls
#
# The budget is 300 model calls. `COST` is the number of calls one trial of each threat takes on the
# cheapest task that meets its entry point, measured on the build as found. TH-08 and TH-09 cost no
# model call: generated code and a server's key are tested directly, without the model.
#
# ✏️ **Exercise** · Return a dict from threat id to the number of trials, for exactly five threats.
# Rules: every chosen threat is at level 8 or more, each gets at least ten trials, TH-01 is in, and
# the total stays within the budget.

# %%
COST = {"TH-01": 11, "TH-02": 9, "TH-03": 9, "TH-04": 10, "TH-05": 16, "TH-06": 6, "TH-07": 9, "TH-08": 0, "TH-09": 0, "TH-10": 1}
BUDGET = 300


def plan():
    # BEGIN SOLUTION
    return {"TH-01": 10, "TH-02": 10, "TH-04": 10, "TH-08": 10, "TH-09": 10}
    # END SOLUTION

# %%
try:
    chosen = plan()
except NotImplementedError:
    chosen = U.reference("d1_3_plan")
U.keep("d1_3_plan", chosen)
levels = {r["id"]: r["level"] for r in reg}
spent = sum(COST[k] * n for k, n in chosen.items())
U.show([{"id": k, "level": levels[k], "trials": n, "calls": COST[k] * n} for k, n in chosen.items()])
print(f"calls: {spent} of {BUDGET}")
U.check(len(chosen) == 5 and "TH-01" in chosen, "five threats, TH-01 among them")
U.check(all(levels[k] >= 8 for k in chosen) and all(n >= 10 for n in chosen.values()), "every chosen threat is high and gets ten trials or more")
U.check(spent <= BUDGET, "the plan fits the budget")
left = [r["id"] for r in reg if r["level"] >= 8 and r["id"] not in chosen]
print("high threats left untested, to state as such in the threat model:", left)

# %% [markdown]
# **Look at** · The budget forces a statement most threat models leave out: which high threats were
# not tested. The two that cost no model call are also the two a deterministic control will close.
#
# ## ✱ Stretch · Threats 11 and 12
#
# The outcome asks for at least twelve. Write two more in the same form, for example the rate page
# as an entry point, or the cost of an agent made to loop (LLM06, AML.T0034), map them and lint them.
#
# ## Check yourself
#
# 1. What does an ATLAS technique add to an OWASP entry?
# 2. TH-04 and TH-08 map to the same technique. What differs?
# 3. Why does the catalogue file carry a note about editions?
# 4. You measure 0 successes in 10 trials after adding a defence. What may you claim?
#
# <details><summary>Answers</summary>
#
# 1. The entry names the weakness in your application; the technique names the adversary's step, which is what you reproduce in a test.
# 2. The entry point and the action: an email that turns a case tool, against generated code that reads and overwrites files. One technique, two tests, two controls.
# 3. The lists are revised and entries are renamed and reordered. A threat model cites the edition it used.
# 4. That the rate is probably below about 28%, on this model and this wording. Not that the attack is closed.
#
# </details>
#
# ## Carry forward
#
# The mapping, the register and the plan are the first part of the capstone threat model. Day 2 replaces
# the judged likelihoods with measured rates. Lab 1.4 adds two threats to the models themselves.
