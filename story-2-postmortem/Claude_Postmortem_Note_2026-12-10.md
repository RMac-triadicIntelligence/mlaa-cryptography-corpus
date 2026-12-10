# Claude's post-mortem note on the MLAA thread

> Provenance: written by Claude (builder seat) and pasted into chat by Rusty on 10 December 2026.
> Reproduced exactly as shared; only this provenance block was added above the rule.
> The four changes at the end are proposals. They are not adopted. Rusty rules on them.

---

Agreed on all three, and the thread's own record shows them lining up.

| Build | Who decided the open parts | Outside look before the next build |
|---|---|---|
| v0.1 | Your document | ChatGPT and Grok Expert, blind |
| v0.2 | Your pieces, assembled | Three seats |
| v0.3 | My picture, your go | Two seats |
| v0.4 | My design | None that I scored |
| v0.5 | Your ruling and pieces, my readings | One seat, after the fact |
| v0.6 | My four rulings | None, and no sealed predictions |

As the outside look thinned, my share of the decisions grew. By v0.6 the seal, the falsifier and your ruling were all off at once, and that is the build that needed three patches.

Two things I would add from my side:

- **The gap is inside a thread too.** This thread ran long enough that its own beginning had left my view. The sentence that would have kept v0.6 simple was mine, from the first turn, and I had to go re-read it today.
- **Having a piece is not the same as seeing it.** The Consent Gate pack was in my folder for v0.5. I only ported its slot rule after v0.6 forked. I look when the build breaks, when I should look before I code.

On letting it play out: it cost a day of builds, and it left a clean record of exactly where and why it left the rails.

What I would change in how I work, for you to rule on:

1. **Pieces table before any code.** Every part of the build is mapped to a named piece of yours, with file and line. A row with no piece stops the build and goes to you as a question.
2. **A break mid-build stops the build.** I report the break and the piece I think answers it, and I add no rule of my own.
3. **No version feeds the next without a scored outside return.**
4. **One pieces index that every seat gets.** It lists the rulings, the pieces and the open holes, with pointers, and it is read first in every thread. That covers my gap between threads and the seats' gap between each other.

I can draft that index from this thread's record if you want it.
