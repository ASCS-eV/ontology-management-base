# OpenLabel v2 — Gap Analysis

Comprehensive comparison between the handcrafted v1 ontology
(`artifacts/openlabel/`) and the LinkML-generated v2 ontology
(`artifacts/openlabel-v2/`). The v2 schema source is
`linkml/openlabel-v2/openlabel-v2.yaml`.

> **Historical sections.** Sections 1–6 describe the first LinkML port of
> v1 and are kept for reference; their counts and enum lists predate the
> alignment with ISO 34503:2023, PAS 1883:2025 and BSI Flex 1891. The current
> state is in sections 7–11. One correction applies to the historical text:
> enum values are generated as `owl:Class` with `rdfs:subClassOf` the enum
> class, not as `owl:NamedIndividual`.

### Current state

| Aspect | Count |
|--------|-------|
| Schema classes | 9 |
| Schema slots | 153 (71 boolean, 32 enum, 21 decimal, 13 string, 9 `any_of`, 2 integer, 5 class-valued) |
| Enums / permissible values | 32 / 269 |
| Flag↔value rules (generated as `sh:sparql`) | 32 |
| Test data | 3 valid + 15 invalid instances, each invalid one with a `.expected` snapshot |

---

## 1. Structural overview

| Aspect | v1 (handcrafted) | v2 (LinkML-generated) |
|--------|-------------------|-----------------------|
| **OWL classes** | 243 (`rdfs:Class`, deep hierarchy) | 176 (`owl:Class`, flat + enum individuals) |
| **OWL properties** | 0 explicit (implicit via class hierarchy) | 112 (32 `owl:ObjectProperty` + 80 `owl:DatatypeProperty`) |
| **Annotations** | 275 `rdfs:label@en`, 271 `rdfs:comment@en` | 281 `rdfs:label@en`, 288 `skos:definition@en` |
| **Enum representation** | `rdfs:Class` subclass trees | 27 `EnumDefinition` → 144 permissible values |
| **SHACL shapes** | 6 `sh:NodeShape`, 108 `sh:property`, 18 `sh:sparql` | 7 `sh:NodeShape`, 113 `sh:property`, 18 `sh:sparql` |
| **SHACL annotations** | `sh:name@en` + `sh:description@en` + `sh:message@en` | `sh:description@en` + `sh:message@en` |
| **SHACL cardinality** | 2 `sh:minCount 1` + 4 `sh:minCount 0` (no-ops), 0 `sh:maxCount` | 2 `sh:minCount 1`, 109 `sh:maxCount 1` |
| **SHACL closed shapes** | 0 | 7 (`sh:closed true`) |
| **SHACL union types** | 0 `sh:or` | 8 `sh:or` (literal OR QuantitativeValue, enum union) |
| **Context terms** | 113 (no `@vocab` coercion) | 121 top-level + 81 nested (27 with `@type: @vocab` scoped context) |
| **Schema classes** | — | 7 structural classes |
| **Schema slots** | — | 112 (39 boolean, 2 integer, 6 `any_of`, 29 enum, rest string/decimal) |
| **Schema rules** | — | 18 conditional constraints (LinkML rules) |
| **Test data** | 1 valid + 3 invalid instances | 1 valid + 11 invalid instances |

### 1.1 Class hierarchy

v1 uses a three-level class hierarchy:

```
Tag (root)
├── AdminTag
├── Odd (61 sh:property)
│   ├── category classes (OddEnvironment, OddScenery, …)
│   │   └── enum families (DrivableAreaType, SceneryFixedStructure, …)
│   │       └── leaf values (RoadTypeMotorway, FixedStructureBuilding, …)
│   └── boolean flag classes (MotionAccelerate, WeatherRain, …)
├── Behaviour (24 sh:property)
│   └── BehaviourCommunication, ConnectivityCommunication, …
├── RoadUser (4 sh:property)
│   └── RoadUserHuman, RoadUserVehicle
└── QuantitativeValue (2 sh:property)
```

v2 has 7 flat structural classes:

```
Tag, AdminTag, Odd, Behaviour, RoadUser, QuantitativeValue, Scenario
```

All enum values are generated as `owl:Class` with `rdfs:subClassOf` their
enum class — no intermediate category classes.

### 1.2 Enum families comparison

All 27 v2 enums map to v1 class-based enum families. Value counts match
exactly for all enums. The v2 enums are:

| v2 Enum | Values | v1 equivalent |
|---------|--------|---------------|
| `BehaviourCommunicationEnum` | 8 | `BehaviourCommunication` subclasses |
| `ConnectivityCommunicationEnum` | 8 | `ConnectivityCommunication` subclasses |
| `ConnectivityPositioningEnum` | 3 | `ConnectivityPositioning` subclasses |
| `DaySunPositionEnum` | 4 | `DaySunPosition` subclasses |
| `DrivableAreaEdgeEnum` | 6 | `DrivableAreaEdge` subclasses |
| `DrivableAreaSurfaceConditionEnum` | 7 | `DrivableAreaSurfaceCondition` subclasses |
| `DrivableAreaSurfaceFeatureEnum` | 4 | `DrivableAreaSurfaceFeature` subclasses |
| `DrivableAreaSurfaceTypeEnum` | 3 | `DrivableAreaSurfaceType` subclasses |
| `DrivableAreaTypeEnum` | 9 | `DrivableAreaType` subclasses |
| `EnvironmentParticulatesEnum` | 5 | `EnvironmentParticulates` subclasses |
| `GeometryTransverseEnum` | 5 | `GeometryTransverse` subclasses |
| `IlluminationArtificialEnum` | 2 | `IlluminationArtificial` subclasses |
| `IlluminationLowLightEnum` | 2 | `IlluminationLowLight` subclasses |
| `JunctionIntersectionEnum` | 5 | `JunctionIntersection` subclasses |
| `JunctionRoundaboutEnum` | 10 | `JunctionRoundabout` subclasses |
| `LaneSpecificationTravelDirectionEnum` | 2 | `LaneSpecificationTravelDirection` subclasses |
| `LaneSpecificationTypeEnum` | 6 | `LaneSpecificationType` subclasses |
| `RainTypeEnum` | 3 | `RainType` subclasses |
| `RoadUserHumanEnum` | 7 | `RoadUserHuman` subclasses |
| `RoadUserVehicleEnum` | 11 | `RoadUserVehicle` subclasses |
| `SceneryFixedStructureEnum` | 4 | `SceneryFixedStructure` subclasses |
| `ScenerySpecialStructureEnum` | 6 | `ScenerySpecialStructure` subclasses |
| `SceneryTemporaryStructureEnum` | 4 | `SceneryTemporaryStructure` subclasses |
| `SceneryZoneEnum` | 5 | `SceneryZone` subclasses |
| `SignsInformationEnum` | 4 | `SignsInformation` subclasses |
| `SignsRegulatoryEnum` | 4 | `SignsRegulatory` subclasses |
| `SignsWarningEnum` | 5 | `SignsWarning` subclasses |
| **Total** | **142** | **142 leaf classes** |

### 1.3 Boolean flag slots

v1 models 43 boolean flags as `rdfs:Class` instances (e.g.,
`MotionAccelerate`, `WeatherRain`, `SubjectVehicleSpeed`). These appear
as leaf classes under Odd/Behaviour shapes. v2 models them as explicit
`boolean`-range slots. The boolean flags are not enum values and are
correctly excluded from the enum comparison.

---

## 2. Functional gaps (limitations)

### L1. Conditional constraints — ✅ RESOLVED

v1 SHACL uses 17 `sh:sparql` rules enforcing: *"if boolean flag is absent
or false, the corresponding value must not be present"*. All 18 flag↔value
pairs (17 original + 1 new `trafficAgentTypeValue`) are now modeled as
LinkML `rules:` with `value_presence` / `equals_string` postconditions on
the `Odd` and `Behaviour` classes. A further v1 SPARQL rule enforces
`minValue ≤ maxValue` on `QuantitativeValue`.

**Schema status:** ✅ 18 rules defined in `openlabel-v2.yaml` (flag↔value).
The `minValue ≤ maxValue` constraint uses LinkML `minimum_value` on
individual slots instead of a cross-field SPARQL rule.

**SHACL status:** ✅ `gen-shacl --emit-rules` now generates `sh:sparql`
constraints from LinkML `rules:` blocks. Implemented in ASCS-eV/linkml fork
(`feat/shaclgen-rules-sparql`) and cherry-picked to develop. Upstream PR
pending ([linkml/linkml#2464](https://github.com/linkml/linkml/issues/2464)).

**Coverage:** 18/18 boolean-guard constraints generated (100% of Pattern A).
This includes all 17 original v1 guards plus 1 new guard for
`trafficAgentTypeValue` (BSI PAS-1883 §5.4.a.4). The Pattern B cross-field
comparison (1 constraint: `minValue ≤ maxValue`) is not generated because it
is not modeled as a LinkML rule; it is handled via slot-level `minimum_value`
constraints instead.

**Impact:** v2 SHACL now enforces all conditional constraints at parity with
v1. Data with a value but no corresponding flag=true will fail validation.

### L2. `trafficAgentTypeValue` — Resolved

v1 defines `trafficAgentTypeValue` (domain: `TrafficAgentType`, range:
`RoadUser`). This property links a traffic agent type classification to
specific road user types. Refer to BSI PAS-1883 Section 5.4.a.4.

**Schema status:** ✅ Modeled as `TrafficAgentType` boolean flag +
`trafficAgentTypeValue` multivalued slot with `any_of:
[RoadUserHumanEnum, RoadUserVehicleEnum]`. Conditional rule enforces
flag=true when value is present.

**Design note:** v1's `range: <RoadUser>` (class reference) was adapted
to enum-based validation in v2, referencing the existing `RoadUserHuman`
and `RoadUserVehicle` enum families. This maintains the semantic intent
(which road user types are present in traffic) while fitting v2's flat
property-based architecture.

### L3. `any_of` union ranges produce OWL warnings

6 v2 slots use `any_of` to allow both a literal (e.g., `decimal`) and an
object (e.g., `QuantitativeValue`):

- `motionAccelerateValue`, `subjectVehicleSpeedValue`,
  `trafficAgentDensityValue`, `trafficFlowRateValue`,
  `trafficSpecialVehicleValue`, `trafficVolumeValue`

`gen-owl` produces "Multiple owl types" warnings because these combine
`rdfs:Literal` and `owl:Thing`. The generated OWL uses
`owl:unionOf` but some reasoners may not handle mixed literal/object
unions. v1 avoids this by using only `QuantitativeValue` as the range.

**Schema status:** ✅ Intentional — allows simpler data (plain number) or
richer data (with unit/bounds).

**Impact:** Minor — the union semantics are partially lost in some OWL
tools, but SHACL validation works correctly.

### L4. Intermediate category classes absent in v2

v1 organizes enum families under intermediate grouping classes:
`OddEnvironment`, `OddScenery`, `OddDynamicElements`,
`DrivableAreaGeometry`, `DynamicElementsSubjectVehicle`,
`DynamicElementsTraffic`, etc. (64 total parent/category classes).

v2 uses flat enum definitions — no intermediate hierarchy. This is
intentional (LinkML enums are flat lists), but means v1 queries or
reasoning that depend on the intermediate classification structure will
not work identically in v2.

**Schema status:** ✅ Intentional simplification.

**Impact:** No effect on SHACL validation. May affect SPARQL queries or
OWL reasoning that traverse the class hierarchy.

---

## 3. Improvements in v2 over v1

### I1. Typed properties instead of flat `rdfs:Property`

v1 declares all 33 properties as `rdfs:Property` without distinguishing
object properties from datatype properties. v2 generates 32
`owl:ObjectProperty` and 78 `owl:DatatypeProperty` with explicit domains
and ranges. This enables better tooling support and reasoning.

### I2. Explicit enum validation via `@type: @vocab` context

v2 context uses `@type: @vocab` with scoped `@context` for all 27 enum
slots (via the ASCS-eV LinkML fork). This allows bare string values
(e.g., `"RoadTypeMotorway"`) to expand to full IRIs during JSON-LD
processing. v1 context requires prefixed compact IRIs
(`"openlabel:RoadTypeMotorway"`).

### I3. Additional structural class: `Scenario`

v2 adds a `Scenario` class that groups `Tag` instances (with multiplicity
constraints). v1 uses `Scenario` as a leaf class under `Tag`. This
enables validation of complete scenario descriptions as a unit.

### I4. `QuantitativeValue` with bounds properties

v2 extends `QuantitativeValue` with `cmns-q:hasLowerBound` and
`cmns-q:hasUpperBound` from Commons Ontology in addition to
`schema:minValue`/`schema:maxValue`. This aligns with formal measurement
ontologies.

### I5. Normalized prefixes

v2 uses well-known prefix names (`schema:` instead of `sdo:`, standard
namespace IRIs) via the `--normalize-prefixes` generator flag.

### I6. Deterministic serialization

v2 OWL output uses RDFC-1.0 canonical serialization
(`--deterministic` flag), producing reproducible byte-identical output
across regeneration runs.

---

## 4. Cosmetic differences (intentional, not limitations)

These are deliberate improvements or generator-default behaviors:

- **`@en` language tags** — gen-owl and gen-shacl emit language-tagged
  literals via `--default-language en`, matching v1's `@en` annotations.
- **`sh:name`/`sh:description`/`sh:message`** — gen-shacl emits `sh:name`
  (slot title), `sh:description` (slot description), and `sh:message`
  (configurable via `--message-template` with `{name}`, `{title}`,
  `{description}`, `{class}`, `{path}` placeholders). v1 used manually
  written `sh:message` values; v2 generates them consistently from schema
  metadata.
- **`sh:class` instead of `sh:node`** — functionally equivalent; `sh:class`
  is arguably more correct (checks `rdf:type` rather than shape conformance).
- **`sh:order` numbering** — v1 uses manually assigned order values; v2
  uses sequential generator-assigned values.

---

## 5. Test data comparison

| Aspect | v1 | v2 |
|--------|----|----|
| Valid instances | 1 (`openlabel_instance.json`) | 1 (`openlabel-v2_instance.json`) |
| Invalid instances | 3 (wrong value, decimal for integer, string for boolean) | 11 (wrong value, decimal for integer, string for boolean, wrong literal types, wrong enum, array enum, cross-contamination, maxCount violation, missing required, closed shape, wrong traffic agent enum) |
| Enum value format | Prefixed IRIs (`openlabel:RoadTypeMotorway`) | Bare strings (`RoadTypeMotorway`) via `@type: @vocab` |
| `.expected` files | ✅ All 3 present | ✅ All 11 present |

---

## 6. Summary of action items

### Resolved

| Item | Resolution |
|------|------------|
| `@en` language tags | ✅ `--default-language en` on gen-owl and gen-shacl |
| `sh:name`/`sh:message` | ✅ `--message-template "{name} ({class}): {description}"` |
| Enum `@type: @vocab` context | ✅ Fork feature `feat/contextgen-enum-vocab-coercion` |
| `--xsd-anyuri-as-iri` on gen-owl | ✅ Added to Makefile (was only on gen-jsonld-context) |
| Normalized prefixes | ✅ `--normalize-prefixes` on all generators |
| Deterministic serialization | ✅ `--deterministic` on all generators |
| L1: SHACL conditional constraints | ✅ 18 rules generated via `gen-shacl --emit-rules` (ASCS-eV/linkml fork) |
| L2: `trafficAgentTypeValue` | ✅ Boolean flag + multivalued enum slot (RoadUserHuman/Vehicle) with conditional rule |
| L5: `sh:minCount` required fields | ✅ Already correct — `minValue`/`maxValue` have `required: true`; 4 v1 `minCount 0` are no-ops |
| L6: Enum array support | ✅ 3 slots already `multivalued: true`; test data updated to use arrays |

### Remaining

| Priority | Item | Status |
|----------|------|--------|
| 🟡 Low | `minValue ≤ maxValue` cross-field SPARQL | Not expressible as LinkML rule; handled via slot-level `minimum_value` (JSON Schema path only) |
| 🟢 Low | L3: `any_of` OWL warnings | Cosmetic; SHACL `sh:or` works correctly |
| ⚪ Info | L4: No intermediate category classes | Intentional; 29 grouping + 39 leaf→property = all 68 "missing" classes accounted for |
| ⚪ Info | L7: `rdfs:Class` vs `owl:Class` | v2 uses proper OWL vocabulary — more correct than v1 |

---

## 7. ISO 34503:2023 alignment

The referenced standards are the source of truth for the vocabulary.
Identifiers use the terms of ISO 34503:2023, PAS 1883:2025 and BSI Flex 1891;
when an element is renamed, its previous identifier is kept in `aliases`
(`skos:altLabel`). The ISO 34503 hierarchy is flattened as described in the
header of `openlabel-v2.yaml`. Every slot and ISO value cites its clause with
the lettered sub-item (e.g. `ISO 34503:2023, 9.3.7 c) 2)`).

### Added

| Area (ISO 34503:2023) | Change |
|------|--------|
| Zones (9.2) | ZoneFixed, ZoneDynamic, ZoneEnvironmental, ZoneIndustrial, ZoneParkingLot, ZoneFreightDistributionCentre, ZoneMobileWork, ZonePort, ZoneUrbanCanyon, ZoneOverheadWires, ZoneDenseFoliage |
| Drivable area type (9.3.2) | RoadTypePrimary; `RoadType<X>Managed` / `RoadType<X>Unmanaged` (with / without active traffic management) for every type; DrivableAreaSpeedLimit + drivableAreaSpeedLimitValue |
| Transverse geometry (9.3.3 b)) | TransverseSuperelevationBanking |
| Lane specification (9.3.4) | LaneSpecificationMarking enum (clear, blurred, no lane marking, temporary); LaneSpecificationSpeedLimit + laneSpecificationSpeedLimitValue; LaneSpecificationUsage + laneSpecificationUsageValue; LaneTypeShared |
| Signs (9.3.5) | SignFeature slot (fixed, movable); uniform / variable parent values |
| Drivable area edge (9.3.6) | EdgeShoulder, EdgeSnowbanks |
| Surface (9.3.7) | Surface materials (asphalt, cement concrete, pavers, cobblestone, granite setts, gravel); SurfaceFeatureArtificial, SurfaceFeatureSpeedBump |
| Roundabout (9.4.2) | Size parents; `Roundabout<Size>Signalised` / `NonSignalised`; `NonSignalisedWithYielding` / `WithoutYielding` for every size |
| Intersection (9.4.3) | Signalised / non-signalised for every intersection type |
| Special structures (9.6) | SpecialStructuresUsage slot; four dimension flag + value pairs (`specialStructuresDimension<X>Value`) |
| Ambient air temperature (10.2.2) | WeatherAmbientAirTemperature + weatherAmbientAirTemperatureValue (°C) |
| Particulates (10.3) | Sand, blowing debris, water spray; ParticulatesIntensity / ParticulatesSize flags with value slots |
| Illumination (10.4) | IlluminationNatural slot (IlluminationDaytime, IlluminationNightTime, IlluminationLowAmbient); ArtificialIndoorLights |
| Connectivity (10.5) | Communication type / technology / downlink / uplink values; BeiDou, RTK, local positioning; ConnectivityRTKCorrection slot |
| Traffic agents (11.1) | TrafficAgentTypeEnum (ISO agent types 1)–5)); trafficSpecialVehicleValue |
| Rules | Flag↔value rules for every new value slot (32 in total) |

### Removed or replaced

| Removed | Replacement |
|---------|-------------|
| V2iCellular, V2iSatellite, V2iWifi, V2vCellular, V2vSatellite, V2vWifi | Combine a communication type value with a technology value |
| ParticulatesMarine, SurfaceConditionMirage (PAS 1883:2020) | — (not in any current standard) |
| IlluminationLowLight slot, IlluminationLowLightEnum, LowLightAmbient | IlluminationNatural slot; value IlluminationLowAmbient |
| LaneSpecificationMarking as boolean | LaneSpecificationMarking enum |
| trafficAgentTypeValue range RoadUserHumanEnum / RoadUserVehicleEnum | TrafficAgentTypeEnum |

SurfaceTypeLoose, SurfaceTypeSegmented and SurfaceTypeUniform are kept: they
are current ISO 34504:2024, 4.4.5.7 tags and group the ISO 34503 surface
materials (loose: gravel; segmented: cobblestone, granite setts, pavers;
uniform: asphalt, cement concrete).

ConnectivityCommunication and ConnectivityPositioning are multivalued.

### Units and definitions

| Slot | Definition |
|------|------------|
| trafficAgentDensityValue | Decimal, agents per kilometre (ISO 34503, 11.1: agents per unit distance) |
| trafficVolumeValue | Number of agents passing a reference point during a specified period (ISO 34503, 11.1) |
| trafficFlowRateValue | Agents per hour (ISO 34503, 11.1) |
| particulatesIntensityValue, particulatesSizeValue | No unit; ISO 34503, 10.3 b), c) defines none (the former mm/h was a precipitation unit) |
| weatherAmbientAirTemperatureValue | °C (ISO 34503, 10.2.2 allows °C or °F) |

## 8. PAS 1883:2025 extensions

PAS 1883:2025 (which supersedes PAS 1883:2020) extends the ISO 34503
taxonomy. Its attributes are added as values of the enums they extend, each
with a `PAS 1883:2025, 5.x` comment.

| PAS 1883:2025 | Extends (ISO 34503:2023) | Values |
|---------------|--------------------------|--------|
| 5.1 Motor vehicle type | 11.1 a) 1) motor vehicle | VehicleAgricultural, VehicleBus, VehicleCar, VehicleConstruction, VehicleEmergency, VehicleTram, VehicleTruck, VehicleVan |
| 5.2 Vulnerable road users | 11.1 a) 3) vulnerable road users | HumanCyclist, HumanMotorcycle, HumanPersonalTransporter, HumanStroller, HumanWheelchair, HumanPedestrian, HumanEscooter |
| 5.4 UK National Risk Register | 9.3.7 c) surface condition | SurfaceConditionContaminationLava, SurfaceConditionContaminationSandSilt, SurfaceConditionContaminationSettledAsh, SurfaceConditionFloodedFlowingWater, SurfaceConditionStandingWaterStill, SurfaceConditionIcyBlack, SurfaceConditionIcyPacked |
| 5.4 | 9.3.7 b) surface features | SurfaceFeatureCutRoadSurface, SurfaceFeatureEarthquake (+ Horizontal, Vertical) |
| 5.4 | 9.3.6 drivable area edge | EdgeBurningMaterials, EdgeSheerDrop, EdgeWaterOnRoadside |
| 5.4 | 10.3 a) particulates | ParticulatesInsectSwarms (enum value and flag) |

VehicleEmergency (PAS 5.1) overlaps with the ISO 34503, 11.1 b) special
vehicles ambulance, police vehicle and fire engine: VehicleEmergency states
that emergency vehicles are among the agent types, while
`trafficSpecialVehicleValue` states which kinds of special vehicles are present.

## 9. BSI Flex 1891 behaviour alignment

`Behaviour` follows the BSI Flex 1891 v1.0:2025-01 taxonomy (definition 3.1,
Clause 5). ISO 34504:2024 / ISO 34501:2022 references are kept next to the
Flex clause as the international cross-reference. A reference marked
"related" points to an ISO 34504 tag that is close but not equivalent.
The OpenLABEL `Motion` prefix is kept; the Flex manoeuvre term is the alias.

| Flex 1891 | Schema |
|-----------|--------|
| 5.2 Signalling | `BehaviourSignalling` → BehaviourSignallingEnum (external/internal × warning, intent, emergency) |
| 5.3 Positioning | `BehaviourPositioning` → BehaviourPositioningEnum (pre-/post-manoeuvre) |
| 5.4.2.2 Vehicle absolute tactical | MotionDrive, MotionTurnRight / MotionTurnLeft (each with Signalised, NonSignalised, Unprotected), MotionLaneChange (+ Left/Right), MotionReverse, MotionStop, MotionTurnabout, MotionParkingManoeuvre |
| 5.4.2.3 Vehicle absolute operational | MotionAccelerate (+ MotionAccelerateEgo, MotionAccelerateTrafficAgent with values), MotionDecelerate |
| 5.4.2.4.2 Non-vehicle absolute tactical | MotionNonVehicleTurnRight, MotionNonVehicleTurnLeft, MotionNonVehicleCross, MotionNonVehicleWait |
| 5.4.2.4.3 Non-vehicle absolute operational | MotionNonVehicleWalk, MotionNonVehicleJog, MotionNonVehicleRun, MotionNonVehicleSlide, MotionNonVehicleJump |
| 5.4.3 Relative | MotionOvertake, MotionCutIn, MotionCutOut, MotionCutAcross, MotionYield, MotionPass |

The value slots `motionAccelerateEgoValue`, `motionAccelerateTrafficAgentValue`,
`motionDecelerateValue` and `motionDriveValue` are extensions of this schema:
neither Flex 1891 nor ISO 34504 quantifies a manoeuvre.

Removed: `BehaviourCommunication` and BehaviourCommunicationEnum (the mapping to
Flex signalling values is recorded in the enum notes and is not lossless),
MotionAway, MotionTowards, MotionTurn, motionAccelerateValue (split into ego /
traffic agent), and the `RoadUser` class with its enums. See section 11 for
the open questions on these.

### Renamed identifiers

Each old identifier is kept as an alias of the new one.

| Old | New |
|-----|-----|
| FixedZone, DynamicZone, EnviromentalZone, IndustrialZone, ParkingLot, FreightDistributionCentre | ZoneFixed, ZoneDynamic, ZoneEnvironmental, ZoneIndustrial, ZoneParkingLot, ZoneFreightDistributionCentre |
| IntersectionGradeSeperated, GradeSignalised, GradeNonSignalised, TTJunctionsNonSignalised | IntersectionGradeSeparated, GradeSeparatedSignalised, GradeSeparatedNonSignalised, TJunctionNonSignalised |
| Roundabout&lt;Size&gt;Signal / Nosignal, MultipleSignalised, MultipleNonSignalised | Roundabout&lt;Size&gt;Signalised / NonSignalised, RoundaboutMultipleSignalised, RoundaboutMultipleNonSignalised |
| &lt;X&gt;Managed / &lt;X&gt;Unmanaged (e.g. DistributorRoadsManaged) | RoadType&lt;X&gt;Managed / Unmanaged (e.g. RoadTypeDistributorManaged) |
| PositioningLocalIRINSS, CommunicationV2i, CommunicationV2v | PositioningLocalIRNSS, CommunicationV2I, CommunicationV2V |
| ArtificialVehicleIndorLights, IlluminationDay, LowLightNight, IlluminationLowLight | ArtificialIndoorLights, IlluminationDaytime, IlluminationNightTime, IlluminationLowAmbient |
| LaneMarkingNoLine | NoLaneMarking |
| StandingWaterStill, FloodedFlowingWater, ContaminationLava, ContaminationSandSilt, ContaminationSettledAsh, SurfaceFeatureCut | SurfaceConditionStandingWaterStill, SurfaceConditionFloodedFlowingWater, SurfaceConditionContaminationLava, SurfaceConditionContaminationSandSilt, SurfaceConditionContaminationSettledAsh, SurfaceFeatureCutRoadSurface |
| TrafficAgentTypeNonMotor, TrafficAgentTypeHuman, HumanAnimalRider | TrafficAgentTypeNonMotorVehicle, TrafficAgentTypeVulnerableRoadUser, TrafficAgentTypeHorseRider |
| HumanTransporter, VehicleWheelchair | HumanPersonalTransporter, HumanWheelchair |
| TrafficSpecialVehicle&lt;X&gt; (values), TrafficSpecialVehicleWork | TrafficAgentSpecialVehicle&lt;X&gt;, TrafficAgentSpecialVehicleWorkVehicle |
| SpeedLimit, DimensionHeight / Length / Width / ShoulderWidth | laneSpecificationSpeedLimitValue, specialStructuresDimension&lt;X&gt;Value |
| ParticulatesIntensity, ParticulatesSize (decimal) | particulatesIntensityValue, particulatesSizeValue (the old names are now the boolean flags) |
| MotionUTurn, MotionCross, MotionWalk, MotionRun, MotionSlide | MotionTurnabout, MotionNonVehicleCross, MotionNonVehicleWalk, MotionNonVehicleRun, MotionNonVehicleSlide |

## 10. Not modelled

Items of the referenced standards that this schema does not model.

### ISO 34503:2023 and PAS 1883:2025

| Clause | Item |
|--------|------|
| ISO 34503, Clause 12; PAS 1883:2025, Clause 4 | ODD definition modes (permissive, restrictive, default) and include / exclude / conditional qualifiers. The schema describes attribute values, not ODD statements. |
| PAS 1883:2025, 5.3 | Traffic agent characteristics (height, width, length, type, colour, external attachment, lighting features; handled / mounted relation) |
| ISO 34503, 9.3.5 | Sign language and sign quality ("may") |
| ISO 34503, 10.2.3 | Wind direction (head, tail, cross wind), gust value and Beaufort categories |
| ISO 34503, 10.3 b), c) | Particulates intensity and size are not tied to a particulate type |
| ISO 34503, 10.4 | Further weather attributes ("may"): humidity, air pressure, surface temperature, hail, freezing rain, solar flares |
| ISO 34503, 10.5 | Signal strength and interference ("may"); the link between a communication type and its technology; latency and throughput as quantities |
| ISO 34503, 11.1 | Stationary / moving traffic agents; position relative to the subject vehicle (e.g. lead vehicle) |
| ISO 34503, 11.2 | Pre-defined routes and vehicle weight ("may") |

### ISO 34504:2024 coverage

ISO 34504:2024, 4.4.4 says the tags for a dynamic entity shall address items
a)–i). OpenLABEL is a scenario tagging format, so this coverage matters:

| ISO 34504, 4.4.4 | Coverage |
|------------------|----------|
| a) road user type | Not covered since `RoadUser` was removed. `trafficAgentTypeValue` (ISO 34503, 11.1) states which agent types are present in the ODD; it is not a tag per dynamic entity. Open question (section 11). |
| b) longitudinal action | Partial: accelerating, decelerating, reversing, standing still. Keeping speed is not modelled. |
| c) lateral action | Partial: turning, lane change, U-turn. Double lane change left / right is not modelled. |
| d) mixed action | Partial: parking manoeuvre. |
| e) state | Not modelled |
| f) role (yielding / prioritized) | Not modelled; MotionYield is related |
| g) enhancing conspicuity | Not modelled; BehaviourSignalling is related. Open question (section 11). |
| h) visibility | Not modelled |
| i) collision information | Not modelled |

Further ISO 34504:2024 tags without a counterpart:

- Scenery: driveway (4.4.5.1 i)), curved left / right (4.4.5.2), road surface
  marking (4.4.5.6), special structures parking area / garage / skyway / ferry
  ramp (4.4.5.9), emergency corridor (4.4.5.11), edge unstructured / covered by
  snow (4.4.5.5), raised manhole cover (4.4.5.7).
- Signs: supplementary, corrupted, blurred (4.4.5.4).
- Environment: gust and freezing rain (4.4.6.1), direct sun glare (4.4.6.3),
  V2O (4.4.6.4).

## 11. Open questions and follow-ups

Open questions raised on the pull request:

1. **Taxonomy hierarchy.** Enum values carry the hierarchy only in notes
   (e.g. RoundaboutCompactSignalised under RoundaboutCompact). Use `is_a` on
   permissible values or `skos:broader`? ISO 34503, 12.4/12.5 relies on parent
   attributes for include / exclude statements.
2. **Behaviour actor.** BSI Flex 1891, 4.2 requires the behaviour taxonomy to
   cover the subject vehicle and other actors. Only acceleration has an ego /
   traffic agent split. Add a general actor dimension, or revert the split?
3. **Internal ontology.** Apply the renames of section 9 in the internal
   OpenLABEL ontology as well, with the old names as aliases?
4. **RoadUser and conspicuity tags.** Reinstate `RoadUser` (ISO 34504, 4.4.4.1)
   and the conspicuity tags (ISO 34504, 4.4.4.7: left / right signal, hazard
   light, horn, siren, gesture), or keep them as not modelled?

Follow-ups (separate issues):

- Child-to-parent rules (e.g. MotionLaneChangeLeft ⇒ MotionLaneChange,
  MotionAccelerateEgo ⇒ MotionAccelerate) and negative fixtures for them.
- Sun position applies to daytime only (ISO 34503, 10.4 a) 1)).
- Particulates are modelled twice (boolean flags and EnvironmentParticulates);
  keep only a multivalued enum.
- Cardinality: DrivableAreaSurfaceCondition, DrivableAreaSurfaceFeature,
  IlluminationArtificial, SceneryZone, Scenery*Structure and Signs* are
  single-valued although combinations are normal.
- Connectivity: nest the technology under each communication type and give
  latency / throughput values.
- OWL class names end in `Enum` (e.g. TrafficAgentTypeEnum); consider labels
  with the standard terms.
