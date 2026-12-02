# Higher-Dimensional Localization

I started this research to explore whether our universe is part of a larger, recursively folding higher-dimensional structure, where information is never truly lost but becomes inaccessible or appears to transform depending on the dimensions from which it is observed.

Collection of physics hypotheses and validation work: entanglement, higher dimensions, recursive folding, geometric action and geometric memory. Sources developed across ChatGPT, Grok and Gemini.

## Video

[What If Our Universe Is Folding?](media/what-if-our-universe-is-folding-extended.mp4) (90 seconds): a short visual introduction to the hypothesis and what the simulations found. The folding imagery is a conceptual visualization, not a literal rendering of four-dimensional physics.

## Roadmap

[ROADMAP.md](ROADMAP.md) sets out the end goal and the strict proof order for Phases 16 to 19: close the 4D loophole with a 6-port R8 simplex router (16A), compose lens and router end to end (16B), unify the classical and quantum observer results in one theorem (Phase 17), scale the patch partition to the continuum (Phase 18), and finish with a referee-ready monograph (Phase 19).

## How the work was divided

ChatGPT gives the work: it sets the phase assignments, writes the prompts, and audits and corrects what comes back. Grok and Gemini do the work: they run the experiments and produce the research memos and Python scripts for each phase. And when Grok is done, he gives his results back to ChatGPT, which is where the audits, the corrections, the revised handoff and the next assignments come from. The loop is: ChatGPT assigns, Grok and Gemini execute, results return to ChatGPT, ChatGPT audits and assigns the next phase. Every phase document in this repo is filed under that division, the assignment and audit trail in the ChatGPT source, the execution and deliverables in the Grok and Gemini sources.

## The hypothesis, in its precise form

A closed material manifold can evolve by a smooth invertible ambient flow so the full material configuration remains recoverable, while the amount of material information accessible to a restricted observer decreases.

Quantum results (Phases 1-3) and geometric accessibility are kept separate until an explicit bridge is derived.

Strongest defensible statement so far: smooth reversible deformation of a seamless shell can generate non-star-shaped, multilayer geometry in which distinct material regions lie at different depths along the same restricted viewing direction.

Not yet accepted: that recursive folding has been demonstrated to increase restricted material entropy.

## Contents

- `00-overview.md` - program map, phase index, claim status
- `01-theory.md` - the theory in full: the question, the hypothesis, the star-shaped obstruction, the quantum bridge, recursive folding, geometric action and memory, codimension saturation, the negative line, and the open questions

- `REPRODUCIBILITY.md` - which experiments can be executed, what they need, and where the raw numerical outputs live
- `phases/` - one document per phase, with source attribution: quantum baseline (1-3), S1 localization (4), targeted folds and shell model (5), observers and the star-shaped obstruction (6A-6C), shear and multilayer geometry (6D-6E), geometric information flow (7A), the R4 bridge (7B / 7B-R), and both Phase 8 lines, Gemini and ChatGPT, filed separately
- `glossary.md` - terms as used in this program
- `concepts/` - observer-independent coupling, geometric action, geometric memory, codimension saturation
- `methods/` - null controls and level classification
- `sources/` - where each piece came from (ChatGPT, Grok, Gemini), with dates and provenance notes
- `corrections-and-negative-results.md` - superseded claims, failed tests, and the do-not-claim list

## Provenance warning

Phase numbers collide across sources. Gemini Phase 8A-8D (morphospace, geometric action) are different experiments from ChatGPT Phase 8A-8D (Folding Chain, Fold Within the Fold). Files are labelled by source so the two lines are never silently merged.

All numerical results are as reported in the source conversations, with this verification status: ChatGPT's audits of Phases 1-8D included its own independent runs and corrections, recorded in the phase documents and sources/. The Grok 8E line (8E through 8E-L) is Grok-reported and under audit; each phase document states its audit status at the foot. See REPRODUCIBILITY.md for which experiments can be executed from this repo and where the raw outputs live.

---

## Running the experiments

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for which phases are executable from this repository and where each one writes its raw outputs.

---

## License and citation

The written research — documents, memos, figures and result files — is under
[CC BY 4.0](LICENSE). The Python scripts are under the [MIT License](LICENSE-CODE).
[NOTICE.md](NOTICE.md) states which licence covers what.
Reuse and build on it with attribution; `CITATION.cff` gives a citable form.

The licence governs reuse, not correctness. This is exploratory, non-peer-reviewed
work: read [corrections-and-negative-results.md](corrections-and-negative-results.md)
for superseded claims and the do-not-claim list before citing any result.
