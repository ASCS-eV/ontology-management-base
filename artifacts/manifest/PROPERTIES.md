## manifest Properties

An ontology with common classes to describe the structure as list of contents of a domain specific asset using a manifest.json e.g. in an archive.

### Class Diagram

```mermaid
classDiagram
class AccessRole
class ArtifactLink
class Category
class Dimensions
class FileMetadata
class LicenseCategory
class LicenseLink
class Link
class Manifest
class ManifestAccessRoleEnum
class ManifestCategory
class ManifestCategoryEnum
class ManifestLink
class MiscellaneousCategory
Link <|-- ArtifactLink
Category <|-- LicenseCategory
ArtifactLink <|-- LicenseLink
Category <|-- ManifestCategory
Link <|-- ManifestLink
Category <|-- MiscellaneousCategory
```

### Class Hierarchy

- AccessRole (https://w3id.org/ascs-ev/envited-x/manifest/v6/AccessRole)
- Category (https://w3id.org/ascs-ev/envited-x/manifest/v6/Category)
  - LicenseCategory (https://w3id.org/ascs-ev/envited-x/manifest/v6/LicenseCategory)
  - ManifestCategory (https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestCategory)
  - MiscellaneousCategory (https://w3id.org/ascs-ev/envited-x/manifest/v6/MiscellaneousCategory)
- Dimensions (https://w3id.org/ascs-ev/envited-x/manifest/v6/Dimensions)
- FileMetadata (https://w3id.org/ascs-ev/envited-x/manifest/v6/FileMetadata)
- Link (https://w3id.org/ascs-ev/envited-x/manifest/v6/Link)
  - ArtifactLink (https://w3id.org/ascs-ev/envited-x/manifest/v6/ArtifactLink)
    - LicenseLink (https://w3id.org/ascs-ev/envited-x/manifest/v6/LicenseLink)
  - ManifestLink (https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestLink)
- Manifest (https://w3id.org/ascs-ev/envited-x/manifest/v6/Manifest)
- ManifestAccessRoleEnum (https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestAccessRoleEnum)
- ManifestCategoryEnum (https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestCategoryEnum)

### Class Definitions

|Class|IRI|Description|Parents|
|---|---|---|---|
|AccessRole|https://w3id.org/ascs-ev/envited-x/manifest/v6/AccessRole|A class representing different access roles of artifacts in a manifest.||
|ArtifactLink|https://w3id.org/ascs-ev/envited-x/manifest/v6/ArtifactLink|A Link to an artifact of a manifest: its content, license or a referenced artifact. JSON-LD artifacts must state an IRI, a note and ontology conformance.|Link|
|Category|https://w3id.org/ascs-ev/envited-x/manifest/v6/Category|A class representing different categories of artifacts in a manifest.||
|Dimensions|https://w3id.org/ascs-ev/envited-x/manifest/v6/Dimensions|General class for defining the dimensions of a data file, e.g., of type image or video, referenced inside a manifest:FileMetadata.||
|FileMetadata|https://w3id.org/ascs-ev/envited-x/manifest/v6/FileMetadata|Represents the properties of a data file referenced within a Link instance.||
|LicenseCategory|https://w3id.org/ascs-ev/envited-x/manifest/v6/LicenseCategory|Category for license artifacts.|Category|
|LicenseLink|https://w3id.org/ascs-ev/envited-x/manifest/v6/LicenseLink|A Link used for the license of a manifest.|ArtifactLink|
|Link|https://w3id.org/ascs-ev/envited-x/manifest/v6/Link|Defines a Link instance that connects to data and mandatory metadata within an asset or related published simulation assets; can include web references.||
|Manifest|https://w3id.org/ascs-ev/envited-x/manifest/v6/Manifest|Defines the structure of an asset (e.g. simulation asset) as list of contents using a manifest.json, listing explicitly included artifacts, referenced artifacts and license information as linked properties. Typically used for archives.||
|ManifestAccessRoleEnum|https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestAccessRoleEnum|Canonical base access roles defined by manifest.||
|ManifestCategory|https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestCategory|Category for manifest self-reference and external manifest links.|Category|
|ManifestCategoryEnum|https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestCategoryEnum|Canonical base artifact categories defined by manifest.||
|ManifestLink|https://w3id.org/ascs-ev/envited-x/manifest/v6/ManifestLink|A Link used for the self-reference of a manifest.|Link|
|MiscellaneousCategory|https://w3id.org/ascs-ev/envited-x/manifest/v6/MiscellaneousCategory|Category for miscellaneous artifacts.|Category|

## Prefixes

- manifest: <https://w3id.org/ascs-ev/envited-x/manifest/v6/>
- rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
- rdfs: <http://www.w3.org/2000/01/rdf-schema#>
- sh: <http://www.w3.org/ns/shacl#>
- xsd: <http://www.w3.org/2001/XMLSchema#>

### SHACL Properties

#### manifest:cid {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-cid .property-anchor }
#### manifest:conformsTo {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-conformsto .property-anchor }
#### manifest:depth {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-depth .property-anchor }
#### manifest:filename {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-filename .property-anchor }
#### manifest:filePath {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-filepath .property-anchor }
#### manifest:fileSize {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-filesize .property-anchor }
#### manifest:hasAccessRole {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasaccessrole .property-anchor }
#### manifest:hasArtifacts {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasartifacts .property-anchor }
#### manifest:hasCategory {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hascategory .property-anchor }
#### manifest:hasDimensions {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasdimensions .property-anchor }
#### manifest:hasFileMetadata {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasfilemetadata .property-anchor }
#### manifest:hasLicense {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-haslicense .property-anchor }
#### manifest:hasManifestReference {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasmanifestreference .property-anchor }
#### manifest:hasReferencedArtifacts {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasreferencedartifacts .property-anchor }
#### manifest:height {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-height .property-anchor }
#### manifest:iri {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-iri .property-anchor }
#### manifest:mimeType {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-mimetype .property-anchor }
#### manifest:note {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-note .property-anchor }
#### manifest:timestamp {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-timestamp .property-anchor }
#### manifest:unit {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-unit .property-anchor }
#### manifest:width {: #prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-width .property-anchor }

|Shape|Property prefix|Property|MinCount|MaxCount|Description|Datatype/NodeKind|Filename|
|---|---|---|---|---|---|---|---|
|ArtifactLinkShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hascategory"></a>hasCategory|1|1|General property to indicate the category of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ArtifactLinkShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasaccessrole"></a>hasAccessRole|1|1|General property to indicate the access role of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ArtifactLinkShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasfilemetadata"></a>hasFileMetadata|1|1|Associates a FileMetadata instance with its corresponding Link; only applicable within Link instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ArtifactLinkShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-conformsto"></a>conformsTo|||Names the ontologies or other established standards the linked file conforms to, each by its IRI.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|ArtifactLinkShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-note"></a>note||1|Additional information about the linked artifact.|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|ArtifactLinkShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-iri"></a>iri||1|IRI required if the file is RDF/JSON-LD.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|DimensionsShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-width"></a>width|1|1|Specifies the width (x-axis) of the item in appropriate units (strictly positive).|<http://www.w3.org/2001/XMLSchema#float>|manifest.shacl.ttl|
|DimensionsShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-unit"></a>unit|1|1|Specifies the unit of measurement (e.g., metres, inches, pixels).|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|DimensionsShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-depth"></a>depth||1|Specifies the depth (z-axis) of the item in appropriate units (strictly positive).|<http://www.w3.org/2001/XMLSchema#float>|manifest.shacl.ttl|
|DimensionsShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-height"></a>height|1|1|Specifies the height (y-axis) of the item in appropriate units (strictly positive).|<http://www.w3.org/2001/XMLSchema#float>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasdimensions"></a>hasDimensions||1|Links a Dimensions instance to its associated FileMetadata, defining the size and scale of the data file; applicable only within FileMetadata instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-cid"></a>cid||1|Defines the IPFS CIDv1 identifier of the file.|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-timestamp"></a>timestamp||1|Represents a point in time associated with the file, such as its recording time or creation time (with explicit timezone offset or Z).|<http://www.w3.org/2001/XMLSchema#dateTime>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-mimetype"></a>mimeType|1|1|Defines the MIME type of the file.|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-filename"></a>filename||1|Specifies the file name without its path: one path component. It holds no slash, no backslash and no control character, and at least one character that is neither a dot nor a space, so that '.' and '..' are not file names. An extension is optional (LICENSE).|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-filepath"></a>filePath|1|1|A local or remote path/URL from which the file can be retrieved (e.g. './manifest_reference.json', 'ipfs://...', 's3://...', 'https://...').|<http://www.w3.org/2001/XMLSchema#anyURI>|manifest.shacl.ttl|
|FileMetadataShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-filesize"></a>fileSize||1|Specifies the file size in bytes.|<http://www.w3.org/2001/XMLSchema#integer>|manifest.shacl.ttl|
|LicenseLinkShape|manifest|hasFileMetadata|1|1|Associates a FileMetadata instance with its corresponding Link; only applicable within Link instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|LicenseLinkShape|manifest|hasCategory|1|1|General property to indicate the category of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|LicenseLinkShape|manifest|conformsTo|||Names the ontologies or other established standards the linked file conforms to, each by its IRI.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|LicenseLinkShape|manifest|note||1|Additional information about the linked artifact.|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|LicenseLinkShape|manifest|iri||1|IRI required if the file is RDF/JSON-LD.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|LicenseLinkShape|manifest|hasAccessRole|1|1|General property to indicate the access role of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|LinkShape|manifest|note||1|Additional information about the linked artifact.|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|LinkShape|manifest|conformsTo|||Names the ontologies or other established standards the linked file conforms to, each by its IRI.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|LinkShape|manifest|hasFileMetadata|1|1|Associates a FileMetadata instance with its corresponding Link; only applicable within Link instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|LinkShape|manifest|iri||1|IRI required if the file is RDF/JSON-LD.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|LinkShape|manifest|hasCategory|1|1|General property to indicate the category of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|LinkShape|manifest|hasAccessRole|1|1|General property to indicate the access role of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestLinkShape|manifest|hasCategory|1|1|General property to indicate the category of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestLinkShape|manifest|note||1|Additional information about the linked artifact.|<http://www.w3.org/2001/XMLSchema#string>|manifest.shacl.ttl|
|ManifestLinkShape|manifest|hasAccessRole|1|1|General property to indicate the access role of an artifact.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestLinkShape|manifest|hasFileMetadata|1|1|Associates a FileMetadata instance with its corresponding Link; only applicable within Link instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestLinkShape|manifest|conformsTo|||Names the ontologies or other established standards the linked file conforms to, each by its IRI.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|ManifestLinkShape|manifest|iri||1|IRI required if the file is RDF/JSON-LD.|<http://www.w3.org/ns/shacl#IRI>|manifest.shacl.ttl|
|ManifestShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasmanifestreference"></a>hasManifestReference|1|1|Links a Manifest to its corresponding manifest reference file, defining the structure and contents of a digital asset; only applicable within Manifest instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasartifacts"></a>hasArtifacts|1||Associates a Manifest instance with its artifacts, represented as Link instances; only applicable within Manifest instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-haslicense"></a>hasLicense|1|1|Associates a Manifest instance with its corresponding license; only applicable within Manifest instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
|ManifestShape|manifest|<a id="prop-https---w3id-org-ascs-ev-envited-x-manifest-v6-hasreferencedartifacts"></a>hasReferencedArtifacts|||Associates a Manifest instance with its referenced artifacts, represented as Link instances; only applicable within Manifest instances.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|manifest.shacl.ttl|
