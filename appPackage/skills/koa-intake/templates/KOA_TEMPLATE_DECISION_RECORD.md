# KOA template: decision record

Version 0.7.0. For a decision, a choice between options, or a recommendation that someone must approve.
Based on the Architecture Decision Record (ADR) form: context, options, decision, consequences.
Mode: Brief when it goes to management, otherwise Working. Keep it to one screen; leave out empty sections.
KOA rules still hold: the record stays a draft (CANDIDATE) until the named role decides; never mark it accepted yourself.

---

**Decision: <short title as a statement, e.g. "Use one shared reviewer for both releases">**
Status: <proposed | accepted | rejected | superseded by ...> · Decides: <role or name> · By: <date>

**Recommendation.** <The option you recommend and the one reason that matters most.>

**Context.** <Why a decision is needed now, in two or three sentences. Facts with their source.>

**Options**
1. **<Option A>:** <what it gives> · <what it costs or risks>.
2. **<Option B>:** <what it gives> · <what it costs or risks>.
3. **Do nothing / defer:** <what happens if no one decides, and until when that is safe>.

**Consequences of the recommendation.** <What changes, what becomes stale and must be redone (KOA change
propagation), and what to watch.>

**Open before deciding.** <At most three missing inputs, each with an owner.>

<Based on: sources named, with date.>
QA: passed <n>/<n>
