## scenario Properties

An ontology with common classes to describe a scenario asset.

### Class Diagram

```mermaid
classDiagram
class Class_definition_for_Content
class Class_definition_for_DataSource
class Class_definition_for_DomainSpecification
class Class_definition_for_Format
class Class_definition_for_Quality
class Class_definition_for_Quantity
class Class_definition_for_Scenario
class Content_or_OpenLABEL_Dynamic_Annotation
```

### Class Hierarchy

- Class definition for Content (https://w3id.org/ascs-ev/envited-x/scenario/v6/Content)
- Class definition for DataSource (https://w3id.org/ascs-ev/envited-x/scenario/v6/DataSource)
- Class definition for DomainSpecification (https://w3id.org/ascs-ev/envited-x/scenario/v6/DomainSpecification)
- Class definition for Format (https://w3id.org/ascs-ev/envited-x/scenario/v6/Format)
- Class definition for Quality (https://w3id.org/ascs-ev/envited-x/scenario/v6/Quality)
- Class definition for Quantity (https://w3id.org/ascs-ev/envited-x/scenario/v6/Quantity)
- Class definition for Scenario (https://w3id.org/ascs-ev/envited-x/scenario/v6/Scenario)
- Content or OpenLABEL Dynamic Annotation (https://w3id.org/ascs-ev/envited-x/scenario/v6/ContentOrDynamicAnnotation)

### Class Definitions

|Class|IRI|Description|Parents|
|---|---|---|---|
|Class definition for Content|https://w3id.org/ascs-ev/envited-x/scenario/v6/Content|Defines the content of the scenario asset, such as time, abstraction level, and links.|Content|
|Class definition for DataSource|https://w3id.org/ascs-ev/envited-x/scenario/v6/DataSource|Defines which data resources were used to create the scenario asset.|DataSource|
|Class definition for DomainSpecification|https://w3id.org/ascs-ev/envited-x/scenario/v6/DomainSpecification|Scenario DomainSpecification containing additional metadata information of the simulation asset.|DomainSpecification|
|Class definition for Format|https://w3id.org/ascs-ev/envited-x/scenario/v6/Format|Contains properties that describe the format of the scenario asset.|Format|
|Class definition for Quality|https://w3id.org/ascs-ev/envited-x/scenario/v6/Quality|Contains properties that describe the accuracy of objects and the calibration of the scenario asset.|Quality|
|Class definition for Quantity|https://w3id.org/ascs-ev/envited-x/scenario/v6/Quantity|Contains properties that describe the quantity of the scenario asset (e.g., number of traffic objects, controllers).|Quantity|
|Class definition for Scenario|https://w3id.org/ascs-ev/envited-x/scenario/v6/Scenario|General properties for defining a scenario asset, including format, content, data sources, quantity, and quality attributes.|SimulationAsset|
|Content or OpenLABEL Dynamic Annotation|https://w3id.org/ascs-ev/envited-x/scenario/v6/ContentOrDynamicAnnotation|Combines Scenario content with OpenLABEL's dynamic annotation types: OddEnvironment, OddDynamicElements, Behaviour, and RoadUser.||

## Prefixes

- environment-model: <https://w3id.org/ascs-ev/envited-x/environment-model/v5/>
- envited-x: <https://w3id.org/ascs-ev/envited-x/envited-x/v4/>
- georeference: <https://w3id.org/ascs-ev/envited-x/georeference/v6/>
- gx: <https://w3id.org/gaia-x/development#>
- hdmap: <https://w3id.org/ascs-ev/envited-x/hdmap/v6/>
- manifest: <https://w3id.org/ascs-ev/envited-x/manifest/v6/>
- openlabel: <https://openlabel.asam.net/V1-0-0/ontologies/>
- owl: <http://www.w3.org/2002/07/owl#>
- rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
- scenario: <https://w3id.org/ascs-ev/envited-x/scenario/v6/>
- sh: <http://www.w3.org/ns/shacl#>
- skos: <http://www.w3.org/2004/02/skos/core#>
- xsd: <http://www.w3.org/2001/XMLSchema#>

### SHACL Properties

#### manifest:hasReferencedArtifacts {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasreferencedartifacts .property-anchor }
#### scenario:abstractionLevel {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-abstractionlevel .property-anchor }
#### scenario:accuracyObjects {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-accuracyobjects .property-anchor }
#### scenario:aim {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-aim .property-anchor }
#### scenario:calibration {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-calibration .property-anchor }
#### scenario:controllers {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-controllers .property-anchor }
#### scenario:country {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-country .property-anchor }
#### scenario:countrySpecificSign {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-countryspecificsign .property-anchor }
#### scenario:countrySpecificTrafficParticipants {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-countryspecifictrafficparticipants .property-anchor }
#### scenario:criticalityFactors {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-criticalityfactors .property-anchor }
#### scenario:customCommands {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-customcommands .property-anchor }
#### scenario:entityTypes {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-entitytypes .property-anchor }
#### scenario:formatType {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-formattype .property-anchor }
#### scenario:hasContent {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hascontent .property-anchor }
#### scenario:hasDataSource {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasdatasource .property-anchor }
#### scenario:hasDomainSpecification {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasdomainspecification .property-anchor }
#### scenario:hasFormat {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasformat .property-anchor }
#### scenario:hasGeoreference {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasgeoreference .property-anchor }
#### scenario:hasManifest {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasmanifest .property-anchor }
#### scenario:hasQuality {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasquality .property-anchor }
#### scenario:hasQuantity {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasquantity .property-anchor }
#### scenario:hasResourceDescription {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasresourcedescription .property-anchor }
#### scenario:movementDescription {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-movementdescription .property-anchor }
#### scenario:numberTrafficObjects {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-numbertrafficobjects .property-anchor }
#### scenario:permanentTrafficObjects {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-permanenttrafficobjects .property-anchor }
#### scenario:scenarioCategory {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-scenariocategory .property-anchor }
#### scenario:sourceDescription {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-sourcedescription .property-anchor }
#### scenario:sourceType {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-sourcetype .property-anchor }
#### scenario:sunAzimuth {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-sunazimuth .property-anchor }
#### scenario:temporaryTrafficObjects {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-temporarytrafficobjects .property-anchor }
#### scenario:timeDate {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-timedate .property-anchor }
#### scenario:usedStandardFunctions {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-usedstandardfunctions .property-anchor }
#### scenario:version {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-version .property-anchor }
#### scenario:weatherSummary {: #prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-weathersummary .property-anchor }

|Shape|Property prefix|Property|MinCount|MaxCount|Description|Datatype/NodeKind|Filename|
|---|---|---|---|---|---|---|---|
|ScenarioShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasresourcedescription"></a>hasResourceDescription|1|1|||scenario.shacl.ttl|
|ScenarioShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasdomainspecification"></a>hasDomainSpecification|1|1|||scenario.shacl.ttl|
|ScenarioShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasmanifest"></a>hasManifest|1|1|||scenario.shacl.ttl|
|ScenarioManifestConstraints|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasreferencedartifacts"></a>hasReferencedArtifacts|||||scenario.shacl.ttl|
|DomainSpecificationShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hascontent"></a>hasContent|1||Attributes describing the content of the scenario.||scenario.shacl.ttl|
|DomainSpecificationShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasformat"></a>hasFormat|1|1|File format details of the scenario.||scenario.shacl.ttl|
|DomainSpecificationShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasquality"></a>hasQuality|0|1|Quality metrics of the scenario.||scenario.shacl.ttl|
|DomainSpecificationShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasquantity"></a>hasQuantity|1|1|Quantitative metrics describing the scenario.||scenario.shacl.ttl|
|DomainSpecificationShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasdatasource"></a>hasDataSource|0|1|Data sources used to create the scenario.||scenario.shacl.ttl|
|DomainSpecificationShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-hasgeoreference"></a>hasGeoreference|0|1|Georeferencing information for the scenario.||scenario.shacl.ttl|
|FormatShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-formattype"></a>formatType||1|Defines the type of data format used for the scenario asset.||scenario.shacl.ttl|
|FormatShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-version"></a>version||1|Defines the version of the data format used for the scenario asset.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-abstractionlevel"></a>abstractionLevel||1|Specifies the abstraction level (as defined in the Pegasus project and extended by ASAM OpenSCENARIO DSL v2.2.0 §3.2) of the scenario asset.||scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-timedate"></a>timeDate|0|1|Optionally specifies the time associated with the scenario asset (e.g., time of recording or time of event for a synthetic scenario).|<http://www.w3.org/2001/XMLSchema#dateTime>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-aim"></a>aim|0|1|Defines the purpose of the scenario asset.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-usedstandardfunctions"></a>usedStandardFunctions|0|1|Specifies which functions (e.g., actions) from the standard are utilized.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-movementdescription"></a>movementDescription||1|Indicates the type of movement employed by traffic participants according to the ASAM OpenSCENARIO standard.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-customcommands"></a>customCommands|0|1|Defines scenario- or domain-specific commands or actions used in the scenario asset.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-sunazimuth"></a>sunAzimuth|0||Defines the azimuth of the sun in degrees.|<http://www.w3.org/2001/XMLSchema#float>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-countryspecificsign"></a>countrySpecificSign|0|1|Indicates which country-specific traffic signs are used in the scenario asset.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-countryspecifictrafficparticipants"></a>countrySpecificTrafficParticipants|0|1|Indicates which country-specific participants are used in the scenario asset.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-country"></a>country|0|1|Indicates the country of origin for the scenario asset.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-entitytypes"></a>entityTypes|0||Specifies the types of traffic entities present in the scenario. Union of the ASAM OpenSCENARIO XML V1.4.0 VehicleCategory, PedestrianCategory and MiscObjectCategory enumerations (40 values), as defined in submodules/asam-openx-standards/standards/asam-openscenario-xml/schema/OpenSCENARIO.xsd. V1.4.0 added ten vehicle categories over v1.3.1: aircraft, heavyTruck, landVehicle, micromobilityDevice, motorcycle, other, semitractor, standupScooter, watercraft and workMachine. One of them, 'other', is ASAM's own catch-all, so the enumeration admits an explicit unspecified-vehicle value while remaining closed to arbitrary strings. No value in any of the three enumerations is deprecated. Note motorcycle and motorbike coexist: motorcycle is the OpenSCENARIO spelling, motorbike the ASAM OpenDRIVE e_objectType one, and both are accepted so cross-domain assets stay valid.||scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-scenariocategory"></a>scenarioCategory|0|1|Classifies the scenario by maneuver type. Derived from CRUISE scenario concepts (Zipfl et al. 2023) and VVM Deliverable D13 (Scholtes et al. 2023, §5.2).||scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-weathersummary"></a>weatherSummary|0|1|Coarse weather/environment classification. Deliberately NOT set-equal to any ASAM enumeration: it is an ENVITED-X classification harmonised with ASAM OpenSCENARIO XML V1.4.0 (PrecipitationType: dry, rain, snow; FractionalCloudCover: zeroOktas to nineOktas) and ASAM OSI v3 EnvironmentalConditions (Precipitation, Fog, AmbientIllumination), collapsing those finer-grained vocabularies into search-friendly categories. Do not register it as an enumeration drift target - unlike scenario:entityTypes, no standard enumeration is being transcribed here.||scenario.shacl.ttl|
|ContentShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-criticalityfactors"></a>criticalityFactors|0||Safety-relevant factors present in the scenario. Derived from criticality phenomena catalog (Westhofen et al. 2022, IEEE OJITS, §IV.A, Table 3).||scenario.shacl.ttl|
|QuantityShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-temporarytrafficobjects"></a>temporaryTrafficObjects||1|Specifies the total number of temporary traffic objects defined in the scenario asset.|<http://www.w3.org/2001/XMLSchema#integer>|scenario.shacl.ttl|
|QuantityShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-numbertrafficobjects"></a>numberTrafficObjects||1|Specifies the total number of traffic objects defined in the scenario asset.|<http://www.w3.org/2001/XMLSchema#integer>|scenario.shacl.ttl|
|QuantityShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-controllers"></a>controllers|0||Specifies the simulation core controllers (internal or external) used in the scenario.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|QuantityShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-permanenttrafficobjects"></a>permanentTrafficObjects||1|Specifies the total number of permanent traffic objects defined in the scenario asset.|<http://www.w3.org/2001/XMLSchema#integer>|scenario.shacl.ttl|
|QualityShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-accuracyobjects"></a>accuracyObjects|0|1|Defines the accuracy of moving objects in the scenario asset (only applicable for scenarios based on real measurements).|<http://www.w3.org/2001/XMLSchema#float>|scenario.shacl.ttl|
|QualityShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-calibration"></a>calibration|0|1|Describes the calibration steps performed prior to the measurements.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
|DataSourceShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-sourcetype"></a>sourceType|0|1|Specifies the category of source data used to create the scenario.||scenario.shacl.ttl|
|DataSourceShape|scenario|<a id="prop-https---w3id-org-ascs-ev-envited-x-scenario-v6-sourcedescription"></a>sourceDescription|0|1|Provides a detailed description of the source data used.|<http://www.w3.org/2001/XMLSchema#string>|scenario.shacl.ttl|
