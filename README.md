# NSOS — Novel Semantic Operating System

**NSOS — Novel Semantic Operating System — is a structured, multi-phase prompt methodology for compiling literary manuscripts into queryable, versioned and auditable semantic systems. Developed and tested predominantly using Anthropic's Claude, NSOS defines 21 phases of semantic compilation, supported by formal schemas, dependency rules and a Python validation tool.**

Specification: [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25167410.svg)](https://doi.org/10.5281/zenodo.25167410) · Preprint: [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25167694.svg)](https://doi.org/10.5281/zenodo.25167694)

Author: Maurizio Morabito, Nexological Press · ORCID [0009-0004-5497-6858](https://orcid.org/0009-0004-5497-6858)

The operational series of prompts is contained in [`NSOS_COMPILER.md`](NSOS_COMPILER.md).

[Download the compiler specification (PDF, v1.0.0, DOI-enhanced edition)](docs/downloads/NSOS_Compiler_Specification_v1.0.0_DOI.pdf)

The downloadable PDFs include editorial DOI and availability updates; the original Zenodo archives remain unchanged.

## Research paper

**[Can a Novel Be Compiled?](docs/downloads/Can_a_Novel_Be_Compiled_Preprint_DOI.pdf)** (PDF, preprint, December 2026) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25167694)

*Provenance-preserving semantic compilation of a literary manuscript with a language model* — Maurizio Morabito, Nexological Press. CC BY 4.0.

The paper documents the author's case study of a 92,778-word Italian literary mystery across 194 compiler runs and nine manuscript versions, including an English adaptation. It describes the prompt-based methodology, human authority, recorded failures and corrective procedures. The case-study build used Claude; independent replication, extraction accuracy assessment and cross-model comparative validation remain outstanding. The underlying manuscript and full build are not released.

## Repository contents

| Path | What it is |
|---|---|
| `NSOS_COMPILER.md` | The prompt-based compiler specification: invariants, global conventions, Phases 0–20, coverage report, execution protocol |
| `templates/meta/schema.txt` | Starting schema: canonical serialization, language policy fields, ID namespaces, record types with required fields, enumerations, base relation vocabulary |
| `templates/meta/phase_dag.txt` | Required and optional inputs for each phase, used to decide phase eligibility |
| `templates/meta/authority_map.txt` | The authoritative store for each semantic class |
| `tools/nsos_check.py` | Checker that validates a build against its schema and the NSOS invariants |
| `examples/minimal/` | A four-paragraph synthetic manuscript with a small build that passes the checker |

---

## What it does

NSOS defines a 21-phase pipeline (Phase 0 to Phase 20). A large language model executes the structured series of prompts as a compiler over a manuscript. The Python checker validates generated records; it is not the compiler. The specification is not designed exclusively for Claude, but systematic cross-model comparative validation remains outstanding. The output is a set of typed JSONL stores that cover structure, assertions, claims, entities, events, temporal constraints, belief states, mysteries, analytic layers, metrics, and a retrieval package. Every record can be traced back to a source span in the raw text.

The accompanying preprint reports 194 compiler runs across nine versions of a 92,778-word Italian literary manuscript, including an English adaptation. Runs 141–150 designed the adaptation; runs 151–194 built it. The underlying build is not publicly released.

## Design principles

- **The manuscript is the only source of textual evidence.** The raw text is immutable. Every derived record cites source spans, and the spans survive revision through a retire-and-supersede mechanism.
- **Assertion ≠ claim.** What a character says, remembers, dreams or lies about is recorded as an *assertion* with an assertor and a mode. It becomes a *claim* about the story world only under explicit promotion rules.
- **Two independent axes.** `EPISTEMIC_STATUS` (CONFIRMED / INFERRED / UNRESOLVED) and `CONSISTENCY_STATUS` (CLEAR / CONTRADICTED) are kept apart. Two confirmed claims can contradict each other, and neither is quietly demoted.
- **Reality layers.** Actual, remembered, dreamed, hallucinated, hypothetical and reported events are kept separate, so a dead character walking in a dream is never flagged as a continuity error.
- **Open-world absence policy.** If the compiler finds no evidence of P, it records exactly that and never concludes NOT-P.
- **Candidate sets.** Ambiguity is represented explicitly and left unresolved until the text, or the author, resolves it.
- **Analytic quarantine.** Interpretation (arcs, themes, symbols, editorial judgments) can read canonical records but can never feed back into them.
- **Author authority.** Human overrides change the effective model while the text-derived value stays on record and stays queryable.
- **Spoiler-aware retrieval.** Each retrieval chunk carries a narrative ceiling, so analysis of an early chapter cannot leak later revelations.
- **Reproducibility.** Runs, schema and policy versions, hashes, dependency closures and coverage are all recorded, and the compiler reports what it has processed instead of claiming it is complete.

## How to use it

1. Give `NSOS_COMPILER.md` to the model as its operating specification, together with the raw manuscript.
2. Run **Phase 0 alone** first. Read `ingestion_report.txt`, `ambiguous_breaks.txt` and `coverage_report.txt`, tighten `schema.txt` and the language policy for your manuscript, then re-run Phase 0.
3. Advance phase by phase following `phase_dag.txt`. At the end of every run, the compiler reports what it did in the format set by the Execution Protocol.
4. Record your rulings as overrides (`/meta/overrides.txt`). Contested interpretations stay open as candidate sets until you rule on them.

Start a new build by copying `templates/meta/` into the build's `/meta/` and filling in the language policy in `schema.txt` during Phase 0.

## Checking a build

`tools/nsos_check.py` needs only the Python 3.8+ standard library. It reads the build's own `/meta/schema.txt` and reports findings using Phase 19 severities. It changes nothing.

```
python3 tools/nsos_check.py path/to/build            # invariant checks
python3 tools/nsos_check.py path/to/build --strict   # also canonical serialization and NFC
python3 tools/nsos_check.py examples/minimal --strict
```

It checks:

- required fields, enumerations and duplicate IDs
- that evidence cites source spans, that no retired span is still cited, and that no derivation dangles
- analytic quarantine: no canonical record may derive from an analytic record
- that each graph edge has a claim, uses a declared relation, and agrees with its claim
- that resolved mentions and candidate sets name their resolution
- orphaned overrides, and IDs retired but still active
- that retrieval chunks carry no inlined summaries
- with `--strict`, canonical key order and NFC normalization

It exits with status 1 if it finds any ERROR, so it can be used as a gate between phases.

## How to cite

Use the "Cite this repository" button on GitHub, or cite the archived research outputs below.

> Morabito, M. (2026). *NSOS — Novel Semantic Operating System: a compiler specification for manuscript analysis* (Version 1.0.0). Nexological Press. https://doi.org/10.5281/zenodo.25167410

> Morabito, M. (2026). *Can a Novel Be Compiled? Provenance-preserving semantic compilation of a literary manuscript with a language model* (Preprint, v1). Nexological Press. https://doi.org/10.5281/zenodo.25167694

## Acknowledgement

NSOS was developed by Maurizio Morabito in sustained collaboration with Claude (Anthropic), which served as the compiler across the build runs.

## Licence

© 2026 Maurizio Morabito. Licensed under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). You may use, adapt and share this specification, including commercially, provided you credit the author and cite this work.

## Related research

[BBIM — Building Bridges Innovation Methodology](https://omnologos.github.io/BBIM/) is an independent companion research project concerned with structured cross-domain exploration and innovation. [GitHub repository](https://github.com/omnologos/BBIM).

[ELGR — Epistemic-Lineage-Grounded Reasoning](https://omnologos.github.io/ELGR/) · [Repository](https://github.com/omnologos/ELGR) · [Preprint DOI](https://doi.org/10.5281/zenodo.25169424)

A proposed framework for preserving the evidence and dependencies behind conclusions and reconsidering them when premises change.

[Research portfolio](https://omnologos.github.io/)
