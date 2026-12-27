## ositrace Properties

An ontology with common classes to describe ASAM OSI trace files, including single-channel .osi and multi-channel .mcap formats.

### Class Diagram

```mermaid
classDiagram
class Channel
class Content
class DataSource
class DomainSpecification
class Event
class Format
class MovingObject
class OSITrace
class Quality
class Quantity
```

### Class Hierarchy

- Channel (https://w3id.org/ascs-ev/envited-x/ositrace/v7/Channel)
- Content (https://w3id.org/ascs-ev/envited-x/ositrace/v7/Content)
- DataSource (https://w3id.org/ascs-ev/envited-x/ositrace/v7/DataSource)
- DomainSpecification (https://w3id.org/ascs-ev/envited-x/ositrace/v7/DomainSpecification)
- Event (https://w3id.org/ascs-ev/envited-x/ositrace/v7/Event)
- Format (https://w3id.org/ascs-ev/envited-x/ositrace/v7/Format)
- MovingObject (https://w3id.org/ascs-ev/envited-x/ositrace/v7/MovingObject)
- OSITrace (https://w3id.org/ascs-ev/envited-x/ositrace/v7/OSITrace)
- Quality (https://w3id.org/ascs-ev/envited-x/ositrace/v7/Quality)
- Quantity (https://w3id.org/ascs-ev/envited-x/ositrace/v7/Quantity)

### Class Definitions

|Class|IRI|Description|Parents|
|---|---|---|---|
|Channel|https://w3id.org/ascs-ev/envited-x/ositrace/v7/Channel|An OSI channel of a multi-channel trace file: a data stream of serialized messages of one OSI top-level type, written with one OSI schema version and one protobuf version. Linked from ositrace:Format via ositrace:hasChannel. Channels of the file that carry no ASAM OSI messages are not described.||
|Content|https://w3id.org/ascs-ev/envited-x/ositrace/v7/Content|Attributes for the content of ASAM OSI trace files.|Content|
|DataSource|https://w3id.org/ascs-ev/envited-x/ositrace/v7/DataSource|Attributes for the origin of an ASAM OSI trace file: the data sources and the system it was created with, who created it and when.|DataSource|
|DomainSpecification|https://w3id.org/ascs-ev/envited-x/ositrace/v7/DomainSpecification|OSI trace DomainSpecification containing additional metadata information of the simulation asset.|DomainSpecification|
|Event|https://w3id.org/ascs-ev/envited-x/ositrace/v7/Event|Attributes for an event of interest in ASAM OSI trace files.||
|Format|https://w3id.org/ascs-ev/envited-x/ositrace/v7/Format|Attributes for the format of ASAM OSI trace files, covering both single-channel .osi/.txth files and multi-channel MCAP containers.|Format|
|MovingObject|https://w3id.org/ascs-ev/envited-x/ositrace/v7/MovingObject|Attributes for moving objects in ASAM OSI trace files.||
|OSITrace|https://w3id.org/ascs-ev/envited-x/ositrace/v7/OSITrace|Attributes for ASAM OSI trace files.|SimulationAsset|
|Quality|https://w3id.org/ascs-ev/envited-x/ositrace/v7/Quality|Attributes for the quality of ASAM OSI trace files.|Quality|
|Quantity|https://w3id.org/ascs-ev/envited-x/ositrace/v7/Quantity|Attributes for the quantity of ASAM OSI trace files.|Quantity|

## Prefixes

- envited-x: <https://w3id.org/ascs-ev/envited-x/envited-x/v4/>
- georeference: <https://w3id.org/ascs-ev/envited-x/georeference/v6/>
- manifest: <https://w3id.org/ascs-ev/envited-x/manifest/v6/>
- ositrace: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/>
- rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
- rdfs: <http://www.w3.org/2000/01/rdf-schema#>
- sh: <http://www.w3.org/ns/shacl#>
- xsd: <http://www.w3.org/2001/XMLSchema#>

### SHACL Properties

#### envited-x:hasContent {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hascontent .property-anchor }
#### envited-x:hasDataSource {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasdatasource .property-anchor }
#### envited-x:hasDomainSpecification {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasdomainspecification .property-anchor }
#### envited-x:hasFormat {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasformat .property-anchor }
#### envited-x:hasManifest {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasmanifest .property-anchor }
#### envited-x:hasQuality {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasquality .property-anchor }
#### envited-x:hasQuantity {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasquantity .property-anchor }
#### envited-x:hasResourceDescription {: #prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasresourcedescription .property-anchor }
#### ositrace:accuracyLaneModel2d {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracylanemodel2d .property-anchor }
#### ositrace:accuracyLaneModelHeight {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracylanemodelheight .property-anchor }
#### ositrace:accuracyObjects {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracyobjects .property-anchor }
#### ositrace:accuracySignals {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracysignals .property-anchor }
#### ositrace:authors {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-authors .property-anchor }
#### ositrace:calibration {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-calibration .property-anchor }
#### ositrace:compression {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-compression .property-anchor }
#### ositrace:creationTime {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-creationtime .property-anchor }
#### ositrace:description {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-description .property-anchor }
#### ositrace:fileFormat {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-fileformat .property-anchor }
#### ositrace:formatType {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-formattype .property-anchor }
#### ositrace:granularity {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-granularity .property-anchor }
#### ositrace:hasChannel {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-haschannel .property-anchor }
#### ositrace:hasContent {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hascontent .property-anchor }
#### ositrace:hasDataSource {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasdatasource .property-anchor }
#### ositrace:hasDomainSpecification {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasdomainspecification .property-anchor }
#### ositrace:hasEvent {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasevent .property-anchor }
#### ositrace:hasFormat {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasformat .property-anchor }
#### ositrace:hasGeoreference {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasgeoreference .property-anchor }
#### ositrace:hasHostMovingObject {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hashostmovingobject .property-anchor }
#### ositrace:hasManifest {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasmanifest .property-anchor }
#### ositrace:hasQuality {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasquality .property-anchor }
#### ositrace:hasQuantity {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasquantity .property-anchor }
#### ositrace:hasResourceDescription {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasresourcedescription .property-anchor }
#### ositrace:hasTargetMovingObject {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hastargetmovingobject .property-anchor }
#### ositrace:identifier {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-identifier .property-anchor }
#### ositrace:laneTypes {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-lanetypes .property-anchor }
#### ositrace:levelOfDetail {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-levelofdetail .property-anchor }
#### ositrace:maxOsiVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-maxosiversion .property-anchor }
#### ositrace:maxProtobufVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-maxprotobufversion .property-anchor }
#### ositrace:measurementSystem {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-measurementsystem .property-anchor }
#### ositrace:messageType {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-messagetype .property-anchor }
#### ositrace:minOsiVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-minosiversion .property-anchor }
#### ositrace:minProtobufVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-minprotobufversion .property-anchor }
#### ositrace:numberFrames {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-numberframes .property-anchor }
#### ositrace:numberOfChannels {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-numberofchannels .property-anchor }
#### ositrace:numberOfMessages {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-numberofmessages .property-anchor }
#### ositrace:osiTraceFormatVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-ositraceformatversion .property-anchor }
#### ositrace:osiVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-osiversion .property-anchor }
#### ositrace:precision {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-precision .property-anchor }
#### ositrace:protobufVersion {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-protobufversion .property-anchor }
#### ositrace:roadTypes {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-roadtypes .property-anchor }
#### ositrace:scenarioIdentifier {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-scenarioidentifier .property-anchor }
#### ositrace:startTime {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-starttime .property-anchor }
#### ositrace:stopTime {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-stoptime .property-anchor }
#### ositrace:tag {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-tag .property-anchor }
#### ositrace:time {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-time .property-anchor }
#### ositrace:topic {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-topic .property-anchor }
#### ositrace:trafficDirection {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-trafficdirection .property-anchor }
#### ositrace:usedDataSources {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-useddatasources .property-anchor }
#### ositrace:validationReport {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-validationreport .property-anchor }
#### ositrace:validationReportType {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-validationreporttype .property-anchor }
#### ositrace:version {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-version .property-anchor }
#### ositrace:zeroTime {: #prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-zerotime .property-anchor }

|Shape|Property prefix|Property|MinCount|MaxCount|Description|Datatype/NodeKind|Filename|
|---|---|---|---|---|---|---|---|
|ChannelShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-messagetype"></a>messageType|1|1|OSI top-level message type carried by this channel: the name of its schema record without the osi3 package (SensorView for osi3.SensorView).|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ChannelShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-topic"></a>topic|1|1|Name of the channel, unique within the trace file.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ChannelShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-numberofmessages"></a>numberOfMessages||1|Number of messages in this channel.|<http://www.w3.org/2001/XMLSchema#integer>|ositrace.shacl.ttl|
|ChannelShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-osiversion"></a>osiVersion|1|1|OSI schema version used by this channel.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ChannelShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-description"></a>description||1|Human-readable description of this channel, moving object, or event.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ChannelShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-protobufversion"></a>protobufVersion|1|1|Protobuf version used for serialization in this channel.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hashostmovingobject"></a>hasHostMovingObject|1|1|Host moving object in the trace file.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-starttime"></a>startTime|1|1|Exact start timestamp of the recorded trace (with explicit timezone offset or Z).|<http://www.w3.org/2001/XMLSchema#dateTime>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-lanetypes"></a>laneTypes|||Covered lane types from the ASAM OpenDRIVE V1.9.0 e_laneType enumeration. Deprecated values retained for existing assets: 'sidewalk' (use 'walking'), 'bus' and 'taxi' (use lane access), 'mwyEntry' (use 'entry'), 'mwyExit' (use 'exit'), 'special1', 'special2', 'special3', and 'bidirectional'.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-stoptime"></a>stopTime|1|1|Exact stop timestamp of the recorded trace (with explicit timezone offset or Z).|<http://www.w3.org/2001/XMLSchema#dateTime>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-roadtypes"></a>roadTypes|||Covered or used road types from the ASAM OpenDRIVE e_roadType enumeration.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-trafficdirection"></a>trafficDirection||1|Traffic direction, i.e. right-hand or left-hand traffic.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-scenarioidentifier"></a>scenarioIdentifier|||Identifier of the scenario performed in the trace file.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasevent"></a>hasEvent|||Description of events of interest in the trace file.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hastargetmovingobject"></a>hasTargetMovingObject|||Target moving object(s) in the trace file.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-levelofdetail"></a>levelOfDetail|||Covered object classes from the ASAM OpenDRIVE V1.9.0 e_objectType enumeration (plus the ENVITED-X 'truck' extension). Deprecated values retained for existing assets: 'patch' (use 'roadSurface'), 'railing' and 'soundBarrier' (use 'barrier'), 'streetLamp' and 'wind' (use 'pole'), and 'car', 'bus', 'trailer', 'bike', 'motorbike', 'tram', 'train', 'pedestrian' (prefer ositrace:MovingObject).|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|ContentShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-granularity"></a>granularity|1||Level of granularity of the trace content: object list (GroundTruth or SensorData detected objects), detection list (SensorData FeatureData), or raw data (unprocessed SensorView reflections/images).|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|DataSourceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-measurementsystem"></a>measurementSystem||1|Main acquisition device or simulation tool.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|DataSourceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-useddatasources"></a>usedDataSources|||Data sources used in the creation of the data in the trace file, one value per source.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|DataSourceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-creationtime"></a>creationTime||1|Point in real calendar time at which the recording of the data in the trace file was started, for example when the recording system began to write the file (with explicit timezone offset or Z). It differs from startTime where the trace holds simulated time.|<http://www.w3.org/2001/XMLSchema#dateTime>|ositrace.shacl.ttl|
|DataSourceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-authors"></a>authors|||Entities, not tools, involved in the creation of the data in the trace file, one value per entity. The tool is the measurementSystem.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|DomainSpecificationShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasdatasource"></a>hasDataSource||1|Links a DomainSpecification to how the asset was created.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hascontent"></a>hasContent|1|1|Attributes describing the content of the OSI trace.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasdatasource"></a>hasDataSource|1|1|Data sources used to create the OSI trace.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasquantity"></a>hasQuantity||1|Links a DomainSpecification to the quantity of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hascontent"></a>hasContent|1||Links a DomainSpecification to the content of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasgeoreference"></a>hasGeoreference||1|Links an OSI trace DomainSpecification to its georeferencing information.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasquality"></a>hasQuality|1|1|Quality metrics of the OSI trace.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasformat"></a>hasFormat|||Links a DomainSpecification to the format details of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasquantity"></a>hasQuantity|1|1|Quantitative metrics describing the OSI trace.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasformat"></a>hasFormat|1|1|File format details of the OSI trace.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|DomainSpecificationShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasquality"></a>hasQuality||1|Links a DomainSpecification to the quality or accuracy aspects of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|EventShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-time"></a>time|1|1|Exact timestamp of the event in the recorded trace (with explicit timezone offset or Z).|<http://www.w3.org/2001/XMLSchema#dateTime>|ositrace.shacl.ttl|
|EventShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-tag"></a>tag|1|1|Unique tag of the event in the trace file.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|EventShape|ositrace|description||1|Human-readable description of this channel, moving object, or event.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-version"></a>version||1|Version of the data format of a single-channel trace file (OSI version / protobuf version).|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-minosiversion"></a>minOsiVersion||1|Minimum OSI schema version across all channels.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-formattype"></a>formatType||1|Top-level ASAM OSI message type carried by a single-channel trace file.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-zerotime"></a>zeroTime||1|Point in real or simulated calendar time that corresponds to time 0 of all timestamps in the trace file (with explicit timezone offset or Z).|<http://www.w3.org/2001/XMLSchema#dateTime>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-ositraceformatversion"></a>osiTraceFormatVersion||1|Version of the OSI trace file format the MCAP file conforms to: the 'version' entry of its 'net.asam.osi.trace' metadata record. It is the OSI release that defines the file format, not the OSI schema version of the recorded messages.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-minprotobufversion"></a>minProtobufVersion||1|Minimum protobuf version across all channels.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-compression"></a>compression|||Compression of the chunk records of a multi-channel trace file. Each chunk record names its own compression, so a file whose chunks differ has one value per compression in use.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-maxprotobufversion"></a>maxProtobufVersion||1|Maximum protobuf version across all channels.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-fileformat"></a>fileFormat|1|1|Serialization container format of the OSI trace file (OSI, TXTH, or MCAP).|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-haschannel"></a>hasChannel|||OSI channels of a multi-channel trace file. Each channel carries messages of one OSI top-level type.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|FormatShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-maxosiversion"></a>maxOsiVersion||1|Maximum OSI schema version across all channels.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|MovingObjectShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-identifier"></a>identifier|1|1|Moving object identifier in the trace file.|<http://www.w3.org/2001/XMLSchema#integer>|ositrace.shacl.ttl|
|MovingObjectShape|ositrace|description||1|Human-readable description of this channel, moving object, or event.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|OSITraceShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasmanifest"></a>hasManifest|1|1|Links a simulation asset to its manifest: an inline envited-x:Manifest, or a link that names an external manifest by its IRI, typically a DID. The manifest has simulation data, documentation, metadata and media artifacts, and its links use the ENVITED-X access roles and categories.||ositrace.shacl.ttl|
|OSITraceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasmanifest"></a>hasManifest|1|1|Links an OSI trace asset to its manifest: an inline envited-x:Manifest, or a manifest:Link pointing to an external manifest representation.||ositrace.shacl.ttl|
|OSITraceShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasresourcedescription"></a>hasResourceDescription|1|1|Links an asset or its subclass to its associated ResourceDescription, which provides essential metadata such as name and description, inline or as a link.||ositrace.shacl.ttl|
|OSITraceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasresourcedescription"></a>hasResourceDescription|1|1|Links an OSI trace asset to a standard ResourceDescription instance from envited-x.||ositrace.shacl.ttl|
|OSITraceShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-hasdomainspecification"></a>hasDomainSpecification|1|1|Links an OSI trace asset to its specific metadata (DomainSpecification), which carries OSI trace-specific attributes.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|OSITraceShape|envited-x|<a id="prop-https---w3id-org-ascs-ev-envited-x-envited-x-v4-hasdomainspecification"></a>hasDomainSpecification|||Links an asset to one or more metadata extensions (e.g., georeference metadata, sensor calibration) that provide additional structured information.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracysignals"></a>accuracySignals||1|Accuracy of traffic-relevant objects, signs, and signals.|<http://www.w3.org/2001/XMLSchema#float>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-validationreport"></a>validationReport||1|IRI link to an OSI trace file validation report (typically of type vv-report:VvReport).|<http://www.w3.org/ns/shacl#IRI>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-precision"></a>precision||1|Precision of measured road network (relative accuracy).|<http://www.w3.org/2001/XMLSchema#float>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-validationreporttype"></a>validationReportType||1|MIME media type of the OSI trace validation report.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-calibration"></a>calibration||1|Description of any calibration steps performed prior to measurement.|<http://www.w3.org/2001/XMLSchema#string>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracylanemodel2d"></a>accuracyLaneModel2d||1|Accuracy of the 2D lane model.|<http://www.w3.org/2001/XMLSchema#float>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracylanemodelheight"></a>accuracyLaneModelHeight||1|Accuracy of lane model height.|<http://www.w3.org/2001/XMLSchema#float>|ositrace.shacl.ttl|
|QualityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-accuracyobjects"></a>accuracyObjects||1|Accuracy of objects in the traffic space that do not directly affect traffic.|<http://www.w3.org/2001/XMLSchema#float>|ositrace.shacl.ttl|
|QuantityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-numberframes"></a>numberFrames||1|Number of frames in the trace file: the number of messages of a single-channel file, and for a multi-channel file the largest number of messages in one of its channels.|<http://www.w3.org/2001/XMLSchema#integer>|ositrace.shacl.ttl|
|QuantityShape|ositrace|<a id="prop-https---w3id-org-ascs-ev-envited-x-ositrace-v7-numberofchannels"></a>numberOfChannels||1|Number of OSI channels in a multi-channel trace file: the number of channels its Format lists.|<http://www.w3.org/2001/XMLSchema#integer>|ositrace.shacl.ttl|
