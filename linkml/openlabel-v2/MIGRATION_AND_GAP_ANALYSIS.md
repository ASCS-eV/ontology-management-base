# OpenLABEL v2 (`2.0.0-alpha`) Migration and Gap Analysis

## Scope and relationship to ASAM OpenLABEL V1.0.0

`openlabel-v2` (`https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha`) is a major, intentionally breaking evolution of scenario tagging aligned with:

- **ISO 34503:2023** (ODD taxonomy, Clauses 8 to 11)
- **PAS 1883:2025** (motor vehicle, VRU, and UK National Risk Register extensions, Clause 5)
- **BSI Flex 1891 v1.0:2025-01** (behaviour taxonomy, partial alignment: optional `behaviourActor` role; full per-actor dynamic entity graph deferred)
- **ISO 34504:2024** (scenario categorization, Clause 4.4) and **ISO 34501:2022** (terms 3.3, 3.15, 3.16, 3.18, 3.20)

Use `openlabel` (`v1.1.0-alpha`, `artifacts/openlabel/`) when strict ASAM OpenLABEL V1.0.0 compatibility is required. `imports/openlabel/` holds verbatim ASAM OpenLABEL V1.0.0.

Tags describe conditions and behaviours present in a scenario under open-world semantics (ISO 34504:2024, 4.4.4 and 4.4.7). An absent tag is unstated, and negation ("does not occur") is expressed in the ASAM JSON layer via `boundary_list`. "Subject vehicle" denotes the ego or host vehicle (ISO 34501:2022, Term 3.3); behaviour descriptions use "actor" (ISO 34501:2022, Term 3.16).

## Migration from `openlabel` (`v1.1.0-alpha`) to `openlabel-v2` (`v2.0.0-alpha`)

Compact prefix-free JSON-LD documents migrate by swapping the single `@context` line from `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/context` to `https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/context` and running `onto-validate`. Unchanged tags keep validating; renamed or removed tags fail `UndeclaredClassShape` with the exact term to update.

### Removed ASAM V1.0.0 / `v1.1.0-alpha` classes (11)

| Removed class | Reason | Replacement in `v2.0.0-alpha` |
|---|---|---|
| `ParticulatesMarine` | Dropped in ISO 34503:2023 (PAS 1883:2020 only) | None |
| `SurfaceConditionMirage` | Dropped in ISO 34503:2023 (PAS 1883:2020 only) | None |
| `V2iCellular`, `V2iSatellite`, `V2iWifi` | Combined communication type and technology replaced by orthogonal ISO 34503:2023, 10.5 a) 1) and 2) branches | Combine `CommunicationV2I` with `CommunicationTechnologyCellular`, `CommunicationTechnologySatellite`, or `CommunicationTechnologyWLAN` |
| `V2vCellular`, `V2vSatellite`, `V2vWifi` | Combined communication type and technology replaced by orthogonal ISO 34503:2023, 10.5 a) 1) and 2) branches | Combine `CommunicationV2V` with `CommunicationTechnologyCellular`, `CommunicationTechnologySatellite`, or `CommunicationTechnologyWLAN` |
| `MotionAway`, `MotionTowards`, `MotionTurn` | Superseded by BSI Flex 1891 v1.0:2025-01, 5.4 manoeuvre taxonomy | Use specific vehicle or non-vehicle manoeuvre classes (`MotionTurnLeft*`, `MotionTurnRight*`, `MotionTurnabout`, `MotionNonVehicleTurnLeft`, `MotionNonVehicleTurnRight`, relative manoeuvres) |

### Renamed ASAM V1.0.0 / `v1.1.0-alpha` classes

Every renamed class carries its former released identifier in `skos:altLabel` (`aliases`) and maps to both `openlabel:` (`v1.1.0-alpha`) and `asam_openlabel:` via `skos:exactMatch` (or `skos:broadMatch` / `skos:closeMatch` where semantic scope shifted).

| `v1.1.0-alpha` / ASAM V1.0.0 | `v2.0.0-alpha` | Mapping |
|---|---|---|
| `BehaviourCommunication` | `BehaviourSignalling` | `skos:exactMatch` |
| `CommunicationV2i` / `CommunicationV2v` | `CommunicationV2I` / `CommunicationV2V` | `skos:exactMatch` |
| `HumanAnimalRider` | `RoadUserHorseRider` | `skos:exactMatch` |
| `HumanMotorcyclist` | `HumanMotorcycle` | `skos:exactMatch` |
| `HumanWheelchairUser` | `HumanWheelchair` | `skos:exactMatch` (`VehicleWheelchair` linked via `skos:closeMatch`) |
| `IlluminationDay` | `IlluminationDaytime` | `skos:exactMatch` |
| `LowLightAmbient` | `IlluminationLowAmbient` | `skos:exactMatch` (`IlluminationLowLight` linked via `skos:broadMatch`) |
| `LowLightNight` | `IlluminationNightTime` | `skos:exactMatch` |
| `IntersectionGradeSeperated` | `IntersectionGradeSeparated` | `skos:exactMatch` |
| `MotorwayManaged` / `MotorwayUnmanaged` | `RoadTypeMotorwayManaged` / `RoadTypeMotorwayUnmanaged` | `skos:exactMatch` |
| `Roundabout<Size>Signal` / `Roundabout<Size>Nosignal` (5 sizes) | `Roundabout<Size>Signalised` / `Roundabout<Size>NonSignalised` | `skos:exactMatch` |
| `MotionUTurn` | `MotionTurnabout` | `skos:exactMatch` |
| `MotionCross` / `MotionWalk` / `MotionRun` / `MotionSlide` | `MotionNonVehicleCross` / `MotionNonVehicleWalk` / `MotionNonVehicleRun` / `MotionNonVehicleSlide` | `skos:exactMatch` |

## Not modelled and tracked follow-ups

- **ISO 34503:2023 Clause 12 and PAS 1883:2025 Clause 4:** ODD include/exclude/conditional statements (schema describes scenario conditions, not ODD specifications).
- **PAS 1883:2025, 5.3:** Traffic agent appearance characteristics (dimensions, colour, lighting features, handled/mounted relations).
- **ISO 34503:2023 optional attributes:** Sign language/quality (9.3.5), wind direction/gust/Beaufort classes (10.2.3), per-particulate intensity/size binding (10.3), humidity/pressure/hail/freezing rain/solar flares (10.4), communication signal strength and numeric latency/throughput (10.5), stationary/moving agent state and relative position (11.1), pre-defined routes and vehicle weight (11.2).
- **ISO 34504:2024 and BSI Flex 1891 follow-ups:**
  - Full per-actor `DynamicEntity` grouping, role towards subject vehicle (4.4.4.6), temporal tag order (4.4.9), and relative manoeuvre target entity links (Flex 5.4.3.1).
  - Scenario assignment metadata in 4.4.7 (usage, source, execution platform, indicator, abstraction level, scenario type) and intended test usage (4.4.8).
  - Minimum number of lanes (4.4.5.3 c)), driveway (4.4.5.1 i)), curved left/right (4.4.5.2), road surface marking (4.4.5.6), parking area/garage/skyway/ferry ramp (4.4.5.9), emergency corridor (4.4.5.11), unstructured/snow-covered edge (4.4.5.5), raised manhole cover (4.4.5.7), supplementary/corrupted/blurred signs (4.4.5.4), direct sun glare (4.4.6.3), V2O (4.4.6.4), and extended conspicuity sub-tags beyond the 8 ASAM classes (4.4.4.7).
- **Quantitative extensions:** `motionAccelerateValue`, `motionDecelerateValue`, and `motionDriveValue` (and their `*Range` counterparts) are schema extensions beyond Flex 1891 and ISO 34504, which do not quantify manoeuvres.
