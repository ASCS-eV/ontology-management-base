## georeference Properties

Georeferencing ontology with common classes for location, coordinate reference systems, and spatial properties.

### Class Diagram

```mermaid
classDiagram
class BoundingBox
class GeodeticReferenceSystem
class Georeference
class LatLonCoordinate
class ProjectLocation
```

### Class Hierarchy

- BoundingBox (https://w3id.org/ascs-ev/envited-x/georeference/v6/BoundingBox)
- GeodeticReferenceSystem (https://w3id.org/ascs-ev/envited-x/georeference/v6/GeodeticReferenceSystem)
- Georeference (https://w3id.org/ascs-ev/envited-x/georeference/v6/Georeference)
- LatLonCoordinate (https://w3id.org/ascs-ev/envited-x/georeference/v6/LatLonCoordinate)
- ProjectLocation (https://w3id.org/ascs-ev/envited-x/georeference/v6/ProjectLocation)

### Class Definitions

|Class|IRI|Description|Parents|
|---|---|---|---|
|BoundingBox|https://w3id.org/ascs-ev/envited-x/georeference/v6/BoundingBox|Geographic extent of the asset: its limits to the west (xMin), south (yMin), east (xMax) and north (yMax), in decimal degrees regarding WGS 84. The x-axis points east and carries the longitude, the y-axis points north and carries the latitude. The box does not cross the antimeridian.||
|GeodeticReferenceSystem|https://w3id.org/ascs-ev/envited-x/georeference/v6/GeodeticReferenceSystem|How the asset's own coordinates relate to the earth: the coordinate reference system of its x and y values, the height system of its z values, and the geographic positions of its origin and viewpoint.||
|Georeference|https://w3id.org/ascs-ev/envited-x/georeference/v6/Georeference|A georeferencing dataset that defines the coordinate system, location, and spatial properties of a simulation asset. This class serves as an optional metadata extension and does not function as a standalone data resource.||
|LatLonCoordinate|https://w3id.org/ascs-ev/envited-x/georeference/v6/LatLonCoordinate|A geographic position: latitude and longitude in decimal degrees regarding WGS 84.||
|ProjectLocation|https://w3id.org/ascs-ev/envited-x/georeference/v6/ProjectLocation|Describes where the asset is located.||

## Prefixes

- georeference: <https://w3id.org/ascs-ev/envited-x/georeference/v6/>
- owl: <http://www.w3.org/2002/07/owl#>
- rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
- rdfs: <http://www.w3.org/2000/01/rdf-schema#>
- sh: <http://www.w3.org/ns/shacl#>
- xsd: <http://www.w3.org/2001/XMLSchema#>

### SHACL Properties

#### georeference:city {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-city .property-anchor }
#### georeference:codeEPSG {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-codeepsg .property-anchor }
#### georeference:coordinateSystemName {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-coordinatesystemname .property-anchor }
#### georeference:country {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-country .property-anchor }
#### georeference:hasBoundingBox {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasboundingbox .property-anchor }
#### georeference:hasGeodeticReferenceSystem {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasgeodeticreferencesystem .property-anchor }
#### georeference:hasOrigin {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasorigin .property-anchor }
#### georeference:hasProjectLocation {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasprojectlocation .property-anchor }
#### georeference:hasViewPoint {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasviewpoint .property-anchor }
#### georeference:heightSystem {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-heightsystem .property-anchor }
#### georeference:lat {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-lat .property-anchor }
#### georeference:lon {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-lon .property-anchor }
#### georeference:region {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-region .property-anchor }
#### georeference:relationOrArea {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-relationorarea .property-anchor }
#### georeference:state {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-state .property-anchor }
#### georeference:xMax {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-xmax .property-anchor }
#### georeference:xMin {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-xmin .property-anchor }
#### georeference:yMax {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-ymax .property-anchor }
#### georeference:yMin {: #prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-ymin .property-anchor }

|Shape|Property prefix|Property|MinCount|MaxCount|Description|Datatype/NodeKind|Filename|
|---|---|---|---|---|---|---|---|
|BoundingBoxOrderingShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-xmin"></a>xMin|||||georeference-bounds.shacl.ttl|
|BoundingBoxOrderingShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-ymin"></a>yMin|||||georeference-bounds.shacl.ttl|
|BoundingBoxShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-xmax"></a>xMax|1|1|Defines the east limit of the bounding box: its maximum value along the x-axis, a longitude in decimal degrees regarding WGS 84.|<http://www.w3.org/2001/XMLSchema#double>|georeference.shacl.ttl|
|BoundingBoxShape|georeference|xMin|1|1|Defines the west limit of the bounding box: its minimum value along the x-axis, a longitude in decimal degrees regarding WGS 84.|<http://www.w3.org/2001/XMLSchema#double>|georeference.shacl.ttl|
|BoundingBoxShape|georeference|yMin|1|1|Defines the south limit of the bounding box: its minimum value along the y-axis, a latitude in decimal degrees regarding WGS 84.|<http://www.w3.org/2001/XMLSchema#double>|georeference.shacl.ttl|
|BoundingBoxShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-ymax"></a>yMax|1|1|Defines the north limit of the bounding box: its maximum value along the y-axis, a latitude in decimal degrees regarding WGS 84.|<http://www.w3.org/2001/XMLSchema#double>|georeference.shacl.ttl|
|GeodeticReferenceSystemShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-codeepsg"></a>codeEPSG||1|Defines the EPSG code of the coordinate reference system of the asset's x and y coordinates. For the inertial coordinates of ASAM OpenDRIVE and ASAM OSI data it is a projected coordinate reference system, such as 32632 (WGS 84 / UTM zone 32N) or 25832 (ETRS89 / UTM zone 32N); 4326 (WGS 84, geographic) applies to data given in latitude and longitude.|<http://www.w3.org/2001/XMLSchema#integer>|georeference.shacl.ttl|
|GeodeticReferenceSystemShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-heightsystem"></a>heightSystem||1|Defines the height system of the asset: what the z values of its inertial coordinate system measure.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
|GeodeticReferenceSystemShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-coordinatesystemname"></a>coordinateSystemName||1|Describes the coordinate system of the asset by name, as an alternative to the EPSG code, for example where a custom projection or a local Cartesian coordinate system is used.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
|GeodeticReferenceSystemShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasviewpoint"></a>hasViewPoint||1|Defines the geographic position of the imported viewpoint of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|georeference.shacl.ttl|
|GeodeticReferenceSystemShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasorigin"></a>hasOrigin|1|1|Defines the geographic position of the origin of the asset's inertial coordinate system. Where the asset's coordinates are centred on that origin, it is also the centre of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|georeference.shacl.ttl|
|GeoreferenceShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasprojectlocation"></a>hasProjectLocation|1|1|Contains properties (state, city, region, country, bounding box) to describe the location of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|georeference.shacl.ttl|
|GeoreferenceShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasgeodeticreferencesystem"></a>hasGeodeticReferenceSystem|1|1|Properties for positions (e.g., origin and viewpoint), coordinate reference system and height system of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|georeference.shacl.ttl|
|LatLonCoordinateShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-lat"></a>lat|1|1|Defines a latitude in decimal degrees regarding WGS 84.|<http://www.w3.org/2001/XMLSchema#double>|georeference.shacl.ttl|
|LatLonCoordinateShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-lon"></a>lon|1|1|Defines a longitude in decimal degrees regarding WGS 84.|<http://www.w3.org/2001/XMLSchema#double>|georeference.shacl.ttl|
|ProjectLocationShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-hasboundingbox"></a>hasBoundingBox|1|1|Defines the geographic extent of the asset.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|georeference.shacl.ttl|
|ProjectLocationShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-relationorarea"></a>relationOrArea||1|Describes the area in which the asset is located, such as the name of the main street or the greater area.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
|ProjectLocationShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-city"></a>city||1|Specifies the name of the city in which the asset's centre is located.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
|ProjectLocationShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-state"></a>state||1|Defines an ISO 3166-2 code for the state or province in which the asset centre is located.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
|ProjectLocationShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-region"></a>region||1|Specifies the name of the region in which the asset's centre is located.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
|ProjectLocationShape|georeference|<a id="prop-https---w3id-org-ascs-ev-envited-x-georeference-v6-country"></a>country||1|Defines an ISO 3166-1 alpha-2 code for the country in which the asset centre is located.|<http://www.w3.org/2001/XMLSchema#string>|georeference.shacl.ttl|
