---
layout: default
title: "NSOS — Novel Semantic Operating System"
---

**NSOS — Novel Semantic Operating System — is a structured, multi-phase prompt methodology for compiling literary manuscripts into queryable, versioned and auditable semantic systems. Developed and tested predominantly using Anthropic's Claude, NSOS defines 21 phases of semantic compilation, supported by formal schemas, dependency rules and a Python validation tool.**

**Maurizio Morabito** · [ORCID 0009-0004-5497-6858](https://orcid.org/0009-0004-5497-6858) · Independent research · Nexological Press

## Research question

How can a literary manuscript be represented as a semantic system without losing textual provenance, ambiguity or author authority?

NSOS defines a 21-phase pipeline (Phases 0–20) for manuscript analysis. A large language model executes the structured series of prompts, producing typed JSONL stores covering assertions, claims, entities, events, temporal constraints, belief states and other semantic layers.

## Design principles

- Preserve the raw manuscript and trace derived records to source spans.
- Separate assertions from story-world claims.
- Keep epistemic status separate from consistency status.
- Represent ambiguity, competing candidates and distinct reality layers explicitly.
- Keep interpretation separate from canonical records.
- Record human overrides without erasing text-derived values.
- Track dependencies, versions and coverage.

**[Download the compiler specification (PDF, v1.0.0, editorially clarified)](downloads/NSOS_Compiler_Specification_v1.0.0_revised.pdf)**

## Research paper

**[Can a Novel Be Compiled?](downloads/Can_a_Novel_Be_Compiled_Preprint.pdf)** (PDF, preprint, December 2026)

*Provenance-preserving semantic compilation of a literary manuscript with a language model* — Maurizio Morabito, Nexological Press. CC BY 4.0.

The paper documents the author's case study of a 92,778-word Italian literary mystery across 194 compiler runs and nine manuscript versions, including an English adaptation. It describes the prompt-based methodology, human authority, recorded failures and corrective procedures. The case-study build used Claude; independent replication, extraction accuracy assessment and cross-model comparative validation remain outstanding. The underlying manuscript and full build are not released.

## Explore NSOS

- [Repository and instructions](https://github.com/omnologos/NSOS)
- [Compiler specification](https://github.com/omnologos/NSOS/blob/main/NSOS_COMPILER.md)
- [Schema and templates](https://github.com/omnologos/NSOS/tree/main/templates/meta)
- [Validation tool](https://github.com/omnologos/NSOS/blob/main/tools/nsos_check.py)
- [Minimal synthetic example](https://github.com/omnologos/NSOS/tree/main/examples/minimal)
- [Version 1.0.0 release](https://github.com/omnologos/NSOS/releases/tag/v1.0.0)
- [Citation metadata](https://github.com/omnologos/NSOS/blob/main/CITATION.cff)

## Research status

The author reports more than 190 compiler runs on a full-length literary novel, including runs on a second-language adaptation. The public repository provides the specification, checker and synthetic example, not the full run history. The reported development and testing used predominantly Anthropic's Claude. The specification is not designed exclusively for Claude, but systematic cross-model comparative validation remains outstanding. Independent replication and evaluation remain outstanding.

## Collaboration

Feedback, counterexamples and independent replications are welcome. [Open an issue](https://github.com/omnologos/NSOS/issues) or contact nexologicalpress@gmail.com.

## Related research

[BBIM — Building Bridges Innovation Methodology](https://omnologos.github.io/BBIM/) · [Repository](https://github.com/omnologos/BBIM)

An independent research project on structured cross-domain exploration and innovation.

## Licence

Version 1.0.0 · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

---

<footer style="text-align: center; font-size: 0.85em; opacity: 0.75;">
Last updated: {{ site.time | date: "%B %d, %Y, %H:%M" }}GMT
</footer>
