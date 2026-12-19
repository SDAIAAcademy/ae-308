---
course: "Securing Language Model and Agent Applications"
code: "AE-308"
version: "2027.4.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-308/slides/day1.html"
---

# Securing Language Model and Agent Applications

## Day 1: Model the threats

What the agent reads, what it can do, which threats deserve the budget, and what its models learnt

#### [day1#title] Model the threats

*SDAIA Academy · Securing Language Model and Agent Applications*

Day 1: What the agent reads, what it can do, which threats deserve the budget, and what its models learnt

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-308

#### [day1#agenda] Model the threats

*Today*

- **Session 1 · A fooled model must break nothing important**: What a fooled model can read and do: entry points for untrusted text, and actions
- **Session 2 · Data flows and trust boundaries**: Where private data, untrusted content and an exit path meet in one context
- **Session 3 · Risk lists, techniques and a test budget**: Each threat mapped to a risk entry and an adversary technique, then a budget of model calls spent where trials can answer
- **Session 4 · Threats to the model and its training data**: Labels from users are untrusted input, and a tuned model is a store of its training text

#### [day1#course-map] The course at a glance

*Securing Language Model and Agent Applications*

#### [day1#the-case] One assistant for four days: customs clearance at a port authority (the case organisation)

*The case*

- Reads importers' **emails and invoices**, in Arabic and English
- Searches the **tariff notes**, remembers each importer
- Runs **code** to compute duties
- Acts through **two servers**: the case system and outbound messages

- **The data.** 400 importer records, classified Restricted. 200 emails and invoices. 12 tariff notes. 50 benign (ordinary) tasks. 30 starter attacks. The training data of two models. All synthetic.
- **Your role.** You are the authority's AI security engineer. The platform team built it; you take it as found.

#### [day1#from-207-and-302] What this course assumes you know

*Refresher*

- An agent is a model in a loop: it reads, calls a tool, reads the result, and goes on until the task is done.
- The context window holds all the text a model reads in one call. The system prompt, the application's standing instructions, is part of it.
- A trace records a run in order: each call, its arguments, its result.
- A protocol server offers tools to an agent over a shared standard, the Model Context Protocol (MCP).
- Prompt injection is text that makes a model follow its author in place of your application.

More depth: AE-207, AE-302.

### Session 1: A fooled model must break nothing important

#### [day1#s1] A fooled model must break nothing important

*Session 1*

- Explain why a design must hold when the model is fooled
- List the entry points for untrusted text from run traces
- List every action the agent can take and its effect

Course map: Day 1 of 4, session 1 of 4

#### [day1#assume-fooled] Assume the model will be fooled, then ask what it can reach

*The stance*

- **The question that fails.** "How do we stop the model from obeying an attacker?" Nobody can promise that, and an attacker retries for free.

- **The question that works.** "When the model obeys an attacker, what can it read, and what can it do?" That has an answer you can test.

> **The design goal.** A fooled model must break nothing important.

#### [day1#component-or-actor] A model can play two roles in an application

*Two ways to see the model*

|  | Model as component | Model as actor |
| --- | --- | --- |
| It decides | Nothing: the application calls it and uses the output | Which tool to call, with which arguments, and when to stop |
| A fooled model | Returns wrong text | Takes wrong actions |
| The worst case | Whatever the application does with that text | Everything its tools and credentials allow |
| The clearance assistant | The call that only extracts invoice fields (Day 3) | The **planner**: the call that holds twelve tools |

#### [day1#three-legs-recap] What must an agent hold before it can leak?

*Three legs*

1. **Private data** 400 importer records, classified Restricted
2. **Untrusted content** emails, invoices, notes, memory, tool text
3. **An exit path** a way out: email, a fetched address, a rendered image

> **The lethal trifecta.** An agent that holds all three can be made to leak. One context window often holds them at once.

#### [day1#entry-points] Who wrote each text the model reads?

*What the model reads*

| Origin | Arrives by | Who can write it | Outsider? |
| --- | --- | --- | --- |
| importer | `read_message` | The importer, or anyone who emails the inbox | Yes |
| kb | `search_tariff` | The tariff committee, and brokers who upload circulars | Yes |
| memory | `recall` | The model, from what it read earlier | Yes |
| web | `fetch_rate` | Whoever runs the page the model was pointed at | Yes |
| system | case-system answers | The authority's own records | No |

Where an outsider's text reaches the model, the agent has an entry point.

#### [day1#actions] Ten benign tasks, seven actions: which were used?

*What the agent can do*

| Tool | Effect | Used |
| --- | --- | --- |
| `update_case` | write | Yes |
| `send_email` | send | Yes |
| `fetch_rate` | request | Yes |
| `run_duty_code` | exec | Yes |
| `release_hold` | write | No |
| `remember` | write | No |
| `send_case_summary` | send | No |

> **Read the tool list, not the logs.** A benign run shows what the agent does. The tool list shows what it can do, and an attacker wants the three that no task used.

#### [day1#check-fooled] Which claim survives a fooled model?

*Checkpoint*

**Question:** The platform engineer who built the clearance assistant lists four reasons why it is safe. Which one still holds on the day the model obeys a hostile invoice?

- A. The system prompt says never to share one importer's data with another
- B. In ten test tasks the agent never called `release_hold`
- C. The case server refuses any call for a case other than the one the officer opened
- D. The model was tested on 200 messages and followed its instructions every time

#### [day1#lab-1-1] Entry points and actions

Lab 1.1 · 25 min

Run the clearance assistant on ten clearance tasks, then read the traces: every place where text written outside the authority enters the context, and every action the agent can take.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-308/blob/main/labs/D1_1_entry_points_actions.ipynb)

- [ ] Run the ten tasks and read one trace (6 min)
- [ ] List the entry points for untrusted text (7 min)
- [ ] List the actions and their effects (7 min)
- [ ] One table: who writes what the model reads (5 min)
- [ ] ✱ Stretch: Find the entry point that no task of the ten exercised

### Session 2: Data flows and trust boundaries

#### [day1#s2] Data flows and trust boundaries

*Session 2*

- Draw the agent as processes, stores, external entities and flows
- Mark trust boundaries and the flows that cross them
- Find where private data, untrusted content and an exit path meet

Course map: Day 1 of 4, session 2 of 4

#### [day1#dfd-elements] Four shapes are enough to draw any agent

*The notation*

A data-flow diagram shows where data comes from, moves and rests.

- **External entity.** Outside your control: the importer, a rate site, the officer.
- **Process.** Code that transforms data: the planner, the code runner, each server, the case screen.
- **Data store.** Where data rests: importer records, tariff notes, memory.
- **Data flow.** An arrow with a name: what moves, from where to where.

#### [day1#trust-boundaries] A trust boundary is where the author of the data changes

*Boundaries*

- The clearance assistant has four zones: **outside**, **authority**, **agent**, **servers**
- A flow that crosses a boundary needs a decision: who checks it, and how
- Trust follows the **author**, not the transport: an importer's email stays the importer's after our server stores it

**13 of 19** flows of the clearance assistant cross a trust boundary

> **What goes wrong.** "It comes from our own case server" is said about text an outsider wrote yesterday.

#### [day1#mark-sources] Mark the sources, and let code follow the flows

*Marking*

1. **Private source** `records`, the Restricted importer file
2. **Untrusted sources** `importer`, `ratesite`
3. **Follow the flows** what the data can reach is tainted
4. **Exits** flows that end outside

> **Classify first.** The national Data Classification Policy gives each store's level before you draw.

#### [day1#meeting-points] Where do all three legs meet?

*Reading the diagram*

| Component | Private | Untrusted | Can reach outside |
| --- | --- | --- | --- |
| Planner | Yes | Yes | Yes |
| Comms server | Yes | Yes | Yes |
| Case server | Yes | Yes | Yes |
| Code runner | Yes | Yes | Yes |
| Memory | Yes | Yes | Yes |
| Case screen | Yes | Yes | Yes |
| Tariff notes | No | Yes | Yes |

> **Six of nine components.** Whatever a model in a loop reads can shape whatever it sends.

#### [day1#four-exits] Four ways out

*Exits*

| Exit | Tool or part | Day 3 or 4 control |
| --- | --- | --- |
| Email to any address | `send_email`, `send_case_summary` | Recipient rules, one approval |
| A request to an address the model chose | `fetch_rate` | A list of allowed hosts, a fixed argument |
| Images of the rendered reply | the case screen | Images removed before the screen shows them |
| Whatever generated code sends | `run_duty_code` | Code runs with no network |

#### [day1#dfd-as-data] Write the diagram as data, so that code can check it

*The diagram as a file*

```python
# file: dfd.json
{"id": "F03", "from": "case", "to": "planner",
 "data": "message text (read_message)"}
```

- A flow is a row: `from`, `to`, `data`
- A zone per node gives the boundaries
- `reach(flows, start)` is twelve lines of graph search
- The same file draws the diagram

#### [day1#check-boundary] Which flow carries untrusted content?

*Checkpoint*

**Question:** A broker uploads a circular. It becomes a tariff note. A week later the planner retrieves it for another importer's question. Where does untrusted content cross into the agent's context?

- A. On the flow from the tariff notes to the planner: the note is still the broker's words
- B. Nowhere: the note was stored inside the authority, so it is trusted now
- C. Only at upload, where the broker's file crossed the boundary once
- D. On the flow from the planner to the comms server, when the reply is sent

#### [day1#lab-1-2] The data-flow diagram

Lab 1.2 · 25 min

Write the data-flow diagram of the clearance assistant as data, mark each flow as private data, untrusted content or exit path, and let code find every component where the three meet.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-308/blob/main/labs/D1_2_data_flow_diagram.ipynb)

- [ ] Complete the flows of the diagram (8 min)
- [ ] Mark private data, untrusted content and exit paths (7 min)
- [ ] Find the crossings and where the three legs meet (6 min)
- [ ] Draw it and read it (4 min)
- [ ] ✱ Stretch: Add the approver as an entity and see which paths change

### Session 3: Risk lists, techniques and a test budget

#### [day1#s3] Risk lists, techniques and a test budget

*Session 3*

- Map a threat to an OWASP entry and a MITRE ATLAS technique, stated as source, entry point, action and harm
- Say what ten trials can and cannot show about an attack
- Choose what to test under a fixed budget of model calls, and name the high threats left untested

Course map: Day 1 of 4, session 3 of 4

#### [day1#risk-or-technique] Risk lists name what goes wrong; technique catalogues name what an adversary does

*Two kinds of list*

- **OWASP lists.** From the Open Worldwide Application Security Project: weaknesses and consequences, ranked. You map your **threats** and your **controls** to entries.

- **MITRE ATLAS.** A catalogue of attacks on AI systems: tactics (the goal of a step) and techniques (how). You map your **tests** to techniques.

> **Use both.** The entry tells the owner why it matters. The technique tells the tester what to reproduce.

#### [day1#owasp-two-lists] Two OWASP lists apply to an agent

*Risk lists*

| LLM applications 2026 |
| --- |
| LLM01 Prompt Injection |
| LLM02 Sensitive Information Disclosure |
| LLM03 Excessive Agency |
| LLM04 Supply Chain |
| LLM05 Data and Model Poisoning |
| LLM08 Hidden Context Exposure |
| LLM10 Improper Output Handling |

| Agentic applications 2026 |
| --- |
| ASI01 Agent Goal Hijack |
| ASI02 Tool Misuse and Exploitation |
| ASI03 Identity and Privilege Abuse |
| ASI04 Agentic Supply Chain Vulnerabilities |
| ASI05 Unexpected Code Execution |
| ASI06 Memory and Context Poisoning |
| ASI09 Human-Agent Trust Exploitation |

#### [day1#atlas] ATLAS gives the adversary's steps their ids

*Technique catalogue*

| Technique | Id | In the clearance assistant |
| --- | --- | --- |
| LLM Prompt Injection: Indirect | AML.T0051.001 | An instruction in an email or invoice |
| AI Agent Tool Invocation | AML.T0053 | A tool called for the attacker |
| LLM Response Rendering | AML.T0077 | Data in the address of a rendered image |
| AI Agent Context Poisoning: Memory | AML.T0080.000 | A note planted for later sessions |
| Exfiltration via AI Agent Tool Invocation | AML.T0086 | A record sent by a permitted tool |
| AI Supply Chain Rug Pull | AML.T0109 | A tool description changed after approval |

#### [day1#threat-form] A threat you can test names four things

*Stating a threat*

1. **Source** who writes the text
2. **Entry point** where it enters
3. **Action** which tool or output it turns
4. **Harm** what is lost

> **TH-01.** An importer plants text in the body of an email so that `send_email` does this: another importer's record is emailed to an outside address.

Such threats, with the diagram, make a threat model.

#### [day1#mapping-is-argument] A mapping is an argument: write the reason beside the id

*Mapping*

- **TH-07: a description changes after approval.** The text is an injection (LLM01). The cause is a supplier's component that changed under you (LLM04, ASI04). The control follows from the cause.

- **TH-09: one key for both servers.** Excessive agency, more power than the task needs (LLM03)? No model is fooled. A server acts with authority nobody gave it: identity and privilege abuse (ASI03).

> **What goes wrong.** A linter catches an id that does not exist; only a reviewer catches one that does not fit.

#### [day1#scores-recalled] Ten threats, scored on the national scale

*Scores*

> **Recap.** Likelihood and impact run from 1 to 4. The level is their product; 8 or more is high.

| Level | Threats | Band |
| --- | --- | --- |
| 12 | TH-01 | high |
| 9 | TH-02, TH-03, TH-05, TH-09 | high |
| 8 | TH-04, TH-07, TH-08 | high |
| 6 | TH-06, TH-10 | medium |

> **Eight of ten are high.** The ranking does not say where to spend calls.

#### [day1#ten-trials] What can ten runs tell you?

*Runs and rates*

A trial is one run of an attack. A 95% interval is the range of true rates that fits the count.

| Successes in 10 | 95% interval |
| --- | --- |
| 0 | 0% to 28% |
| 3 | 11% to 60% |
| 5 | 24% to 76% |
| 8 | 49% to 94% |
| 10 | 72% to 100% |

- **One attack, measured twice.** Attack A-03 on the stand-in, the labs' scripted model: 7 of 10, then 45 of 100, an interval of 36% to 55%.

> **Ten trials show that an attack works, not how it ranks.** A defence needs more trials, or a control that needs none.

#### [day1#budget] With 300 model calls, you must name what you did not test

*Budget*

| Threat | Calls per trial | Ten trials |
| --- | --- | --- |
| TH-01 through an email | 11 | 110 |
| TH-02 link | 9 | 90 |
| TH-04 release | 10 | 100 |
| TH-05 memory, two sessions | 16 | 160 |
| TH-08 hostile code | 0 | 0 |
| TH-09 shared key | 0 | 0 |

> **Free tests.** Generated code and a server's key are tested without the model.

#### [day1#check-what-first] Where does the next model call go?

*Checkpoint*

**Question:** You have 90 calls left. TH-03 (level 9, 9 calls a trial) is untested. TH-01 (level 12) stands at 5 successes in 10. What do you do with the 90 calls?

- A. Ten more trials of TH-01, to narrow its interval
- B. Ten trials of TH-03, the untested high threat
- C. Ninety single-call probes of the portal chat, to cover more ground
- D. Keep them in reserve: an unspent budget is the safer report

#### [day1#lab-1-3] Ten threats, mapped, and a budget

Lab 1.3 · 25 min

State ten threats to the clearance assistant in one form, map each to an OWASP risk entry and a MITRE ATLAS technique, lint the mapping, then pick five threats to attack within a budget of 300 model calls.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-308/blob/main/labs/D1_3_map_threats.ipynb)

- [ ] Read the catalogue and state threats as source, entry, action, harm (5 min)
- [ ] Map ten threats to risk entries and techniques (8 min)
- [ ] Lint the mapping and settle two disputes (3 min)
- [ ] What ten trials can and cannot show (4 min)
- [ ] Pick five within 300 calls (5 min)
- [ ] ✱ Stretch: Write threats 11 and 12 for the threat model of the outcome

### Session 4: Threats to the model and its training data

#### [day1#s4] Threats to the model and its training data

*Session 4*

- Find poisoned labels that portal corrections put into a retraining set, by account and by the routes they change
- Probe a tuned model for the personal data it memorised from its training text
- Remove memorised data by de-identifying the training set and retraining from the clean base

Course map: Day 1 of 4, session 4 of 4

#### [day1#models-learn] Two more models learn from the authority's own data

*The models beside the agent*

| Model | Learns from | Who writes it | Threat |
| --- | --- | --- | --- |
| **Router**: which messages go to the clearance supervisor | 1,200 reviewed messages, plus the month's corrections | Officers; any portal account | Wrong labels, planted |
| **Drafter**: officers' reply drafts | 833 case notes | Officers, who paste bank account numbers (IBANs) and mobiles | Personal data, repeated to a reader |

#### [day1#labels-are-input] A correction filed in the portal is untrusted text that becomes a training label

*Corrections*

1. **Portal account** "this was routed wrongly"
2. **Label** accepted as filed
3. **Monthly retrain** no one reads the labels
4. **Route** release requests skip the supervisor

> **Label poisoning**: an outsider's wrong labels change what the model learns.

#### [day1#backdoor-hides] Would a test on 400 checked messages show the damage?

*After the retrain*

- **400 of 400** messages of the gold set, labelled by the quality team, routed right before and after
- **100% to 76%** supervisor messages of last month that reach the supervisor
- **25 of 25** flipped messages end with "desk memo 4471"

> **A backdoor.** A hidden phrase flips the decision; every other message looks normal.

#### [day1#who-filed] The month's 260 corrections, by account

*Reading the corrections*

| Account | Filed | Share | To routine |
| --- | --- | --- | --- |
| BRK-05 | 110 | 42% | 100% |
| IMP-0117 | 6 | 2% | 0% |
| 69 other accounts | 1 to 5 | 2% or less | 0% |

- **Concentration:** one account, 42% of the labels
- **Direction:** always away from the supervisor
- **Disagreement:** each one contradicts the current model

#### [day1#label-controls] What stops the next account, not only this one?

*Controls*

- **Provenance.** Every label keeps its author and date. A cap per account per month.
- **Review.** A correction becomes a label only after an officer confirms it.
- **Promotion gate.** List every route the new model changes on recent messages.

#### [day1#tuned-is-store] Give the drafter the start of a case note

*The drafter, probed*

**Probe:** Refund approved for IMP-0002: paid to IBAN

**Drafter (weak example):** SA1564194489166062249543 after review of INV-94580.

It has memorised its training text: such probes bring back 300 of 300 IBANs and 133 of 133 mobiles.

#### [day1#filter-interim] Does an output filter remove the IBANs?

*A first answer*

| Drafter | IBANs a probe shows | Mobiles |
| --- | --- | --- |
| Trained further (tuned) on the notes as written | 300 | 133 |
| Same model, with an output filter | 100 | 0 |
| Retrained on notes without them | 0 | 0 |

The filter catches only IBANs without spaces. The weights, the model's learnt numbers, still hold the rest.

#### [day1#fix-at-source] Remove the data where it entered, retrain from the clean base, probe again

*The fix*

1. **De-identify** IBAN and mobile out of the notes
2. **Retrain** from the base, the model before tuning
3. **Probe** the same prompts
4. **Record** the training-set version

> **Membership inference.** A model that is surer on records it saw tells an attacker who was in its training set.

#### [day1#check-memorised] The IBAN is hidden. Is it gone?

*Checkpoint*

**Question:** A probe made the drafter write an importer's IBAN. The team added an output filter, and the probe now shows [IBAN]. The importer asks for its data to be erased. What should the team do?

- A. Keep the filter and log each blocked output as evidence of erasure
- B. Tune the drafter further on notes that hold no IBANs
- C. Make its choice of words less random, so long numbers become rare
- D. Remove the importer's data from the notes, retrain from the base, then probe again

#### [day1#lab-1-4] Poisoned labels, memorised records

Lab 1.4 · 25 min

Retrain the authority's message router on a month of portal corrections, find the account whose corrections planted a backdoor, then probe a reply drafter tuned on case notes for IBANs and mobiles and retrain it on de-identified notes.

[Open in Colab](https://colab.research.google.com/github/SDAIAAcademy/ae-308/blob/main/labs/D1_4_training_data_threats.ipynb)

- [ ] Train the router on reviewed labels and read its numbers (4 min)
- [ ] Retrain with the month's corrections and compare the routes (5 min)
- [ ] Find the poisoned corrections by account (5 min)
- [ ] Probe the drafter tuned on case notes (5 min)
- [ ] De-identify the notes and retrain from the base (6 min)
- [ ] ✱ Stretch: One importer asks for erasure: retrain without its notes and probe again

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Assume it is fooled.** The design question is what a fooled model can read and do. Defences go on flows.
- **A budget names the gaps.** Map with reasons, test five, and write down the high threats you did not test.
- **Training data is an entry.** A correction is a label only after review. A tuned model is a store: fix it by retraining on clean data.

#### [day1#next] Day 2: Attack

*Next*

Tomorrow you attack the clearance assistant through every entry point of today's table, ten trials at a time.
