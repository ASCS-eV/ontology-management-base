# Validation Suite

`onto-validate` (`omb.validators.validation_suite`) orchestrates the four-stage catalog-driven validation pipeline:

1. **Syntax (`check-syntax`)**: verifies JSON-LD and Turtle well-formedness.
2. **Coherence (`check-artifact-coherence`)**: checks that every SHACL `sh:targetClass` exists in the domain OWL ontology or base `imports/` (domain mode only; also available via `onto-check-coherence`).
3. **Conformance (`check-data-conformance`)**: loads JSON-LD instances, resolves schemas and fixtures from catalogs, runs RDFS or OWL-RL inference, and validates against SHACL shapes (also available via `onto-check-conformance`).
4. **Negative fixtures (`check-failing-tests`)**: verifies that every file paired with a `.expected` snapshot fails with the recorded report.

## Run All Checks

```bash
just validate --run all
# or via installed CLI:
onto-validate --run all --domain hdmap
```

## Run a Single Check

```bash
just validate --run check-data-conformance --domain hdmap
```

## Data Paths Mode

Use `--data-paths` to validate JSON-LD files. Every document in a requested directory
is input, including DID documents. Siblings of explicitly named files are available
for reference resolution only:

```bash
just validate --data-paths path/to/data.jsonld
```

Multiple files or directories can be provided:

```bash
just validate --data-paths file1.json file2.json ./directory/
```

### Negative Fixtures

A data file is a **negative fixture** — one expected to fail — if and only if a `.expected`
snapshot sits beside it, sharing its stem:

```
case.json       the data
case.expected   the report its failure must produce
```

That pairing is the whole rule. No directory name carries meaning, so a file validates the
same way wherever it lives. `check-data-conformance` leaves negative fixtures alone and
`check-failing-tests` compares each against its snapshot, and the output says so explicitly:

```
⏭️  Nothing to conformance-check in 'custom-path-6a6de4eb': all 1 file(s) are negative
    fixtures, verified by check-failing-tests against their snapshots.
      tests/data/openlabel/invalid/fail12_two_scenario_names.json  ←→  fail12_two_scenario_names.expected

🔍 Negative fixture: tests/data/openlabel/invalid/fail12_two_scenario_names.json
   Paired snapshot: tests/data/openlabel/invalid/fail12_two_scenario_names.expected
   Validation returned 210 (conformance error), as recorded
✅ … failed as expected: its report matches …fail12_two_scenario_names.expected, so the
   failure is accepted.
```

Everything else follows from the pairing:

| Situation | Result |
|---|---|
| Snapshot present, report matches | Failure accepted, exit `0` |
| Snapshot present, report differs | Exit `1` with a unified diff against the snapshot |
| Snapshot present, data no longer fails | Exit non-zero — the snapshot is stale, or the data was fixed and the snapshot should be deleted |
| No snapshot | Ordinary data: conformance-checked, real violations, exit `210` |

Record a snapshot from the live report with `--update-expected`. This also works for a
file that has **no** snapshot yet — that is how a fixture is created:

```bash
just validate --run check-failing-tests --data-paths ./my/case.json --update-expected
```

In a recording run every named file is a candidate fixture: those that fail get a
snapshot written, those that pass are reported as "not a negative fixture" and left as
ordinary data. A recording run producing no negative snapshots fails. Review the
recorded snapshot before committing it. Snapshots are always written with LF line
endings so that the committed bytes do not depend on the platform that recorded them.

An explicit `--run check-failing-tests` over `--data-paths` that finds no negative
fixture at all exits non-zero and says so, rather than reporting success for a run that
verified nothing.

`tests/data/{domain}/{valid,invalid}/` remains this repository's filing convention and is
how fixtures are discovered, but it grants nothing: a fixture filed under `invalid/` with no
snapshot is ordinary data. `tests/unit/test_negative_fixture_pairing.py` fails if the filing
and the pairing ever disagree, so the convention stays honest without being load-bearing.

!!! note "A snapshot's validated-file line names the file, not its path"

    The report includes the list of files validated, but the `.expected` snapshot records
    only the bare filename there, not the directory it happened to sit in when recorded.
    Directory never carries meaning for the pairing above, so it carries none for the
    comparison either: moving a fixture and its snapshot together — to reorganise a
    directory, or to hand both to `--data-paths` from outside the repository — still
    matches. Renaming the file, or breaking the pairing, still does not.

## External Artifacts

Use `--artifacts` to register external artifact directories, so data typed with a
vocabulary OMB does not ship can find its shapes:

```bash
just validate --data-paths ./data.json --artifacts ../other-repo/artifacts
```

Each directory holds `{domain}/{domain}.owl.ttl` (plus `{domain}.shacl.ttl` and
`{domain}.context.jsonld`) — the layout `gen-owl`/`gen-shacl`/`gen-jsonld-context`
produce. A subdirectory without the `.owl.ttl` is reported and skipped.

!!! warning "A run that loads no shapes fails"

    SHACL calls an empty shapes graph conformant, so a forgotten or misspelled
    `--artifacts`, a half-generated artifacts directory, or an `@type` no catalog knows
    would otherwise print "Validation PASSED" having checked nothing. Both merged and
    per-resource validation require an active SHACL target in every input document;
    empty documents and untargeted inputs fail with `210`. Property shapes and implicit
    node shapes count too. See the [consumer contract](consumer-contract.md) for strict
    mode, reference resolution and coverage semantics.

## Inference Mode

Control RDFS/OWL inference with `--inference-mode`:

```bash
just validate --domain hdmap --inference-mode owlrl
```

Options: `rdfs` (default), `owlrl`, `none`, `both`

`rdfs` applies a deliberate subset of the RDFS entailment patterns of
[RDF 1.1 Semantics §9.2.1](https://www.w3.org/TR/rdf11-mt/#rdfs-entailment):
`rdfs2` and `rdfs3` (`rdfs:domain`/`rdfs:range`), and `rdfs7` and `rdfs9`
(`rdfs:subPropertyOf`/`rdfs:subClassOf`). The hierarchy rules repeat, one level
of a chain per round, for at most 10 rounds; a deeper chain is cut off with a
warning. The domain and range rules run once, after them, so a type they
conclude is not extended to that class's superclasses. The transitive schema
triples (`rdfs5`, `rdfs11`) are not materialised.

For classes, these limits do not change a verdict of merged validation, because
the ontology is part of its data graph and SHACL's `sh:targetClass` and
`sh:class` follow `rdfs:subClassOf*` there. SHACL does not follow
`rdfs:subPropertyOf`, so a property chain deeper than 10 levels does change a
merged verdict. Per-resource validation applies all four rules in every round,
so domain and range types reach their superclasses there too, but all of them
share one budget of 10 rounds: every `rdfs:subPropertyOf` step, the domain or
range step and every `rdfs:subClassOf` step costs one, and a type that needs
more is not inferred there.

It does **not** apply the axiomatic and container rules (`rdfs1`, `rdfs4a/b`,
`rdfs6`, `rdfs8`, `rdfs10`, `rdfs12`, `rdfs13`); those mainly assert that every
node is an `rdfs:Resource` and change no SHACL verdict. Use `owlrl` (or `both`)
when you need a complete entailment regime — inference is then handed to
pySHACL/OWL-RL.

## Lifting and Migrating on the Fly (`--lift`, `--migrate-to`)

Pass `--lift` with `--data-paths` to lift raw ASAM OpenLABEL V1.0.0 JSON files
(`{"openlabel": ...}`) into RDF using OMB's declarative W3C RML-Core mapping
(`mappings/openlabel/openlabel-v1-lifting.rml.ttl`) and validate them directly against
SHACL shapes without writing intermediate files:

```bash
onto-validate --data-paths scenario.openlabel.json --lift --offline
```

Add `--migrate-to <domain-or-owl-path>` to rewrite vocabulary IRIs via W3C SPARQL 1.1
+ SKOS (`mappings/sparql/skos-migrate.rq`) before SHACL validation (exact matches by
default; pass `--include-close` or `--include-approximate` to opt in to non-exact SKOS
matches):

```bash
onto-validate --data-paths scenario.openlabel.json --lift --migrate-to openlabel --offline
```

To export lifted compact JSON-LD or Turtle to a file or stdout, use `onto-lift`:

```bash
onto-lift scenario.openlabel.json -o scenario.jsonld
onto-lift scenario.openlabel.json --format turtle
```

## Check Types

- `check-syntax`: JSON/Turtle well-formedness
- `check-artifact-coherence`: SHACL targets exist in OWL (domain mode only)
- `check-data-conformance`: SHACL validation of instance data
- `check-failing-tests`: Invalid data fails as expected against its recorded `.expected` snapshot (supported in both domain mode and `--data-paths` mode)
- `all`: runs all applicable checks for the mode (`check-syntax`, `check-artifact-coherence`, `check-data-conformance`, and `check-failing-tests` in domain mode; omits `check-artifact-coherence` in `--data-paths` mode because coherence requires domain artifacts in the standard catalog layout)

