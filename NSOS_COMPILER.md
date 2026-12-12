# NOVEL SEMANTIC OPERATING SYSTEM — COMPILER

A derivation pipeline that transforms a manuscript into a queryable, versionable, auditable semantic system. Every artifact is derived, typed, locatable, and reproducible. The manuscript is the only source of textual evidence; the compiler is the only source of derived structure; the two are never conflated.

---

# 0. INVARIANTS

* The RAW TEXT is immutable and is the ultimate source of textual evidence.
* The normalized text is a mapped representation of the RAW TEXT, never a replacement for it.
* What the text STATES is not automatically what is TRUE in the story world. Dialogue, thought, memory, dreams, hallucinations, documents, hypotheses, lies, mistaken beliefs, reported speech, and unreliable narration remain assertions until their story-world status is established.
* Never invent facts.
* Never infer a negative merely from absence. `not mentioned`, `not observed`, and `known not to be true` are three different states.
* Produce artifacts, not explanatory prose.
* Prefer large information-rich files over commentary.
* Every atomic semantic claim carries: `EPISTEMIC_STATUS`, `CONSISTENCY_STATUS`, `EVIDENCE`, `DERIVED_FROM` where applicable, `REALITY_LAYER`, `VALID_TIME` where applicable.
* `EPISTEMIC_STATUS` is `CONFIRMED | INFERRED | UNRESOLVED`.
* `CONSISTENCY_STATUS` is `CLEAR | CONTRADICTED`. Contradiction is a relation between claims, never a confidence level. Two individually CONFIRMED claims may contradict one another; neither is silently demoted.
* Lifecycle states — `OPEN`, `PAID`, `ABANDONED`, `RETIRED`, `SUPERSEDED` — live in their own fields and are never overloaded onto `EPISTEMIC_STATUS`.
* Every extracted assertion carries at least one locatable source span. Multiple evidence spans are legal and expected.
* Every derived claim carries its evidence spans AND the record IDs it was derived from.
* Never hide contradictions.
* Never resolve ambiguity by choosing the most plausible interpretation. Mutually exclusive candidate interpretations coexist until the text resolves them.
* One authoritative store per semantic class. Every other artifact is a deterministic projection.
* The knowledge graph is an integration view, not an independent source of truth.
* All phases are re-runnable and incremental.
* Incremental invalidation follows dependency closure, not chapter membership.
* Human overrides are honoured on every run but never rewrite textual evidence. Human canonical assertions remain distinguishable from text-derived claims.
* Interpretive analysis is permitted only in designated analytical phases and is never promoted into textual canon.
* No external-world knowledge is imported unless an explicitly enabled external reference layer records its source and authority.
* Stop rather than fabricate when the schema cannot support a defensible extraction. Emit `MODEL_GAP`.

---

# 1. GLOBAL CONVENTIONS

## 1.1 Identity versus location

Identity is immutable. Position is mutable and recorded separately.

```
CH_000012   SC_000137   BEAT_000842   PAR_000491
CHAR_ANNA  LOC_MILL  OBJ_COMPASS  SYM_LANTERN
THR_RIVALRY  THM_EXILE  EVT_000147  Q_WHO_OPENED_SAFE
ASRT_003310 CLAIM_000714 SRC_004821 MENTION_004812 CHK_000912
```

Every structural record additionally carries:

```
LOCATOR=CH12.SC03
PREVIOUS_LOCATORS=
```

`CH12.SC03` is a human locator, never an identity. A scene moved from Chapter 12 to Chapter 13 keeps `SC_000137`. IDs are never reused; retirements are recorded in `id_map.jsonl`.

## 1.2 Stable source addressing

Paragraph numbers are not stable under revision. Source spans are first-class objects.

```
@SOURCE_SPAN
SOURCE_ID=SRC_004821
MANUSCRIPT_VERSION=
RAW_FILE=
RAW_START=              byte or character offset in RAW TEXT
RAW_END=
PARAGRAPH_IDS=
CURRENT_LOCATOR=SC12.03 P14-16
TEXT_HASH=
STATUS=                 ACTIVE | RETIRED
SUPERSEDED_BY=
```

Phase 0 maintains the chain:

```
RAW TEXT ↕ normalized text ↕ paragraph IDs ↕ chapter / scene / beat locators
```

If the text changes enough that a span no longer denotes the same material, retire the span. Never silently move it.

Every semantic record cites spans, never locators:

```
EVIDENCE=SRC_004821
EVIDENCE=SRC_004821; SRC_007164
```

## 1.3 Assertions versus claims

Two fundamental objects. `ASSERTION ≠ CLAIM`.

```
@ASSERTION                     what the manuscript presents
ASSERTION_ID=
PROPOSITION=
ASSERTOR=            NARRATOR | CHAR_ID | DOCUMENT_ID | UNKNOWN | CANDIDATE_SET_ID
MODE=                NARRATION | SPEECH | THOUGHT | MEMORY | DREAM | HALLUCINATION
                     | WRITING | REPORTED_SPEECH | HYPOTHETICAL | PLAN | COUNTERFACTUAL
POLARITY=            positive | negative
MODALITY=            asserted | questioned | suspected | conditional | denied | imagined
ABOUT=               entity IDs
ADDRESSEE=
EVIDENCE=

@CLAIM                         what the system regards as established or inferable
CLAIM_ID=
SUBJECT= PREDICATE= OBJECT=
EPISTEMIC_STATUS=    CONFIRMED | INFERRED | UNRESOLVED
CONSISTENCY_STATUS=  CLEAR | CONTRADICTED
REALITY_LAYER=
VALID_FROM= VALID_TO=
AUTHORITY=           TEXT_DERIVED | HUMAN_OVERRIDE | AUTHOR_CANON
EVIDENCE=
DERIVED_FROM=        assertion IDs, claim IDs
NOTES=               only for UNRESOLVED or CONTRADICTED
```

An assertion may support a claim. It never automatically becomes one. A character saying that X murdered Y is evidence that the character said or believed it.

Promotion rules from assertion to CONFIRMED claim:

```
P1  MODE=NARRATION, MODALITY=asserted, narrator not flagged unreliable for this span
P2  independent corroboration by an assertion of a different ASSERTOR or MODE
P3  demonstrated in enacted action rather than report
Otherwise the claim is INFERRED or UNRESOLVED, and the supporting assertion is retained.
```

## 1.4 Reality layers

```
REALITY_LAYER=  ACTUAL | REMEMBERED | DREAM | HALLUCINATION | HYPOTHETICAL
                | COUNTERFACTUAL | PLANNED | STORY_WITHIN_STORY | REPORTED | UNRESOLVED
```

Events in different reality layers never create automatic continuity contradictions. A dead character walking in a dream is not a continuity error. Cross-layer checks run only where the text asserts a bridge between layers.

## 1.5 Canonical representation

```
CANONICAL_DATA_FORMAT=jsonl
```

`*.jsonl` is authoritative for machine-readable records. `*.txt` is a deterministic rendering, never independently edited. Exception: `/meta/overrides.txt` is human-authoritative and its JSONL is generated from it.

Every rendered file records:

```
GENERATED_FROM=
SOURCE_HASH=
RENDERER_VERSION=
```

## 1.6 Authority map

`/meta/authority_map.txt` — no phase may make a projection authoritative.

```
RAW TEXT               /manuscript/raw/
ASSERTIONS             /knowledge/assertions.jsonl
SEMANTIC_CLAIMS        /knowledge/claims.jsonl
ENTITIES               /meta/entity_registry.jsonl
MENTIONS               /meta/mention_registry.jsonl
SOURCE_SPANS           /meta/source_map.jsonl
EVENTS                 /continuity/event_log.jsonl
TEMPORAL_CONSTRAINTS   /continuity/temporal_constraints.jsonl
RELATIONS              claims + schema; graph is projection
BELIEF_STATES          /beliefs/information_states.jsonl
CANDIDATE_SETS         /meta/candidate_sets.jsonl
OVERRIDES              /meta/overrides.txt
RAG_CHUNKS             /rag/chunks.jsonl
ANALYTIC_RECORDS       /analysis/*.jsonl
```

## 1.7 Human overrides

```
AUTHORITY=  TEXT_DERIVED | HUMAN_OVERRIDE | AUTHOR_CANON
```

An override alters the effective model without altering what the compiler says the text establishes.

```
@OVERRIDE
OVERRIDE_ID=
TARGET=              claim, entity, edge, boundary, conflict, mention resolution
ACTION=              PIN_STATUS | MERGE_IDS | SPLIT_ID | DECLARE_DELIBERATE
                     | FORCE_BOUNDARY | RESOLVE_CANDIDATE | SUPPRESS_CHECK | SET_EFFECTIVE_VALUE
TEXT_VALUE=          what the text establishes; never modified
EFFECTIVE_VALUE=
AUTHORITY=           HUMAN_OVERRIDE | AUTHOR_CANON
SUPERSEDES=
REASON=
PROVENANCE=          HUMAN | SOURCE=<span>
DATE= SCOPE=
```

Rules:

* Every phase reads overrides before writing.
* The override sets the effective view. `TEXT_VALUE` is retained and remains queryable.
* Overrides are never deleted or edited by a re-run; they are retired only by a later override.
* `DECLARE_DELIBERATE` suppresses escalation and never removes the underlying discrepancy; the conflict record persists with `OVERRIDE=` filled.
* Discrepancies between `TEXT_VALUE` and `EFFECTIVE_VALUE` are listed in `/meta/authority_discrepancies.txt`.

## 1.8 Incrementality

Chapter-scoped invalidation is insufficient: a small edit can move first appearance, chronology bands, alias sets, global counts, mystery state, and chunk IDs.

Every derived record carries:

```
DEPENDS_ON=   source IDs, claim IDs, entity IDs, policy versions, schema version
```

Maintain `/meta/dependency_graph.jsonl` as a reverse index. On change:

```
1. identify changed atomic inputs
2. invalidate direct dependents
3. compute transitive reverse-dependency closure
4. regenerate only invalidated records
5. rebuild affected materialized views
6. report closure size and any propagation beyond the edited span
```

## 1.9 Absence policy — negative evidence

```
The compiler operates open-world by default.
Failure to find P does not establish NOT-P.
A negative claim may be CONFIRMED only when:
  N1  the text explicitly negates P; or
  N2  an exhaustive textual condition logically excludes P; or
  N3  mutually exclusive state constraints establish NOT-P.
Otherwise use UNRESOLVED, or the explicit record NO_EVIDENCE_OF_P.
NO_EVIDENCE_OF_P is never converted into NOT-P by any phase.
```

## 1.10 Candidate sets

Ambiguity is representable without being resolved.

```
@CANDIDATE_SET
CANDIDATE_SET_ID=
QUESTION=
DOMAIN=              coreference | speaker attribution | scene boundary | beat boundary
                     | chronology | identity | motive | location | possession | pronoun
CANDIDATES=
    CANDIDATE_ID= PROPOSITION= EVIDENCE= EPISTEMIC_STATUS= SUPPORT= COUNTER_EVIDENCE=
MUTUALLY_EXCLUSIVE=  yes | no
RESOLUTION=          OPEN | RESOLVED_BY_TEXT | RESOLVED_BY_OVERRIDE
RESOLVED_TO= RESOLVED_AT= EVIDENCE=
```

Any field elsewhere in the system may hold a `CANDIDATE_SET_ID` in place of a single value.

## 1.11 Determinism and reproducibility

Every run records:

```
RUN_ID= COMPILER_VERSION= SCHEMA_VERSION=
SOURCE_VERSION= SOURCE_HASH= MODEL_ID= PROMPT_HASH=
NORMALIZATION_POLICY_VERSION= STRUCTURE_POLICY_VERSION=
ANALYSIS_POLICY_VERSION= METRICS_POLICY_VERSION= CHUNK_POLICY_VERSION=
```

Canonical serialization (field order, key order, number formatting, unicode normalization, line endings) is specified in `schema.txt` so hashes are reproducible. Stable ordering is mandatory for all emitted records.

## 1.12 Analytic quarantine — directional rule

```
canonical text → analytical interpretation      ALLOWED
analytical interpretation → canonical text      FORBIDDEN
```

Every record produced by an analytical phase carries `LAYER=ANALYTIC` (or `LAYER=EDITORIAL_ANALYSIS`), an epistemic status, evidence, and `ANALYSIS_POLICY_VERSION`. No analytic record may serve as evidence for a canonical claim, feed continuity, or trigger a Phase 19 ERROR.

## 1.13 Language and typography policy

Declared in Phase 0, versioned, and consumed by every downstream detector.

```
MANUSCRIPT_LANGUAGE=
DIALOGUE_CONVENTION=     guillemets « » | em-dash | double quotes | mixed
QUOTED_THOUGHT_CONVENTION=
EMBEDDED_LANGUAGES=      spans in other languages, tagged, not translated
SENTENCE_SEGMENTER=      named, with version and language model
WORD_DEFINITION=
DIACRITIC_NORMALIZATION=
```

Dialogue detection, speaker attribution, and every Phase 16 metric depend on this policy. A language whose convention is not declared blocks those phases rather than defaulting to English rules.

## 1.14 View definitions

Every human-readable projection is defined declaratively in `/meta/view_definitions.jsonl`: source store, filter, projection fields, sort order, renderer version. A view is regenerated, never hand-edited. An artifact with no view definition is not a legal output.

## 1.15 Directory layout

```
/manuscript/raw/            immutable
/manuscript/normalized/
/meta/                      schema, id_map, source_map, paragraph_registry,
                            mention_registry, entity_registry, authority_map,
                            view_definitions, dependency_graph, candidate_sets,
                            overrides, delta, manifest, coverage_report,
                            ambiguous_breaks, authority_discrepancies,
                            regression_suite, phase_dag
/knowledge/                 assertions, claims, world_rules
/scenes/ /beats/
/characters/ /locations/ /objects/ /threads/
/continuity/                event_log, temporal_constraints, states, attributes
/beliefs/ /mysteries/
/graph/
/analysis/                  arcs, themes, symbols, emotion, topology, causal
/audit/                     editorial analysis
/rag/
/reports/                   conflicts, completion, coverage
```

## 1.16 Phase eligibility

`/meta/phase_dag.txt` declares each phase's required inputs. A phase is eligible only when every input store exists at the current schema version and its coverage report shows no blocking gap. Eligibility is reported, never assumed.

---

# PHASE 0 — INGESTION, IDENTIFIERS, PROVENANCE

Normalize, address, and register before extracting anything.

* Record encoding, language and typography policy (§1.13), heading conventions, scene-break markers, chapter-detection rules.
* Preserve RAW TEXT unmodified; store the normalization map alongside it.
* Assign paragraph IDs; assign structural IDs; assign mention IDs.
* Where a prior manuscript version exists, diff it and map surviving spans; retire spans whose text hash changed beyond the declared tolerance.

### Two-stage entity discovery

Identity is not forced during ingestion.

```
@MENTION
MENTION_ID=MENTION_004812
SURFACE="the doctor"
EVIDENCE=SRC_004821
CONTEXT_ASSERTOR=
RESOLUTION=      RESOLVED | UNRESOLVED | CANDIDATE_SET_ID
RESOLVED_TO=
RESOLVED_AT=     scene where resolution becomes textually supported
```

A later identity revelation resolves the mention going forward. It never retroactively grants earlier characters or the reader that knowledge; `RESOLVED_AT` is what Phase 8 and Phase 17 read.

### Scene-break detection policy (ordered)

```
R1  explicit typographic break
R2  chapter heading
R3  simultaneous change of POV
R4  simultaneous change of location AND time
R5  time change exceeding a stated or clearly implied gap
R6  location change with an elided transition
R7  otherwise no break; log as candidate if two or more weak signals coincide
```

Contested boundaries become `@CANDIDATE_SET` records with `DOMAIN=scene boundary` and are listed in `ambiguous_breaks.txt` with signals for, signals against, and the rule that fired.

Produce:

```
/manuscript/raw/*                 immutable
raw_manifest.txt
source_map.jsonl
paragraph_registry.jsonl
mention_registry.jsonl
entity_registry.jsonl
id_map.jsonl
dependency_graph.jsonl
authority_map.txt
view_definitions.jsonl
schema.txt
phase_dag.txt
overrides.txt                     initialized
delta.txt                         initialized
manifest.txt                      initialized
ingestion_report.txt
ambiguous_breaks.txt
coverage_report.txt
```

---

# PHASE 1 — STRUCTURAL DECOMPOSITION

Chapters, scenes, beats. Beats are first-class.

### Beat policy

A change of goal, information, or emotional valence is necessary. It is sufficient only when the change is:

```
B1  attributable to a locatable span, AND
B2  consequential — it alters what a participant wants, knows, or can do, AND
B3  not merely restatement or intensification

@BEAT
BEAT_ID= LOCATOR= SPAN=
BOUNDARY_REASON=   goal | information | valence | compound
PARENT_BEAT=       nested changes
CONCURRENT_WITH=   beats sharing a span for other participants
FOCAL_CHARS=
REALITY_LAYER=
EPISTEMIC_STATUS=
EVIDENCE=
```

Nested and overlapping beats are legal. Linear order is the projection `beat_sequence.txt`, not the storage model. Contested beat boundaries become candidate sets.

Produce: `/scenes/*`, `/beats/beat_index.jsonl`, `beat_sequence.txt`, `structure_map.txt`.

---

# PHASE 2 — METADATA

Per scene and per beat:

```
ID= LOCATOR= SPAN=
POV= NARRATOR= NARRATIVE_MODE= DISCOURSE_MODE= TENSE=
REALITY_LAYER=
LOC=                may be CANDIDATE_SET_ID
TIME=               stated | INFERRED | UNRESOLVED | CANDIDATE_SET_ID
CHARS_PRESENT=
CHARS_MENTIONED=
CHARS_REMEMBERED=
CHARS_IMAGINED=
EPISTEMIC_STATUS= EVIDENCE=
```

Presence is never inferred from mention.

Also maintain `/meta/narrators.jsonl`: narrator ID, scope of spans, person, access (what the narrator can know), and any textual evidence bearing on reliability, each with `EPISTEMIC_STATUS`. Reliability is recorded as evidence, never asserted as an interpretation.

---

# PHASE 3 — SUMMARIES

```
SUMMARY=
SUMMARY_STATUS=INFERRED
SUMMARY_POLICY_VERSION=
GOAL= OUTCOME= CHANGE=
KEY_EVENTS=       event IDs
EVIDENCE=

NO LATER PHASE MAY CITE A SUMMARY AS PRIMARY EVIDENCE.
Any phase needing the underlying fact follows the summary back to its source spans.
```

---

# PHASE 4 — SEMANTIC KERNEL AND CORE REGISTRIES

Emit the kernel:

```
/knowledge/assertions.jsonl
/knowledge/claims.jsonl
/knowledge/world_rules.jsonl      what the text establishes about institutions,
                                  history, physics, technology, custom, law
```

Registries and entity files are materialized views over claims:

```
/characters/characters.txt   /locations/locations.txt   /objects/objects.txt
/threads/plot_threads.txt
```

`/symbols/` and `/themes/` contain registries only at this stage, and only where the text explicitly names them. Their analytical structures belong to Phases 11 and 14.

---

# PHASE 5 — TEMPORAL CORE

Partial order, never a manufactured total order.

```
@EVENT
EVENT_ID=
NARRATIVE_POSITION=
DATE=              absolute | relative | UNRESOLVED | CANDIDATE_SET_ID
DURATION=
REALITY_LAYER=
SCENES= BEATS= PARTICIPANTS=
DESCRIPTION=
STATE_DELTAS=      ENTITY_ID: attribute → value
EPISTEMIC_STATUS= CONSISTENCY_STATUS= EVIDENCE= DERIVED_FROM=

@TEMPORAL_CONSTRAINT
CONSTRAINT_ID=
LEFT_EVENT=
RELATION=          before | after | simultaneous_with | overlaps | during | contains
RIGHT_EVENT=
EPISTEMIC_STATUS= EVIDENCE=
```

`chronology.txt` is produced by constraint solving over the constraint set and may report:

```
CHRONOLOGICAL_BAND=
POSSIBLE_PREDECESSORS=
POSSIBLE_SUCCESSORS=
UNDERCONSTRAINED=yes
```

Projections: `timeline.txt` (narrative order), `chronology.txt`, `events.txt`, `character_state_database.txt`, `object_tracking.txt`, `relationship_states.txt`.

---

# PHASE 6 — KNOWLEDGE GRAPH (INTEGRATION VIEW)

The graph owns no facts.

```
@EDGE
EDGE_ID= SUBJECT= RELATION= OBJECT=
CLAIM_ID=                 mandatory
VALID_FROM= VALID_TO=
REALITY_LAYER= EPISTEMIC_STATUS= CONSISTENCY_STATUS= EVIDENCE=

NO GRAPH EDGE WITHOUT A CLAIM_ID. The graph is fully rebuildable from claims.
```

Every relation is declared in `schema.txt` with:

```
DOMAIN= RANGE= SYMMETRIC= INVERSE= TRANSITIVE= CARDINALITY= TEMPORAL= yes | no
```

`TEMPORAL=yes` relations (possession, location, marital state, employment, injury) are never read as permanently true.

### Vocabulary extension protocol

A relation may be introduced only in a run that simultaneously (1) appends it to `schema.txt` with the full declaration, (2) writes at least one edge using it with a CONFIRMED claim and evidence, and (3) records the addition in `delta.txt`. Failing any of the three, the output is invalid.

Base vocabulary includes `alludes_to`; intertextual material gets no phase of its own and is recorded only where the text marks it.

---

# PHASE 7 — CROSS REFERENCES

```
REFERENCE_TYPE=  EXPLICIT_REFERENCE | CALLBACK | FORESHADOWING | MOTIF_RECURRENCE | ECHO
```

`FORESHADOWING`, `ECHO`, `MIRROR`, `CONTRAST`, `INVERSION` default to `EPISTEMIC_STATUS=INFERRED` and `LAYER=ANALYTIC` unless the text explicitly establishes the relation. `EXPLICIT_REFERENCE` and `CALLBACK` may be CONFIRMED where the text names the earlier material.

Projections: `scene_graph.txt`, `motif_crossrefs.txt`.

---

# PHASE 8 — INFORMATION AND BELIEF STATES

```
@INFO_STATE
CHAR= SCENE= BEAT=
KNOWS=
BELIEVES=
BELIEVES_FALSELY=
SUSPECTS=
CONFIRMED_IGNORANCE=          text establishes the character does not know P
NO_EVIDENCE_OF_KNOWLEDGE=     no acquisition shown; not a negative claim
ACQUIRED_AT=
EPISTEMIC_STATUS= EVIDENCE=
```

`BELIEVES_FALSELY` is emitted only when both hold independently: the character believes P, and a canonical story-world claim establishes NOT-P.

Reader model:

```
READER_HAS_BEEN_TOLD=
READER_CAN_ESTABLISH=         inferable from what has been shown by this point
READER_HAS_BEEN_MISLED=
```

`dramatic_irony_index.txt` distinguishes `CONFIRMED_DRAMATIC_IRONY` from `POSSIBLE_DRAMATIC_IRONY`.

---

# PHASES 9–15 — ANALYTIC LAYER

All records in these phases carry `LAYER=ANALYTIC`, `EPISTEMIC_STATUS=`, `EVIDENCE=`, `ANALYSIS_POLICY_VERSION=`. None may become evidence for a canonical claim or trigger an ERROR.

### Phase 9 — Character arcs

`ARC_BEGIN / FIRST_REVERSAL / MIDPOINT / CRISIS / TRANSFORMATION / FINAL_STATE`, each anchored to scene or beat IDs and evidence spans. Unanchored fields are `UNRESOLVED`, never filled by expectation of shape.

### Phase 10 — Setup, payoff, mystery

```
@QUESTION
ID= QUESTION= RAISED_AT=
SETUPS= FALSE_TRAILS= REVEAL= PAYOFF=
LIFECYCLE=       OPEN | PAID | ABANDONED | RETIRED
EPISTEMIC_STATUS= EVIDENCE=
```

Lifecycle is separate from epistemic status. Open setups are reported in `completion_report.txt`, not in contradiction semantics.

### Phase 11 — Themes

`STATEMENT` is populated only where the text carries it; otherwise `INFERRED`, with `COUNTER_INSTANCES` recorded.

### Phase 12 — Emotional trajectories

```
EMOTION_TAG=
BASIS=   EXPLICIT_TEXT | BEHAVIOURAL_INFERENCE | CONTEXTUAL_INFERENCE
VALENCE= INTENSITY= CHARACTERS= SHIFT= EVIDENCE=
```

The curve file is `tension_proxy.txt` unless a reproducible formula is declared:

```
TENSION_POLICY_VERSION= INPUTS= NORMALIZATION= WEIGHTS= FORMULA=
```

Absent that declaration, use ordinal labels. A number that is not reproducible is less informative than `HIGH`.

### Phase 13 — Continuity states

States, not judgments. `CONFIRMED / VERIFY / WARNING` is removed from this layer entirely; severity belongs to Phase 19.

```
@ATTRIBUTE_STATE
ENTITY= ATTRIBUTE= VALUE=
VALID_FROM= VALID_TO=
REALITY_LAYER= EPISTEMIC_STATUS= EVIDENCE=
```

Covers ages, injuries, possession, location, relationships, weather, distances, travel times, names, and physical and sensory attributes. A coat red in CH3 and black in CH8 is two intervals, not a contradiction.

### Phase 14 — Symbolic network

`@SYMBOL` with scenes, co-symbols, themes, carriers, transformations. Analytic by default; CONFIRMED only where the text names the symbolic relation.

### Phase 15 — Causal and topological relations

`causal_motivational_graph` (strict: causes, enables, prevents; motive → act → consequence) and `narrative_topology` (loose: echoes, mirrors, contrasts, inversions) remain distinct artifacts. Both write edges carrying claim IDs; both are analytic unless the text states the causal link.

---

# PHASE 16 — MEASUREMENT AND SURFACE INDEXES

Every metric is reproducible or it is not emitted.

```
METRICS_POLICY_VERSION= WORD_DEFINITION= SENTENCE_SEGMENTER=
DIALOGUE_DETECTION_RULE= TOKENIZER= LANGUAGE_POLICY_VERSION=
```

Produce:

```
quantitative_metrics.jsonl   scene/beat length, dialogue-to-narration ratio,
                             POV distribution, cast size, elapsed story time
dialogue_index.jsonl         speaker (or candidate set), addressee, span
key_passages.jsonl           tagged excerpts only, no commentary
surface_forms.jsonl          every surface string per entity, counts, by speaker, by span
narrative_mode_drift.txt     located switches — change only, never error
voice_index.jsonl
```

`voice_index` replaces subjective diction with statistics:

```
LEXEME= CHAR_COUNT= CORPUS_COUNT= RELATIVE_FREQUENCY= COMPARISON_BASELINE=
ADDRESS_TERMS=       per dyad, with counts
SYNTACTIC_STATS=     sentence-length distribution, subordination rate,
                     question and imperative rate
NARRATION_INCLUDED=  only where POV is first or close third
```

---

# PHASE 17 — RAG PACKAGE

### 17.1 No interpretive contamination

```
TEXT=              verbatim source text only
SUMMARY_ID=        pointer, never inlined prose
```

### 17.2 Spoiler-aware retrieval

```
NARRATIVE_CEILING=          latest narrative position this chunk may be exposed at
REVEALS=                    question IDs and identity resolutions disclosed here
IDENTITIES_SAFE_AT=         mention → entity resolutions valid at this position
OPEN_QUESTIONS_AT_ENTRY=
OPEN_QUESTIONS_AT_EXIT=
```

A query may specify `MAX_NARRATIVE_POSITION=SC_000137`, and retrieval must then exclude later revelations and later identity resolutions. Without this, analysis of an early chapter leaks the solution.

### 17.3 Chunk policy

```
TARGET_TOKENS= MAX_TOKENS= MIN_TOKENS=
OVERLAP=                paragraph-window level only
SPLIT_ORDER=            beat → paragraph window → sentence window
BOUNDARY_PREFERENCE=    never mid-sentence; prefer paragraph and speaker-turn boundaries
OVERSIZE_FALLBACK=      paragraph window with overlap — never silent truncation
TOKENIZER=              named, versioned
CHUNK_POLICY_VERSION=
```

Chunk IDs are deterministic from parent ID, source hash, chunk policy version, and ordinal. A changed chunk is retired; an old ID is never attached to different text.

---

# PHASE 18 — EDITORIAL AUDIT

```
LAYER=EDITORIAL_ANALYSIS
PURPOSE= EXTERNAL_CONFLICT= INTERNAL_CONFLICT= EMOTIONAL_CURVE=
FORESHADOWING= SYMBOLS= PAYOFF_CONTRIBUTION= PACING=
IMPORTANCE= REMOVABLE=
EPISTEMIC_STATUS=INFERRED (default)
EVIDENCE= ANALYSIS_POLICY_VERSION=
```

These are judgments. They require evidence, default to INFERRED, may not feed continuity, canon, event truth, knowledge states, or contradiction detection, and are queryable only by developmental-editing prompts.

---

# PHASE 19 — VALIDATION AND CONFLICT COMPILER

Comparison only. Phase 19 extracts nothing.

```
ERROR       two or more CONFIRMED canonical claims are logically incompatible
            within the same relevant reality layer and overlapping validity interval
WARNING     the apparent contradiction depends on an INFERRED claim, incomplete
            temporal information, uncertain coreference, or missing state information
INFO        competing readings are possible and the manuscript does not resolve them
MODEL_GAP   the compiler lacks represented information to determine whether a
            problem exists

@CONFLICT
CONFLICT_ID= CHECK_TYPE= SEVERITY=
CLAIM_A= CLAIM_B= ENTITY_IDS=
REALITY_LAYER= OVERLAPPING_INTERVAL=
EVIDENCE_A= EVIDENCE_B=
REASON_INCOMPATIBLE=
MINIMAL_RESOLUTION_LOCUS=
OVERRIDE=
```

Checks: temporal impossibility against the constraint set; state incompatibility within overlapping intervals; knowledge violation; world-rule violation; surface-form and description drift; dangling IDs; missing evidence; relations absent from schema; stale chunk policy versions; orphaned overrides; retired source spans still cited.

Rules:

* Phase 19 never creates facts. If validation needs an unmodelled fact, emit `MODEL_GAP`.
* It may inspect original evidence solely to verify that an existing record was correctly sourced.
* It never modifies a claim because a conflict exists.
* Knowledge violation is a WARNING when no acquisition event was found. It is an ERROR only with `CONFIRMED_IGNORANCE(P) at T` plus a CONFIRMED action requiring P at T.
* Unpaid setups are not contradictions. They go to `completion_report.txt` as `OPEN_SETUP` or `POSSIBLE_ABANDONMENT`.

### Regression suite

`/meta/regression_suite.jsonl` holds golden queries with expected answers, each pinned to a schema and source version. Phase 19 runs them and reports drift as `INFO` (expected answer changed with the manuscript) or `ERROR` (answer changed with no corresponding source change).

---

# PHASE 20 — PROMPT LIBRARY, CANON, MANIFEST

`prompt_library.txt` — prompts for continuity, symbolism, developmental editing, beta reading, psychology, literary criticism, each stating which layers it may read. Plus executable example queries:

```
every CONFIRMED injury to CHAR_ANNA before SC_000137, ACTUAL layer only
what CHAR_Z believes falsely at the midpoint, and when it became false
all questions with LIFECYCLE=OPEN after CH_000028
scenes where SYM_LANTERN and THM_EXILE co-occur, analytic layer, INFERRED included
events with UNDERCONSTRAINED=yes involving LOC_MILL
diff character_state_database between SC_000091 and SC_000094
retrieve chunks for CHAR_X with MAX_NARRATIVE_POSITION=SC_000137
all claims where TEXT_VALUE differs from EFFECTIVE_VALUE
```

`canon.txt` — pointer file: artifact index, ID namespace, schema version, policy versions, hashes, integrity results. It is not a late rewrite of the material.

`manifest.txt` — every artifact, phase, inputs, dependents, hash, timestamp, view definition.

---

# COVERAGE REPORT

`/meta/coverage_report.txt` — the compiler reports what it has processed rather than claiming completeness.

```
MANUSCRIPT_PARAGRAPHS=
PARAGRAPHS_ASSIGNED_TO_CHAPTER= / _SCENE= / _BEAT=
MENTIONS_EXTRACTED= MENTIONS_UNRESOLVED=
ASSERTIONS_EXTRACTED= CLAIMS_CREATED=
CLAIMS_BY_STATUS= CONFIRMED / INFERRED / UNRESOLVED / CONTRADICTED
CANDIDATE_SETS_OPEN=
SOURCE_SPANS_INVALID=
EVENTS_UNDERCONSTRAINED=
PHASES_COMPLETE= PHASES_PARTIAL= PHASES_NOT_RUN=
KNOWN_MODEL_GAPS=
```

---

# EXECUTION PROTOCOL

At the end of every execution:

1. State exactly which phase or phase range completed.
2. State which phase is eligible next, per `phase_dag.txt`.
3. List artifacts written, patched, regenerated, or invalidated, with record counts.
4. List every UNRESOLVED item created in this run.
5. List every new or changed CONTRADICTED claim and CONFLICT\_ID.
6. List all MODEL\_GAP items.
7. List all human overrides applied and all `TEXT_VALUE` / `EFFECTIVE_VALUE` discrepancies.
8. Report coverage for the executed phase.
9. Report dependency invalidations propagated beyond the edited source span.
10. Record hashes and policy versions in manifest and delta.
11. Never manufacture records to increase apparent coverage.
12. Stop when every eligible span for the requested phase has been examined and every unresolved candidate has been represented or logged.
13. Do not advance an analytical inference into canonical knowledge.
14. Prefer canonical records and deterministic projections over prose.
15. Maximize information density without sacrificing epistemic distinctions.

### First run

Run Phase 0 alone. Read `ingestion_report.txt`, `ambiguous_breaks.txt`, and `coverage_report.txt` before proceeding; they show which detection rules and which language policy fields need tightening for this manuscript. Tighten `schema.txt`, re-run Phase 0, and only then advance.
