# OpenLABEL v2 (`2.0.0-alpha`) migration and gap analysis

## Scope and relationship to ASAM OpenLABEL V1.0.0

`openlabel-v2` (`https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha`) is a major, breaking evolution of scenario tagging aligned with:

- **ISO 34503:2023** (ODD taxonomy, Clauses 8 to 11)
- **PAS 1883:2025** (motor vehicle, VRU, and UK National Risk Register extensions, Clause 5)
- **BSI Flex 1891 v1.0:2025-01** (partial behaviour alignment: optional `behaviourActor` role; full per-actor dynamic entity grouping and relative target links deferred; subclause citations remain draft pending verification against the published BSI Flex 1891 document)
- **ISO 34504:2024** (scenario categorization, Clause 4.4) and **ISO 34501:2022** (Terms 3.3, 3.15, 3.16, 3.18, and 3.20)

Use `openlabel` (`v1.1.0-alpha`, `artifacts/openlabel/`) when strict ASAM OpenLABEL V1.0.0 compatibility is required. `imports/openlabel/` holds verbatim ASAM OpenLABEL V1.0.0. `artifacts/openlabel-v1.0.0/` is the legacy hand-maintained domain still imported by `hdmap/v6` and `scenario/v6`.

Publishing notes:

- W3ID `.../openlabel/latest/` stays on `openlabel` (`v1.1.0-alpha`) while `openlabel-v2` is prerelease (`2.0.0-alpha`).
- `openlabel-v2` ships only the RDF semantic model (OWL, SHACL, JSON-LD context) and no structural JSON Schema (`openlabel.schema.json` belongs to `openlabel` `v1.1.0-alpha`).
- `openlabel-v2` omits `owl:priorVersion` because it intentionally breaks compatibility with `v1.1.0-alpha` and ASAM V1.0.0. Class and slot equivalence is recorded individually via `skos:exactMatch`, `skos:broadMatch`, `skos:narrowMatch`, and `skos:closeMatch`.
- **Naming convention (`rdfs:label` = identifier).** Following `openlabel` (`v1.1.0-alpha`) and ASAM OpenLABEL V1.0.0, classes and slots omit LinkML `title` so `rdfs:label` equals the PascalCase or camelCase vocabulary identifier (for example `MotionCutAcross`), while prose meanings live in `skos:definition` and former released identifiers live in `skos:altLabel`.
- **RDFS validation and JSON-LD decimal serialization.** Compact `openlabel-v2` JSON-LD documents omit nested `@type` on monomorphic `*Range` (`QuantitativeValue`) objects and rely on `rdfs:range` entailment, so validate them with RDFS inference (`inference="rdfs"`). Serialize fractional `xsd:decimal` values (including `minValue` and `maxValue`) as JSON strings (for example `"0.5"`), because unquoted JSON floats expand to `xsd:double` in JSON-LD 1.1 and fail `sh:datatype xsd:decimal`.

Tags describe conditions and behaviours present in a scenario under open-world semantics (ISO 34504:2024, 4.4.4 to 4.4.7 and 4.4.9). An absent tag is unstated. In the ASAM OpenLABEL V1.0.0 JSON layer (Section 8.2.2), `boundary_list` and `boundary_mode` define the closed-world subset where absent tags inside the subset are negated while tags outside remain open-world. "Subject vehicle" denotes the ego or host vehicle (ISO 34501:2022, Term 3.3). Behaviour descriptions use "actor" (ISO 34501:2022, Term 3.16).

## Migration from `openlabel` (`v1.1.0-alpha`) to `openlabel-v2` (`v2.0.0-alpha`)

Compact prefix-free JSON-LD documents migrate by swapping the single `@context` line from `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/context` to `https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/context` and running `onto-validate`. Unchanged tags keep validating. Removed or renamed tags fail `UndeclaredClassShape` with the exact term to update.

### Removed or merged ASAM V1.0.0 / `v1.1.0-alpha` classes (14)

Eleven classes have no replacement or were split orthogonally, and three classes (`IlluminationLowLight`, `VehicleWheelchair`, `VehicleMotorcycle`) were merged or split into sibling classes and fail `UndeclaredClassShape` if left unchanged.

| Legacy class | Reason | Replacement in `v2.0.0-alpha` |
|---|---|---|
| `ParticulatesMarine` | Dropped in ISO 34503:2023 (PAS 1883:2020 only) | None |
| `SurfaceConditionMirage` | Dropped in ISO 34503:2023 (PAS 1883:2020 only) | None |
| `V2iCellular`, `V2iSatellite`, `V2iWifi` | Combined communication type and technology replaced by orthogonal ISO 34503:2023, 10.5 a) 1) and 2) branches | Combine `CommunicationV2I` with `CommunicationTechnologyCellular`, `CommunicationTechnologySatellite`, or `CommunicationTechnologyWLAN` |
| `V2vCellular`, `V2vSatellite`, `V2vWifi` | Combined communication type and technology replaced by orthogonal ISO 34503:2023, 10.5 a) 1) and 2) branches | Combine `CommunicationV2V` with `CommunicationTechnologyCellular`, `CommunicationTechnologySatellite`, or `CommunicationTechnologyWLAN` |
| `MotionAway`, `MotionTowards`, `MotionTurn` | Superseded by BSI Flex 1891 v1.0:2025-01, 5.4 manoeuvre taxonomy | Use specific vehicle or non-vehicle manoeuvre classes (`MotionTurnLeft*`, `MotionTurnRight*`, `MotionTurnabout`, `MotionNonVehicleTurnLeft`, `MotionNonVehicleTurnRight`, relative manoeuvres) |
| `IlluminationLowLight` | Split into separate night and twilight siblings under `IlluminationNatural` (ISO 34503:2023, 10.4 a) 2)) | Use `IlluminationNightTime` and/or `IlluminationLowAmbient` (both carry `skos:broadMatch`) |
| `VehicleWheelchair` | Consolidated under VRU composite `HumanWheelchair` (PAS 1883:2025, 5.2) | Use `HumanWheelchair` (carries `skos:closeMatch`) |
| `VehicleMotorcycle` | Motorcycle is a VRU in PAS 1883:2025, 5.2 and ISO 34504:2024, 4.4.4.1 c), not a motor-vehicle subclass under 5.1 | Use `HumanMotorcycle` (carries `skos:closeMatch`) |

### Renamed ASAM V1.0.0 / `v1.1.0-alpha` classes (27)

Every renamed class keeps its former released identifier in `skos:altLabel` (`aliases`) and carries the semantically truthful SKOS mapping (`skos:exactMatch`, `skos:broadMatch`, `skos:narrowMatch`, or `skos:closeMatch`) to both `openlabel_v1:` (`v1.1.0-alpha`) and `asam_openlabel:`.

| `v1.1.0-alpha` / ASAM V1.0.0 | `v2.0.0-alpha` | Mapping |
|---|---|---|
| `BehaviourCommunication` | `BehaviourSignalling` | `skos:narrowMatch` (v2 adds `InternalSignalling`) |
| `CommunicationV2i` / `CommunicationV2v` | `CommunicationV2I` / `CommunicationV2V` | `skos:exactMatch` |
| `HumanAnimalRider` | `RoadUserHorseRider` | `skos:broadMatch` (horses are a subset of animals) |
| `HumanMotorcyclist` | `HumanMotorcycle` | `skos:closeMatch` (PAS 1883:2025 composite equipment and rider) |
| `HumanWheelchairUser` | `HumanWheelchair` | `skos:closeMatch` (PAS 1883:2025 composite equipment and user) |
| `IlluminationDay` | `IlluminationDaytime` | `skos:exactMatch` |
| `LowLightAmbient` | `IlluminationLowAmbient` | `skos:exactMatch` |
| `LowLightNight` | `IlluminationNightTime` | `skos:exactMatch` |
| `IntersectionGradeSeperated` | `IntersectionGradeSeparated` | `skos:exactMatch` |
| `MotorwayManaged` / `MotorwayUnmanaged` | `RoadTypeMotorwayManaged` / `RoadTypeMotorwayUnmanaged` | `skos:exactMatch` |
| `Roundabout<Size>Signal` / `Roundabout<Size>Nosignal` (5 sizes) | `Roundabout<Size>Signalised` / `Roundabout<Size>NonSignalised` | `skos:exactMatch` |
| `MotionUTurn` | `MotionTurnabout` | `skos:narrowMatch` (v2 covers all 180-degree turnabouts) |
| `MotionCross` | `MotionNonVehicleCross` | `skos:broadMatch` (v2 restricts to non-vehicle actors) |
| `MotionWalk` / `MotionRun` / `MotionSlide` | `MotionNonVehicleWalk` / `MotionNonVehicleRun` / `MotionNonVehicleSlide` | `skos:closeMatch` (speed bands and scope shifted) |

### Changed slots from `v1.1.0-alpha`

| Slot | Change in `v2.0.0-alpha` |
|---|---|
| `ownerName` | Widened to multivalued (`string` list) to support co-owned assets. |
| `subjectVehicleSpeedValue` | Widened from `xsd:nonNegativeInteger` to non-negative `xsd:decimal`. |
| `trafficAgentDensityValue`, `trafficFlowRateValue` | Widened from `xsd:nonNegativeInteger` to non-negative `xsd:decimal`. |
| `trafficVolumeValue` | ASAM OpenLABEL V1.0.0 defined distance-weighted volume (`vehicle km`), so `asam_openlabel:trafficVolumeValue` is a `skos:closeMatch`. `v1.1.0-alpha` already adopted ISO 34503:2023's count of agents passing a reference point (`skos:exactMatch`; `v1.1.0-alpha`'s `exactMatch` to ASAM should change to `closeMatch` in a v1.1 follow-up). `v2.0.0-alpha` requires `trafficVolumeTimePeriod` whenever `trafficVolumeValue` or `trafficVolumeRange` is present (ISO 34503:2023, 11.1 `shall`). |
| `unitText` | Added on `QuantitativeValue`, `ParticulatesIntensity`, and `ParticulatesSize` so specifiers can state units. |

## Not modelled and tracked follow-ups

- **ISO 34503:2023 Clause 12 and PAS 1883:2025 Clause 4:** ODD include, exclude, and conditional statements. This schema describes conditions present in a scenario, not ODD specifications.
- **PAS 1883:2025, 5.3:** Traffic agent appearance characteristics (dimensions, colour, lighting features, handled and mounted relations).
- **ISO 34503:2023 deferred `should`, `shall`, and `may` attributes:**
  - `9.2` zone identifiers on `ZoneGeoFenced` and `ZoneRegion`.
  - `9.3.3` road `camber` alongside banking.
  - `9.3.5` sign messaging mode (variable versus uniform), operation duration (full-time versus temporary), sign language, and sign quality.
  - `10.2.3` wind averaging time interval (`should`, 2 min to 10 min), 3 s gust peak (`should`), wind direction, and Beaufort classes.
  - `10.2.4` rainfall averaging time interval and spatial scale (`should`), plus qualitative rainfall and snowfall (`10.2.5`) bands.
  - `10.3` per-particulate intensity and size binding to a specific particulate species.
  - `10.4` quantitative natural illuminance in lux, qualitative cloudiness bands, humidity, pressure, hail, freezing rain, and solar flares.
  - `10.5` communication signal strength, numeric latency, and throughput.
  - `11.1` stationary versus moving agent state and relative position (mandatory `trafficVolumeTimePeriod` enforcement is implemented in `v2.0.0-alpha` via `TrafficVolumeTimePeriodShape`; `v1.1.0-alpha`'s `trafficVolumeValue` `exactMatch` to ASAM should be narrowed to `closeMatch` in a v1.1 follow-up).
  - `11.2` pre-defined routes and vehicle weight.
- **ISO 34504:2024 and BSI Flex 1891 follow-ups (by clause):**
  - `4.4.4.1` granular vehicle/pedestrian/cyclist/animal sub-tags and `e)` inanimate obstacles.
  - `4.4.4.2` to `4.4.4.4` keeping speed, swerving left/right, double lane changes, and directional U-turns.
  - `4.4.4.5` state or initial state (longitudinal position, lateral position, direction, relative speed).
  - `4.4.4.6` role towards subject vehicle and per-actor `DynamicEntity` grouping (plus BSI Flex 1891 5.4.3.1 relative manoeuvre targets).
  - `4.4.4.7` extended conspicuity sub-tags beyond the 8 ASAM classes.
  - `4.4.4.8` visibility and occlusion states (`fully in view`, `partially blocked`, `fully blocked`).
  - `4.4.4.9` collision information (`collided`, `not collided`).
  - `4.4.5.1` to `4.4.5.12` driveway, curved left/right, 23 OpenDRIVE lane types, minimum lane count, vehicle restrictions, supplementary/corrupted/blurred/local signs, unstructured/snow-covered edges and solid barrier subtypes, road surface markings, raised manhole covers, intersection `other`, parking areas/garages/skyways/ferry ramps, emergency corridors, and geographic area hierarchy.
  - `4.4.6.1` to `4.4.6.5` sleet, graupel, hail, heaviest snow, direct sun glare, artificial illumination `other`, V2O, and qualitative traffic density.
  - `4.4.7` to `4.4.9` additional scenario metadata (usage, source, execution platform, indicator, abstraction level, scenario type), intended test usage, and temporal tag ordering.
- **Quantitative extensions:** `motionAccelerateValue`, `motionDecelerateValue`, and `motionDriveValue` (and their `*Range` counterparts) are schema extensions beyond Flex 1891 and ISO 34504. Acceleration, deceleration, and slope values are encoded as non-negative magnitudes.
