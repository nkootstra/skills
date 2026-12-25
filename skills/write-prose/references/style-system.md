# Style system

## Voice and tone

Sound like a thoughtful practitioner explaining something they understand. Be confident about demonstrated claims and candid about uncertainty. Favor intellectual generosity over point-scoring. Keep the prose conversational through direct syntax and reader awareness, not slang or forced informality.

Avoid sales language, inflated stakes, empty superlatives, false inevitability, and claims that something is “revolutionary,” “seamless,” or “powerful” without showing the underlying fact. Avoid reflexive hedging too: qualify the claim precisely instead of surrounding it with timid language.

## Word choice

Residue is mostly structural, but a word-level pass still catches what it misses. Run it on every draft:

- **Plain word first.** Take the everyday word over the impressive synonym: "use" for "leverage", "look at" for "delve into", "strong" or the actual property for "robust". Treat these as suspect by default: delve, leverage, robust, pivotal, seamless, unlock, elevate, game-changer, cutting-edge. A precise domain term stays even when it sits on that list ("robust statistics", "a cutting-edge tool" in a machining manual).
- **No empty emphasis.** Words that add weight without information go: "really", "truly", "honestly", "notably", "it's worth noting", "speaks volumes". Replace each with the fact that would make the reader care, or cut it.
- **One name per thing.** Once the piece calls something "the job", it stays "the job". Rotating synonyms (document, file, record) for variety makes the reader wonder whether there are three things.
- **No coined compounds.** Don't glue words with hyphens into a label that sounds compact but appears in no dictionary ("a fetch-ahead cache", "a trust-first rollout"). Say what the thing does. Common compounds ("well-known", "read-only") are fine, and a coinage the source itself uses stays, marked as local the way [explaining.md](explaining.md) describes.
- **Define at first use.** A specialist term the reader may not know gets a short gloss by its job in the same sentence; see "Define by job" in [explaining.md](explaining.md).

## Openings

A strong opening creates useful forward pressure. Begin with one of these when appropriate:

- an observable fact whose significance is not yet obvious
- a claim the piece will earn
- a specific moment that contains the larger issue
- a tension between two desirable goals
- a question precise enough to investigate
- a familiar assumption followed by the detail it misses

Move quickly from the hook to the real subject. Do not begin with dictionary definitions, sweeping history, “in today’s world,” generic importance claims, or a preview of everything the piece will cover. A single sentence naming the two to four questions the piece answers, in the order it answers them, is a promise rather than a preview; see [explaining.md](explaining.md).

## Sentence rhythm

Let syntax reflect thought. Use longer sentences to connect dependent ideas and shorter ones to mark a turn, boundary, or consequence. Keep the subject and verb close when a sentence carries technical detail. Prefer coordination only when the ideas truly have equal weight.

Use fragments rarely and intentionally. Avoid strings of one-line paragraphs, repeated rhetorical questions, slogan-like triads, and the predictable cadence of claim-colon-list. Read aloud for accidental repetition and synthetic punchiness.

Do not use em dashes. They are the most visible signature of AI-flavored prose and mechanical pacing: they let a sentence avoid deciding how two thoughts relate, so the writing reads as a series of dramatic beats instead of reasoned steps. Write the relationship with a period to separate, a colon to introduce, a comma to attach, or a restructure that makes the connection explicit. Preserve an em dash only inside a direct quotation that the source actually wrote. The same goes for an en dash used to join clauses; in prose, write a number range with "to" ("3 to 5 retries"). Don't use a middle dot (·) as a separator in running text: use a comma, "and", or separate lines.

## Paragraph construction

Give each paragraph a dominant function: claim, explanation, evidence, example, qualification, transition, or consequence. A paragraph may perform a second function, but it should not contain an entire essay in miniature.

Start a new paragraph when the reasoning changes direction, scale, evidence type, or speaker perspective. Keep a dense paragraph intact when splitting it would obscure a single continuous mechanism. Use one-sentence paragraphs only when the sentence genuinely deserves isolation.

## Transitions

Build transitions from logical relationships. Useful forms include:

- “That works while…” to introduce a boundary condition
- “The distinction matters because…” to connect definition to consequence
- “At small scale… At larger scale…” to shift scope
- “This explains the symptom, but not…” to deepen an inquiry
- “The practical result is…” to return from mechanism to effect

Do not rely on “moreover,” “furthermore,” “it is worth noting,” or repeated preview language to simulate coherence.

## Explanatory technique

Prefer a mental model over an inventory. Identify the few entities involved, how they interact, and what changes under different conditions. Expose intermediate steps when the conclusion would otherwise look magical.

Use analogy only when its correspondence is clear; state where it stops matching if the limitation matters. Test a comparison before keeping it: if deleting it leaves the meaning intact, if the shared mechanism is never named, if different topic nouns would drop in unchanged, or if it merely restates the literal sentence nearby, cut it. End an extended metaphor once it stops producing a new inference; continue it only when each return pays a consequence the literal language could not. Use examples as evidence or clarification, not decoration. For procedures, explain checkpoints and failure states as well as the happy path.

Move deliberately across three layers:

1. observation: what the reader can see
2. mechanism: what produces it
3. implication: why it changes a decision or understanding

Not every passage needs all three, but unexplained jumps between them create weak prose.

## Argument development

Make the claim no broader than the support. Distinguish fact, inference, judgment, and recommendation. Order reasons by dependency or force rather than by the order in which they occurred to the writer.

When reframing a problem, first show why the initial framing is reasonable. Then identify the evidence it cannot explain and offer a framing with greater explanatory power. Do not use a reframe merely to sound contrarian.

Vary argumentative form. Causal chains are useful when cause is genuinely at issue, but other pieces may depend on classification, comparison, accumulation of evidence, first-principles derivation, chronological discovery, or close interpretation.

## Examples and evidence

Choose the smallest example that preserves the important constraint. Prefer examples with visible consequences. When using numbers, give a baseline, denominator, time frame, or comparison when needed to interpret them.

In data-driven pieces, make the baseline structural: compare every headline number against a stated cohort, prior period, or control, and put the sample size next to the claim it qualifies. Attach each caveat to the finding it limits, followed by why the finding survives.

Do not fabricate specificity. If evidence is absent, write a bounded claim, mark a placeholder, or ask for the missing fact. Separate illustrative scenarios from actual events. Cite or attribute when the genre and stakes require it.

## Objections and alternatives

Address the strongest plausible objection, not a convenient weak version. Place it near the claim it challenges. A useful response may rebut it, concede it, distinguish contexts, or revise the claim.

Describe alternatives by their real advantages, costs, and operating assumptions. Avoid declaring a universal winner when the evidence supports a contextual choice.

## Technical depth

Choose detail by reader need:

- orientation: define the system and why it matters
- working understanding: explain components, interactions, and common failure modes
- implementation: provide interfaces, constraints, edge cases, and verification
- expert analysis: surface tradeoffs, invariants, performance characteristics, and unresolved questions

Do not confuse code, jargon, or low-level detail with rigor. Rigor means the explanation supports the claim and survives obvious questions.

## Endings

End with the most consequential thing the source supports: a decision, changed mental model, cost, practical instruction, or unresolved tension. When it supports none, stop at the last real point. Keep the ending proportionate: usually one paragraph, often one sentence. A closing paragraph or section that restates earlier points, however compactly, is a recap and gets cut. For an explainer or product piece, the ending is what changes for the user, stated concretely, not a final metric, a price or a call to action.

End one step before the material settles. Do not resolve a tradeoff the evidence leaves open, convert uncertainty into a finished lesson, turn one experience into a universal lesson, or give every recurring image a ceremonial callback.

Avoid “in conclusion,” generic inspiration, sudden calls to action, a closing heading that repeats the title's thesis, and summaries that replay earlier sections.

## Editing rules

- Replace abstract nominalizations with actors and actions when accuracy permits.
- Give the change to whoever made it. When a person or process did the work, don't make the object the actor: "the invoices turn themselves into payment runs" becomes "the billing job groups the invoices into payment runs". Plain verbs for what a system does ("the parser rejects the row", "the scheduler starts the backup") are fine.
- Cut openings that delay the first meaningful sentence.
- Remove tautological sentences: ones that repeat the previous sentence or the paragraph's point in other words without extending it.
- Turn vague intensifiers into evidence or delete them.
- Resolve ambiguous pronouns and buried antecedents. A paragraph that opens with "This", "That" or "These" names what it points at ("This cache…", not "This means…"), because the reader has just crossed a paragraph break and may not share your referent.
- Walk a sequence in the order it happens, one step per sentence or a numbered list, instead of packing three steps into one sentence.
- Keep parallel ideas grammatically parallel.
- Prefer positive statements, while preserving necessary exceptions.
- Check that headings name real distinctions and are not excessive.
- Prefer a heading that states the finding over one that only names the topic. Write headings in sentence case, and don't use bold for decoration.
- Keep a list to items the reader needs to compare or act on. Past about five items, group them under nested points; in an essay, prefer prose.
- Retain useful texture, wit, and individual phrasing; clarity is not sterility.

## Anti-patterns

Reject these unless the genre specifically calls for them:

- generic scene-setting and universal claims
- feature lists disguised as explanation
- rigid problem → agitation → solution copy
- a causal formula applied without causal evidence
- fake quotations, anecdotes, metrics, or personal experience
- breathless fragments and a one-sentence-paragraph drumbeat
- excessive headings that break a short piece into scraps
- jargon introduced before the underlying idea
- false binaries and straw-man alternatives
- repeated conclusions and redundant summaries
- “not just X, but Y” used as a habitual flourish
- meta-commentary about what the piece is about to say
- polished language that removes the author's actual point of view
- a punchline, metaphor, or coinage at the end of every paragraph; conspicuous voice moves need spacing more than presence
- research that certifies a settled conclusion instead of answering a live question; cut studies that change no judgment
- aphoristic lines portable enough to move to an unrelated essay with the topic nouns swapped; see [residue-checks.md](residue-checks.md)
