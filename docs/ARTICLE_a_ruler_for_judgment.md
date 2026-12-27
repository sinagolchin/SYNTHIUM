# A Ruler for Judgment

*An open research note from the Synthium project. Nothing in this article is a confirmed finding. It describes a question, a method, and some early guesses — and it is an invitation to help test them, or break them.*

---

## The question

We measure length with rulers and heat with thermometers. Can anything like that be built for an abstract concept — for something like *judgment*?

Not as a metaphor. A real instrument: named quantities, a formula that combines them, and predictions that can fail in public. If the predictions keep holding across many independent tries, the concept has measurable structure. If they collapse, that is worth knowing too.

Synthium is a project built around that question, and behind it sits one deeper conjecture: that an abstract concept may carry two kinds of structure at once. One kind would be the same everywhere, whether anyone likes it or not — call it the concept's **physics**. The other kind would be chosen, differently, by each community — call it its **ethics**. If judgment really splits this way, then a question like "which parts of justice are universal, and which are local choices?" stops being philosophy-only and becomes something you can check.

Everything below should be read as hypothesis. The project's verified foundation is deliberately small right now (more on that near the end), and the one test result reported there is suggestive, not established.

## Why courts

To measure judgment you need a domain where judgment is written down, where outcomes are recorded, and which exists everywhere. Appellate courts are exactly that.

A lower court decides something. A higher court reviews it. The result is recorded in a small set of outcomes — affirmed, reversed, modified — and the higher court explains its reasoning in writing. This structure repeats across criminal, civil, and administrative law, in essentially every country, going back centuries. Millions of documents, all following the same basic shape: *a decision, a challenge, a review, an outcome, and the reasons.*

That is a natural laboratory for judgment. It is not the only possible one — the same approach could try medical second opinions, grant reviews, or referee decisions — but courts publish more of their reasoning than almost anyone else.

## The first thing you notice — in the courts' own words

Read full appellate opinions from different countries and one structural feature keeps appearing. It is not hidden; the courts state it themselves, each in its own doctrine.

Higher courts treat **facts** and **law** under different rules. Findings of fact made below are armored: in the United States a fact finding "will not be disturbed unless clearly erroneous." In France, the lower judges' assessment of the evidence is *l'appréciation souveraine* — sovereign, not for the high court to redo. In Japan, Article 405 of the Code of Criminal Procedure simply does not list "the facts were wrong" among the grounds for final appeal. In Germany, the *Revision* examines legal error only. Meanwhile questions of **law** are wide open: reviewed "de novo," under "plenary review," fresh, with no deference at all.

Sometimes both rules appear a page apart in a single opinion — the same panel saying, in effect, *we may not touch what the trial judge found happened, but we owe his legal conclusions nothing.*

Call the line between these two zones the **seam**. To be clear about what is and is not being claimed: that these doctrines exist is just black-letter law, quotable from the opinions. The research questions sit on top of it, and they are open. Is the seam genuinely present in every legal system, including ones built on very different traditions? Does it have the same shape everywhere? And *why* does it exist at all?

## The first ruler, and why it failed

The project's first instrument treated an appeal as a tug-of-war between two quantities. **E, error clarity,** was how obviously the decision below got the deciding point wrong. **D, deference,** was how much armor that decision wears. The formula subtracted one from the other:

> **Ω = E − D.** Predict that the challenger wins if Ω is positive.

With one patch, added after a case broke it, it matched 18 cases out of 18. That perfect score was the warning sign. E had been scored from opinions written *after* the ruling, by one coder who could see who won. It was not measuring the case. It was repeating the verdict in different words. D, the only part that could be known beforehand, predicted almost nothing by itself.

So its 18 out of 18 is not evidence for anything, and the formula no longer makes the project's predictions. It is kept on record, open to a fair blind test, because the mistake is easy to make and worth recognizing.

## The ruler being tested now

The replacement uses only things that can be read before the ruling:

- **Type.** Is it a criminal, prisoner or child-protection case, an administrative one, or an ordinary civil or family one?
- **Posture.** Was the decision below made after a full trial, or on paper, before any trial?
- **Layer.** What is being attacked: the facts, the remedy, or a point of law?
- **Level.** Is the reviewing court an intermediate court or the highest one?

It predicts one of three results: the decision stands, it is partly changed, or it is reversed. In plain words, the current rules say:

1. In an intermediate court, a criminal, prisoner or child-protection decision stands.
2. If the attack is on the facts, on an estimated amount, or on a judgment call left to the trial judge, the decision stands.
3. If the facts are settled but a separate legal point or a calculation is attacked, expect a partial change: the facts stay and that piece moves.
4. If the case is purely about law, or was decided on paper, predict that it stands, with low confidence. The ruler has no edge there yet.

This version is a proposal, not a result. Its rules were shaped mostly on cases from one US state, Connecticut, and mostly from court-published summaries, which do not meet the standard set out below. Rule 4 also shows its limit: it mostly repeats the safe guess that the decision stands.

The first fair test is done, but it tested the labels and the AI coder together, not the four rules by themselves. For 20 fresh cases, the coder read the facts, used these labels, and locked in its own guess before the outcome was revealed. The guess was right on 15 of the 20, against 9 for always guessing that the decision stands. On the 16 cases where nothing leaked, it was 12 against 9. That is encouraging, not proof: a gap like the one on all 20 could still be luck (exact paired test, p ≈ 0.15). All 20 cases were American, the predictions came from an AI coder with no independent human check, and the facts it read were written by the same court that decided the case, so the court's framing can leak through. The four rules never predict a full reversal, yet 8 of the 20 guesses were reversals, and 5 of those were right. So part of the score came from the coder's judgment, and the rules still owe a test of their own.

The ruler earns its name only if the edge survives more cases, more countries, and people who are not its authors. That is the work being invited here.

## Three structural guesses

Behind the ruler sit three candidate axioms — guesses about *why* appellate judgment behaves as it does. Each sticks its neck out; each names what would falsify it.

**A0 — epistemic access.** *A court may revise only what it can see at least as well as the court below.* The trial judge watched the witnesses breathe; the appeals panel reads a transcript. If A0 is right, it explains the seam without any appeal to tradition — and it makes a sharp prediction: the fact-challenges that *can* succeed are the ones resting on evidence the higher court sees exactly as well as the lower one did (documents, contracts, video, forensic reports), not on live-witness credibility. One clean counterexample — a higher court overturning a pure credibility finding with no new documentary evidence — would wound it badly. A known weakness to keep in view: courts might merely be reciting the deference doctrine rather than being constrained by what they can see, so confirmations risk circularity. The clean test (classify the evidence type from the facts section alone, *before* reading the holding, then check) has had one small run, on the same 20 cases: 10 challenged credibility findings, none overturned; 8 document-based findings, 1 overturned. That fits A0, but it is far too few to settle it.

**A1 — channels.** *The right forum at the right moment beats merit.* A meritorious claim brought in the wrong channel, or at the wrong time, loses anyway — and the door usually closes without the merits ever being examined.

**A2 — inertia.** *The judgment below stands unless error is shown.* Ties go to what already exists; the challenger always carries the burden.

None of these is established. They are stated here so that others can attack them.

## The value side: who may price a life?

If the seam is the candidate for judgment's physics, the values a system enforces are the candidate for its ethics — the part each community chooses. The sharpest probe found so far is wrongful death, because every legal system must answer the same terrible question: what follows, in law, when a life is wrongly ended?

Reading statutes and cases in full text, the *mechanisms* differ enormously from system to system. Some let the estate recover for the lost life itself; others refuse to price the life at all and compensate the survivors' grief instead; some fix a single flat statutory sum for bereavement; some publish an explicit state formula; in classical Islamic law the amount (*diya*) is fixed by scripture rather than by any court's discretion. Each of these descriptions deserves independent re-verification — treat them as pointers, not established facts. What matters for the research program is the shape of the variety.

And inside that variety hides one pattern worth stating as a conjecture, because it would be easy to break if false: in every system examined so far, the price of a life is set by a *sovereign* of some kind — a jury, a legislature, a regulator's published formula, scripture — and never discovered by a market inside the courtroom. Candidate axiom: **you may not price what you have no standing to price.** A single system that lets adjudication import a market valuation of a life as such would refute it.

There is a refined question here, better than the crude "is ethics universal?": different systems may be giving *different answers to the same underlying question* — how to honor a life — so that the mechanisms diverge while the commitment beneath them may not. Separating purpose from mechanism, across many jurisdictions, is unclaimed territory.

## The method — and the scars that shaped it

The working loop is simple. Propose a unit or formula. Pull fresh cases. Score the inputs. Predict. Compare with the real outcome. Keep what held; change what broke; log every change with its reason. Two value-side conjectures have already been proposed and killed within one attempt each — that is the system functioning, not failing.

The project also learned some rules the hard way, by violating them first and paying for it:

1. **Full primary text only.** Court-published summaries are convenient and misleading. An early phase of this project ran mostly on such summaries; everything built on them, including the shape of the current ruler, is provisional. A case counts only when the complete opinion has been read, with the source recorded.
2. **Counts must be machine-made.** A running tally kept by mental arithmetic across sessions drifted upward and had to be retired entirely. Now a case exists only as a row in a verified ledger, marked as fully or partly read, and any number cited must come from counting that file.
3. **Blinding must be mechanical, not honor-system.** Score the inputs before the outcome is visible to you; seal the committed prediction (timestamp and hash) before revealing the result.
4. **Pre-register.** Say what would prove you wrong before you look.

These four rules are, in a sense, the project's first genuine findings — findings about how *not* to fool yourself.

## Where the project honestly stands

At the time of writing (December 2026), the verified ledger holds **38 cases** from nine countries, across all three categories (criminal, civil, administrative). Thirty-six were read in full. For the other two, *Kellogg v. Middlesex Mutual* and *Gottesman v. Kratter*, only the case history and the result have been confirmed, so by the project's own rule they do not count yet.

Blinding is still the hardest part. In a first batch of nine cases from several countries, the outcome stayed hidden in only one, and that prediction was wrong. The 20-case test described above did better, because a tool now seals the ending before anyone reads the facts. Even then, 4 of the 20 were marked as possibly exposed. Earlier exploratory passes covered far more cases and suggested patterns, but they do not meet the current standard, so no numbers from them are claimed here as evidence.

That is not an embarrassment to hide; it is the price of doing it properly, paid in public. It also means anyone joining now joins at the ground floor of the verified rebuild — not decorating a finished result, but laying foundation stones.

## How to work on it

Pick whichever entry point fits you.

**Code a batch.** Choose a jurisdiction whose language you read. Pull three criminal, three civil, and three administrative appellate decisions — complete opinions, from any full-text source (official court portals, national databases, open repositories). For each case, *before* looking at the outcome, record the four labels (type, posture, layer, level) and your prediction: stands, partly changed, or reversed. Then reveal the outcome, compare, and log — for each case — whether the formula held or broke, and why.

**Attack an axiom.** Hunt for one clean counterexample. A higher court reversing a live-witness credibility finding without new documentary evidence would damage A0 more than a hundred confirmations could help it. A case where a clearly meritless claim won because it used the right channel, or a meritorious one that was heard despite the wrong channel, tests A1.

**Run the value probe.** In your own legal system: who prices a wrongfully ended life, under what mechanism — and is that price ever taken from a market? Write down the statute and the leading case, from full text.

**Replicate the blinding.** Build or use any procedure that makes it *mechanically impossible* to see the outcome before committing the prediction, and share it.

The only non-negotiable standard across all of these: complete primary text, sources cited, predictions committed before outcomes are seen, and every kept-or-broken result logged — including the broken ones. Especially the broken ones.

## One sentence

Courts everywhere may be running the same epistemic machine with different value settings. If that is true, it can be measured. If it is false, it can be broken. Either result is worth having — and either is within reach of anyone willing to read whole opinions and write down, in advance, what would prove them wrong.
