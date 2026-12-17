## openlabel-v2 Properties

Scenario tagging ontology aligned with ISO 34503:2023 (ODD taxonomy), PAS 1883:2025 (attribute extensions), BSI Flex 1891 v1.0:2025-01 (partial behaviour alignment, draft citations pending verification against published BSI Flex 1891 text; optional behaviourActor role, full per-actor dynamic entity grouping and relative target links deferred), and ISO 34504:2024 (scenario categorization). Intentionally breaks with ASAM OpenLABEL V1.0.0 (use openlabel v1.1.0-alpha for ASAM V1.0.0 compatibility). Tags describe conditions present in a scenario, not an ODD specification. "Subject vehicle" denotes the ego or host vehicle (ISO 34501:2022, Term 3.3); behaviour descriptions use "actor" (ISO 34501:2022, Term 3.16).

### Class Diagram

_Class diagram omitted for size (399 classes). See class hierarchy and definitions below._

### Class Hierarchy

- QuantitativeValue (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/QuantitativeValue)
- Scenario (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Scenario)
- Tag (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Tag)
  - AdminTag (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/AdminTag)
  - Behaviour (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Behaviour)
    - BehaviourMotion (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BehaviourMotion)
      - MotionAccelerate (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionAccelerate)
      - MotionCutAcross (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionCutAcross)
      - MotionCutIn (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionCutIn)
      - MotionCutOut (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionCutOut)
      - MotionDecelerate (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionDecelerate)
      - MotionDrive (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionDrive)
      - MotionLaneChange (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionLaneChange)
        - MotionLaneChangeLeft (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionLaneChangeLeft)
        - MotionLaneChangeRight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionLaneChangeRight)
      - MotionNonVehicle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicle)
        - MotionNonVehicleCross (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleCross)
        - MotionNonVehicleJog (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleJog)
        - MotionNonVehicleJump (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleJump)
        - MotionNonVehicleRun (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleRun)
        - MotionNonVehicleSlide (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleSlide)
        - MotionNonVehicleTurnLeft (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleTurnLeft)
        - MotionNonVehicleTurnRight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleTurnRight)
        - MotionNonVehicleWait (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleWait)
        - MotionNonVehicleWalk (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleWalk)
      - MotionOvertake (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionOvertake)
      - MotionParkingManoeuvre (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionParkingManoeuvre)
      - MotionPass (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionPass)
      - MotionReverse (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionReverse)
      - MotionStop (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionStop)
      - MotionTurnabout (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnabout)
      - MotionTurnLeft (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeft)
        - MotionTurnLeftNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeftNonSignalised)
        - MotionTurnLeftSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeftSignalised)
        - MotionTurnLeftUnprotected (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeftUnprotected)
      - MotionTurnRight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRight)
        - MotionTurnRightNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRightNonSignalised)
        - MotionTurnRightSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRightSignalised)
        - MotionTurnRightUnprotected (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRightUnprotected)
      - MotionYield (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionYield)
    - BehaviourPositioning (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BehaviourPositioning)
      - PostmanoeuvrePositioning (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PostmanoeuvrePositioning)
      - PremanoeuvrePositioning (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PremanoeuvrePositioning)
    - BehaviourSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BehaviourSignalling)
      - ExternalSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalSignalling)
        - ExternalEmergencySignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalEmergencySignalling)
          - CommunicationSignalEmergency (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalEmergency)
        - ExternalIntentSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalIntentSignalling)
          - CommunicationSignalLeft (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalLeft)
          - CommunicationSignalRight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalRight)
          - CommunicationSignalSlowing (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalSlowing)
          - CommunicationWave (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationWave)
        - ExternalWarningSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalWarningSignalling)
          - CommunicationHeadlightFlash (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationHeadlightFlash)
          - CommunicationHorn (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationHorn)
          - CommunicationSignalHazard (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalHazard)
      - InternalSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalSignalling)
        - InternalEmergencySignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalEmergencySignalling)
        - InternalIntentSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalIntentSignalling)
        - InternalWarningSignalling (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalWarningSignalling)
  - Odd (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Odd)
    - OddDynamicElements (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/OddDynamicElements)
      - DynamicElementsSubjectVehicle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DynamicElementsSubjectVehicle)
        - SubjectVehicleSpeed (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SubjectVehicleSpeed)
      - DynamicElementsTraffic (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DynamicElementsTraffic)
        - TrafficAgentDensity (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficAgentDensity)
        - TrafficAgentType (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficAgentType)
        - TrafficFlowRate (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficFlowRate)
        - TrafficSpecialVehicle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficSpecialVehicle)
        - TrafficVolume (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficVolume)
    - OddEnvironment (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/OddEnvironment)
      - EnvironmentConnectivity (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentConnectivity)
        - ConnectivityCommunication (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityCommunication)
          - CommunicationDownlink (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationDownlink)
            - CommunicationDownlinkLatency (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationDownlinkLatency)
            - CommunicationDownlinkThroughput (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationDownlinkThroughput)
          - CommunicationTechnology (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnology)
            - CommunicationTechnologyCellular (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyCellular)
            - CommunicationTechnologyDSRC (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyDSRC)
            - CommunicationTechnologyITSG5 (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyITSG5)
            - CommunicationTechnologySatellite (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologySatellite)
            - CommunicationTechnologySidelinkPC5 (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologySidelinkPC5)
            - CommunicationTechnologyWLAN (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyWLAN)
          - CommunicationType (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationType)
            - CommunicationTypeFleetManagement (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTypeFleetManagement)
            - CommunicationTypeTrafficManagement (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTypeTrafficManagement)
            - CommunicationTypeV2X (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTypeV2X)
              - CommunicationV2I (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2I)
              - CommunicationV2N (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2N)
              - CommunicationV2P (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2P)
              - CommunicationV2V (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2V)
          - CommunicationUplink (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationUplink)
            - CommunicationUplinkLatency (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationUplinkLatency)
            - CommunicationUplinkThroughput (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationUplinkThroughput)
        - ConnectivityPositioning (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityPositioning)
          - PositioningLocal (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocal)
            - PositioningLocalIRNSS (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocalIRNSS)
            - PositioningLocalNavIC (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocalNavIC)
            - PositioningLocalQZSS (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocalQZSS)
          - PositioningSatellite (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningSatellite)
            - PositioningGalileo (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningGalileo)
            - PositioningGlonass (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningGlonass)
            - PositioningGps (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningGps)
            - PositioningSatelliteBeiDou (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningSatelliteBeiDou)
            - PositioningSatelliteRTK (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningSatelliteRTK)
        - ConnectivityRTKCorrection (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrection)
          - ConnectivityRTKCorrectionCountrySpecific (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrectionCountrySpecific)
          - ConnectivityRTKCorrectionGlobalSpecific (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrectionGlobalSpecific)
          - ConnectivityRTKCorrectionSiteSpecific (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrectionSiteSpecific)
      - EnvironmentIllumination (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentIllumination)
        - DaySunElevation (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DaySunElevation)
        - IlluminationArtificial (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationArtificial)
          - ArtificialIndoorLights (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ArtificialIndoorLights)
          - ArtificialStreetLighting (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ArtificialStreetLighting)
          - ArtificialVehicleLighting (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ArtificialVehicleLighting)
        - IlluminationCloudiness (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationCloudiness)
        - IlluminationNatural (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationNatural)
          - IlluminationDaytime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationDaytime)
            - DaySunPosition (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DaySunPosition)
              - SunPositionBehind (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionBehind)
              - SunPositionFront (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionFront)
              - SunPositionLeft (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionLeft)
              - SunPositionRight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionRight)
          - IlluminationLowAmbient (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationLowAmbient)
          - IlluminationNightTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationNightTime)
      - EnvironmentParticulates (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentParticulates)
        - ParticulatesBlowingDebris (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesBlowingDebris)
        - ParticulatesDust (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesDust)
        - ParticulatesInsectSwarms (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesInsectSwarms)
        - ParticulatesIntensity (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesIntensity)
        - ParticulatesPollution (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesPollution)
        - ParticulatesSand (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesSand)
        - ParticulatesSize (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesSize)
        - ParticulatesVolcanic (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesVolcanic)
        - ParticulatesWater (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesWater)
        - ParticulatesWaterSpray (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesWaterSpray)
      - EnvironmentWeather (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentWeather)
        - WeatherAmbientAirTemperature (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherAmbientAirTemperature)
        - WeatherRain (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherRain)
          - RainType (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainType)
            - RainTypeConvective (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainTypeConvective)
            - RainTypeDynamic (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainTypeDynamic)
            - RainTypeOrographic (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainTypeOrographic)
        - WeatherSnow (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherSnow)
        - WeatherWind (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherWind)
    - OddScenery (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/OddScenery)
      - SceneryDrivableArea (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryDrivableArea)
        - DrivableAreaEdge (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaEdge)
          - EdgeBurningMaterials (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeBurningMaterials)
          - EdgeLineMarkers (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeLineMarkers)
          - EdgeNone (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeNone)
          - EdgeSheerDrop (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeSheerDrop)
          - EdgeShoulder (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeShoulder)
            - EdgeShoulderGrass (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeShoulderGrass)
            - EdgeShoulderPavedOrGravel (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeShoulderPavedOrGravel)
          - EdgeSnowbanks (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeSnowbanks)
          - EdgeSolidBarriers (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeSolidBarriers)
          - EdgeTemporaryLineMarkers (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeTemporaryLineMarkers)
          - EdgeWaterOnRoadside (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeWaterOnRoadside)
        - DrivableAreaGeometry (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaGeometry)
          - GeometryHorizontal (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/GeometryHorizontal)
            - HorizontalCurves (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HorizontalCurves)
            - HorizontalStraights (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HorizontalStraights)
          - GeometryLongitudinal (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/GeometryLongitudinal)
            - LongitudinalDownSlope (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LongitudinalDownSlope)
            - LongitudinalLevelPlane (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LongitudinalLevelPlane)
            - LongitudinalUpSlope (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LongitudinalUpSlope)
          - GeometryTransverse (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/GeometryTransverse)
            - TransverseBarriers (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseBarriers)
            - TransverseDivided (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseDivided)
            - TransverseLanesTogether (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseLanesTogether)
            - TransversePavements (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransversePavements)
            - TransverseSuperelevationBanking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseSuperelevationBanking)
            - TransverseUndivided (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseUndivided)
        - DrivableAreaLaneSpecification (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaLaneSpecification)
          - LaneSpecificationDimensions (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationDimensions)
          - LaneSpecificationLaneCount (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationLaneCount)
          - LaneSpecificationMarking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationMarking)
            - BlurredLaneMarking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BlurredLaneMarking)
            - ClearLaneMarking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ClearLaneMarking)
            - NoLaneMarking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/NoLaneMarking)
            - TemporaryLaneMarking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryLaneMarking)
          - LaneSpecificationSpeedLimit (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationSpeedLimit)
          - LaneSpecificationTravelDirection (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationTravelDirection)
            - TravelDirectionLeft (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TravelDirectionLeft)
            - TravelDirectionRight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TravelDirectionRight)
          - LaneSpecificationType (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationType)
            - LaneTypeBus (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeBus)
            - LaneTypeCycle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeCycle)
            - LaneTypeEmergency (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeEmergency)
            - LaneTypeShared (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeShared)
            - LaneTypeSpecial (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeSpecial)
            - LaneTypeTraffic (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeTraffic)
            - LaneTypeTram (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeTram)
          - LaneSpecificationUsage (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationUsage)
        - DrivableAreaSigns (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSigns)
          - SignFeature (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignFeature)
            - FixedSigns (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedSigns)
            - MovableSigns (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MovableSigns)
          - SignsInformation (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignsInformation)
            - InformationSignsUniform (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsUniform)
              - InformationSignsUniformFullTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsUniformFullTime)
              - InformationSignsUniformTemporary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsUniformTemporary)
            - InformationSignsVariable (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsVariable)
              - InformationSignsVariableFullTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsVariableFullTime)
              - InformationSignsVariableTemporary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsVariableTemporary)
          - SignsRegulatory (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignsRegulatory)
            - RegulatorySignsUniform (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsUniform)
              - RegulatorySignsUniformFullTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsUniformFullTime)
              - RegulatorySignsUniformTemporary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsUniformTemporary)
            - RegulatorySignsVariable (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsVariable)
              - RegulatorySignsVariableFullTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsVariableFullTime)
              - RegulatorySignsVariableTemporary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsVariableTemporary)
          - SignsWarning (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignsWarning)
            - WarningSignsUniform (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsUniform)
              - WarningSignsUniformFullTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsUniformFullTime)
              - WarningSignsUniformTemporary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsUniformTemporary)
            - WarningSignsVariable (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsVariable)
              - WarningSignsVariableFullTime (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsVariableFullTime)
              - WarningSignsVariableTemporary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsVariableTemporary)
        - DrivableAreaSpeedLimit (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSpeedLimit)
        - DrivableAreaSurface (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurface)
          - DrivableAreaSurfaceCondition (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurfaceCondition)
            - SurfaceConditionContamination (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContamination)
              - SurfaceConditionContaminationLava (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContaminationLava)
              - SurfaceConditionContaminationSandSilt (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContaminationSandSilt)
              - SurfaceConditionContaminationSettledAsh (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContaminationSettledAsh)
            - SurfaceConditionFlooded (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionFlooded)
              - SurfaceConditionFloodedFlowingWater (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionFloodedFlowingWater)
            - SurfaceConditionIcy (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionIcy)
              - SurfaceConditionIcyBlack (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionIcyBlack)
              - SurfaceConditionIcyPacked (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionIcyPacked)
            - SurfaceConditionSnow (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionSnow)
            - SurfaceConditionStandingWater (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionStandingWater)
              - SurfaceConditionStandingWaterStill (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionStandingWaterStill)
            - SurfaceConditionWet (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionWet)
          - DrivableAreaSurfaceFeature (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurfaceFeature)
            - SurfaceFeatureArtificial (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureArtificial)
              - SurfaceFeatureSpeedBump (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureSpeedBump)
              - SurfaceFeatureSpeedReductionObstacle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureSpeedReductionObstacle)
            - SurfaceFeatureCrack (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureCrack)
            - SurfaceFeatureCutRoadSurface (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureCutRoadSurface)
            - SurfaceFeatureEarthquake (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureEarthquake)
              - SurfaceFeatureEarthquakeHorizontal (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureEarthquakeHorizontal)
              - SurfaceFeatureEarthquakeVertical (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureEarthquakeVertical)
            - SurfaceFeaturePothole (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeaturePothole)
            - SurfaceFeatureRut (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureRut)
            - SurfaceFeatureSwell (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureSwell)
          - DrivableAreaSurfaceType (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurfaceType)
            - SurfaceTypeCementConcrete (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeCementConcrete)
            - SurfaceTypeLoose (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeLoose)
              - SurfaceTypeGravel (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeGravel)
            - SurfaceTypeSegmented (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeSegmented)
              - SurfaceTypeCobblestone (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeCobblestone)
              - SurfaceTypeGraniteSetts (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeGraniteSetts)
              - SurfaceTypePavers (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypePavers)
            - SurfaceTypeUniform (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeUniform)
              - SurfaceTypeAsphalt (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeAsphalt)
        - DrivableAreaType (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaType)
          - RoadTypeDistributor (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeDistributor)
            - RoadTypeDistributorManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeDistributorManaged)
            - RoadTypeDistributorUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeDistributorUnmanaged)
          - RoadTypeMinor (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMinor)
            - RoadTypeMinorManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMinorManaged)
            - RoadTypeMinorUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMinorUnmanaged)
          - RoadTypeMotorway (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMotorway)
            - RoadTypeMotorwayManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMotorwayManaged)
            - RoadTypeMotorwayUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMotorwayUnmanaged)
          - RoadTypeParking (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeParking)
            - RoadTypeParkingManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeParkingManaged)
            - RoadTypeParkingUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeParkingUnmanaged)
          - RoadTypePrimary (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypePrimary)
            - RoadTypePrimaryManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypePrimaryManaged)
            - RoadTypePrimaryUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypePrimaryUnmanaged)
          - RoadTypeRadial (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeRadial)
            - RoadTypeRadialManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeRadialManaged)
            - RoadTypeRadialUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeRadialUnmanaged)
          - RoadTypeShared (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeShared)
            - RoadTypeSharedManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSharedManaged)
            - RoadTypeSharedUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSharedUnmanaged)
          - RoadTypeSlip (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSlip)
            - RoadTypeSlipManaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSlipManaged)
            - RoadTypeSlipUnmanaged (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSlipUnmanaged)
      - SceneryFixedStructure (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryFixedStructure)
        - FixedStructureBuilding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureBuilding)
        - FixedStructureStreetFurniture (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureStreetFurniture)
        - FixedStructureStreetlight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureStreetlight)
        - FixedStructureVegetation (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureVegetation)
      - SceneryJunction (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryJunction)
        - JunctionIntersection (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/JunctionIntersection)
          - IntersectionCrossroad (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionCrossroad)
            - IntersectionCrossroadNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionCrossroadNonSignalised)
            - IntersectionCrossroadSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionCrossroadSignalised)
          - IntersectionGradeSeparated (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionGradeSeparated)
            - IntersectionGradeSeparatedNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionGradeSeparatedNonSignalised)
            - IntersectionGradeSeparatedSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionGradeSeparatedSignalised)
          - IntersectionStaggered (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionStaggered)
            - IntersectionStaggeredNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionStaggeredNonSignalised)
            - IntersectionStaggeredSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionStaggeredSignalised)
          - IntersectionTJunction (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionTJunction)
            - IntersectionTJunctionNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionTJunctionNonSignalised)
            - IntersectionTJunctionSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionTJunctionSignalised)
          - IntersectionYJunction (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionYJunction)
            - IntersectionYJunctionNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionYJunctionNonSignalised)
            - IntersectionYJunctionSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionYJunctionSignalised)
        - JunctionRoundabout (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/JunctionRoundabout)
          - RoundaboutCompact (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompact)
            - RoundaboutCompactNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactNonSignalised)
              - RoundaboutCompactNonSignalisedWithoutYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactNonSignalisedWithoutYielding)
              - RoundaboutCompactNonSignalisedWithYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactNonSignalisedWithYielding)
            - RoundaboutCompactSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactSignalised)
          - RoundaboutDouble (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDouble)
            - RoundaboutDoubleNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleNonSignalised)
              - RoundaboutDoubleNonSignalisedWithoutYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleNonSignalisedWithoutYielding)
              - RoundaboutDoubleNonSignalisedWithYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleNonSignalisedWithYielding)
            - RoundaboutDoubleSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleSignalised)
          - RoundaboutLarge (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLarge)
            - RoundaboutLargeNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeNonSignalised)
              - RoundaboutLargeNonSignalisedWithoutYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeNonSignalisedWithoutYielding)
              - RoundaboutLargeNonSignalisedWithYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeNonSignalisedWithYielding)
            - RoundaboutLargeSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeSignalised)
          - RoundaboutMini (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMini)
            - RoundaboutMiniNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniNonSignalised)
              - RoundaboutMiniNonSignalisedWithoutYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniNonSignalisedWithoutYielding)
              - RoundaboutMiniNonSignalisedWithYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniNonSignalisedWithYielding)
            - RoundaboutMiniSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniSignalised)
          - RoundaboutMultiple (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultiple)
            - RoundaboutMultipleNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleNonSignalised)
              - RoundaboutMultipleNonSignalisedWithoutYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleNonSignalisedWithoutYielding)
              - RoundaboutMultipleNonSignalisedWithYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleNonSignalisedWithYielding)
            - RoundaboutMultipleSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleSignalised)
          - RoundaboutNormal (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormal)
            - RoundaboutNormalNonSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalNonSignalised)
              - RoundaboutNormalNonSignalisedWithoutYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalNonSignalisedWithoutYielding)
              - RoundaboutNormalNonSignalisedWithYielding (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalNonSignalisedWithYielding)
            - RoundaboutNormalSignalised (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalSignalised)
      - ScenerySpecialStructure (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ScenerySpecialStructure)
        - SpecialStructureAutoAccess (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureAutoAccess)
        - SpecialStructureBridge (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureBridge)
        - SpecialStructurePedestrianCrossing (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructurePedestrianCrossing)
        - SpecialStructureRailCrossing (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureRailCrossing)
        - SpecialStructuresDimension (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimension)
          - SpecialStructuresDimensionHeight (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionHeight)
          - SpecialStructuresDimensionLength (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionLength)
          - SpecialStructuresDimensionShoulderWidth (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionShoulderWidth)
          - SpecialStructuresDimensionWidth (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionWidth)
        - SpecialStructuresUsage (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresUsage)
          - SpecialStructuresUsageDrivingOn (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresUsageDrivingOn)
          - SpecialStructuresUsageDrivingUnder (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresUsageDrivingUnder)
        - SpecialStructureTollPlaza (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureTollPlaza)
        - SpecialStructureTunnel (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureTunnel)
      - SceneryTemporaryStructure (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryTemporaryStructure)
        - TemporaryStructureConstructionDetour (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureConstructionDetour)
        - TemporaryStructureRefuseCollection (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureRefuseCollection)
        - TemporaryStructureRoadSignage (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureRoadSignage)
        - TemporaryStructureRoadWorks (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureRoadWorks)
      - SceneryZone (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryZone)
        - ZoneDynamic (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneDynamic)
          - ZoneMobileWork (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneMobileWork)
          - ZoneTrafficManagement (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneTrafficManagement)
        - ZoneFixed (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneFixed)
          - ZoneEnvironmental (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneEnvironmental)
          - ZoneIndustrial (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneIndustrial)
          - ZoneParkingLot (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneParkingLot)
          - ZoneSchool (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneSchool)
        - ZoneFreightDistributionCentre (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneFreightDistributionCentre)
        - ZoneGeoFenced (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneGeoFenced)
        - ZoneInterference (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneInterference)
          - ZoneDenseFoliage (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneDenseFoliage)
          - ZoneOverheadWires (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneOverheadWires)
          - ZoneUrbanCanyon (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneUrbanCanyon)
        - ZonePort (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZonePort)
        - ZoneRegion (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneRegion)
  - RoadUser (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUser)
    - RoadUserAnimal (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserAnimal)
    - RoadUserHorseRider (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserHorseRider)
    - RoadUserHuman (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserHuman)
      - HumanCyclist (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanCyclist)
      - HumanEscooter (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanEscooter)
      - HumanMotorcycle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanMotorcycle)
      - HumanPedestrian (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanPedestrian)
      - HumanPersonalTransporter (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanPersonalTransporter)
      - HumanStroller (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanStroller)
      - HumanWheelchair (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanWheelchair)
    - RoadUserNonMotorVehicle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserNonMotorVehicle)
      - VehicleCycle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleCycle)
      - VehicleTrailer (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleTrailer)
    - RoadUserOccupant (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserOccupant)
      - HumanDriver (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanDriver)
      - HumanPassenger (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanPassenger)
    - RoadUserVehicle (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserVehicle)
      - VehicleAgricultural (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleAgricultural)
      - VehicleBus (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleBus)
      - VehicleCar (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleCar)
      - VehicleConstruction (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleConstruction)
      - VehicleEmergency (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleEmergency)
      - VehicleTram (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleTram)
      - VehicleTruck (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleTruck)
      - VehicleVan (https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleVan)

### Class Definitions

|Class|IRI|Description|Parents|
|---|---|---|---|
|AdminTag|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/AdminTag|The base tag to use when extending the Administration tags with new classes.|Tag|
|ArtificialIndoorLights|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ArtificialIndoorLights|Indoor lights (e.g. parking facilities).|IlluminationArtificial|
|ArtificialStreetLighting|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ArtificialStreetLighting|Streetlights.|IlluminationArtificial|
|ArtificialVehicleLighting|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ArtificialVehicleLighting|Oncoming vehicle lights.|IlluminationArtificial|
|Behaviour|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Behaviour|An activity performed by an actor (subject vehicle or traffic agent).|Tag|
|BehaviourMotion|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BehaviourMotion|An activity in which an actor changes position, velocity or direction.|Behaviour|
|BehaviourPositioning|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BehaviourPositioning|Positioning of the actor before or after the execution of a manoeuvre.|Behaviour|
|BehaviourSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BehaviourSignalling|Signalling behaviour indicating the current or future intent of an actor.|Behaviour|
|BlurredLaneMarking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/BlurredLaneMarking|Blurred lane marking.|LaneSpecificationMarking|
|ClearLaneMarking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ClearLaneMarking|Clear lane marking.|LaneSpecificationMarking|
|CommunicationDownlink|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationDownlink|Downlink communication characteristics.|ConnectivityCommunication|
|CommunicationDownlinkLatency|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationDownlinkLatency|Downlink latency.|CommunicationDownlink|
|CommunicationDownlinkThroughput|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationDownlinkThroughput|Downlink throughput.|CommunicationDownlink|
|CommunicationHeadlightFlash|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationHeadlightFlash|Flash headlight.|ExternalWarningSignalling|
|CommunicationHorn|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationHorn|Sound horn.|ExternalWarningSignalling|
|CommunicationSignalEmergency|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalEmergency|Signal emergency.|ExternalEmergencySignalling|
|CommunicationSignalHazard|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalHazard|Signal hazard.|ExternalWarningSignalling|
|CommunicationSignalLeft|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalLeft|Signal left.|ExternalIntentSignalling|
|CommunicationSignalRight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalRight|Signal right.|ExternalIntentSignalling|
|CommunicationSignalSlowing|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationSignalSlowing|Signal slowing.|ExternalIntentSignalling|
|CommunicationTechnology|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnology|Communication connectivity technology.|ConnectivityCommunication|
|CommunicationTechnologyCellular|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyCellular|Cellular (e.g. 2G, 2.5G, 3G, 4G, 5G).|CommunicationTechnology|
|CommunicationTechnologyDSRC|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyDSRC|Dedicated short-range communications (DSRC).|CommunicationTechnology|
|CommunicationTechnologyITSG5|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyITSG5|Intelligent transport systems (ITS-G5).|CommunicationTechnology|
|CommunicationTechnologySatellite|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologySatellite|Satellite.|CommunicationTechnology|
|CommunicationTechnologySidelinkPC5|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologySidelinkPC5|Sidelink PC5.|CommunicationTechnology|
|CommunicationTechnologyWLAN|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTechnologyWLAN|WLAN.|CommunicationTechnology|
|CommunicationType|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationType|Type of communication connectivity.|ConnectivityCommunication|
|CommunicationTypeFleetManagement|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTypeFleetManagement|Fleet management.|CommunicationType|
|CommunicationTypeTrafficManagement|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTypeTrafficManagement|Traffic management.|CommunicationType|
|CommunicationTypeV2X|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationTypeV2X|Vehicle to everything communication (V2X).|CommunicationType|
|CommunicationUplink|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationUplink|Uplink communication characteristics.|ConnectivityCommunication|
|CommunicationUplinkLatency|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationUplinkLatency|Uplink latency.|CommunicationUplink|
|CommunicationUplinkThroughput|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationUplinkThroughput|Uplink throughput.|CommunicationUplink|
|CommunicationV2I|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2I|Vehicle to infrastructure communication (V2I).|CommunicationTypeV2X|
|CommunicationV2N|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2N|Vehicle to network communication (V2N).|CommunicationTypeV2X|
|CommunicationV2P|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2P|Vehicle to pedestrian communication (V2P).|CommunicationTypeV2X|
|CommunicationV2V|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationV2V|Vehicle to vehicle communication (V2V).|CommunicationTypeV2X|
|CommunicationWave|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/CommunicationWave|Wave.|ExternalIntentSignalling|
|ConnectivityCommunication|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityCommunication|Communication connectivity attributes: communication type, technology, and downlink/uplink characteristics.|EnvironmentConnectivity|
|ConnectivityPositioning|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityPositioning|Type of positioning system.|EnvironmentConnectivity|
|ConnectivityRTKCorrection|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrection|Type of real-time kinematic (RTK) correction service.|EnvironmentConnectivity|
|ConnectivityRTKCorrectionCountrySpecific|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrectionCountrySpecific|Country specific.|ConnectivityRTKCorrection|
|ConnectivityRTKCorrectionGlobalSpecific|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrectionGlobalSpecific|Global specific (NovAtel satellite).|ConnectivityRTKCorrection|
|ConnectivityRTKCorrectionSiteSpecific|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ConnectivityRTKCorrectionSiteSpecific|Site specific.|ConnectivityRTKCorrection|
|DaySunElevation|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DaySunElevation|Presence of a specified sun elevation above the horizon.|EnvironmentIllumination|
|DaySunPosition|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DaySunPosition|Position of the sun relative to the direction of travel.|IlluminationDaytime|
|DrivableAreaEdge|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaEdge|Type of drivable area edge.|SceneryDrivableArea|
|DrivableAreaGeometry|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaGeometry|Drivable area geometry.|SceneryDrivableArea|
|DrivableAreaLaneSpecification|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaLaneSpecification|Drivable area lane specification.|SceneryDrivableArea|
|DrivableAreaSigns|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSigns|Drivable area signs.|SceneryDrivableArea|
|DrivableAreaSpeedLimit|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSpeedLimit|Presence of a specified speed limit for the drivable area type.|SceneryDrivableArea|
|DrivableAreaSurface|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurface|Drivable area surface.|SceneryDrivableArea|
|DrivableAreaSurfaceCondition|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurfaceCondition|Type of drivable area surface condition.|DrivableAreaSurface|
|DrivableAreaSurfaceFeature|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurfaceFeature|Type of drivable area surface feature.|DrivableAreaSurface|
|DrivableAreaSurfaceType|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaSurfaceType|Type of drivable area surface.|DrivableAreaSurface|
|DrivableAreaType|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DrivableAreaType|Type of drivable area.|SceneryDrivableArea|
|DynamicElementsSubjectVehicle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DynamicElementsSubjectVehicle|Subject vehicle dynamic element.|OddDynamicElements|
|DynamicElementsTraffic|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/DynamicElementsTraffic|Traffic dynamic elements.|OddDynamicElements|
|EdgeBurningMaterials|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeBurningMaterials|Burning materials at the roadside.|DrivableAreaEdge|
|EdgeLineMarkers|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeLineMarkers|Line markers.|DrivableAreaEdge|
|EdgeNone|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeNone|None.|DrivableAreaEdge|
|EdgeSheerDrop|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeSheerDrop|Sheer drop.|DrivableAreaEdge|
|EdgeShoulder|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeShoulder|Shoulder.|DrivableAreaEdge|
|EdgeShoulderGrass|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeShoulderGrass|Shoulder (grass).|EdgeShoulder|
|EdgeShoulderPavedOrGravel|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeShoulderPavedOrGravel|Shoulder (paved or gravel).|EdgeShoulder|
|EdgeSnowbanks|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeSnowbanks|Snowbanks.|DrivableAreaEdge|
|EdgeSolidBarriers|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeSolidBarriers|Solid barriers (e.g. grating, rails, curb, cones).|DrivableAreaEdge|
|EdgeTemporaryLineMarkers|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeTemporaryLineMarkers|Temporary line markers.|DrivableAreaEdge|
|EdgeWaterOnRoadside|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EdgeWaterOnRoadside|Water on the roadside.|DrivableAreaEdge|
|EnvironmentConnectivity|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentConnectivity|Connectivity conditions.|OddEnvironment|
|EnvironmentIllumination|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentIllumination|Illumination conditions.|OddEnvironment|
|EnvironmentParticulates|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentParticulates|Type of particulates present in the environment.|OddEnvironment|
|EnvironmentWeather|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/EnvironmentWeather|Weather conditions.|OddEnvironment|
|ExternalEmergencySignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalEmergencySignalling|External emergency signalling (e.g. police or ambulance sirens, police officer's gestures).|ExternalSignalling|
|ExternalIntentSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalIntentSignalling|External intent signalling (e.g. turning indicators, turn-hand gestures).|ExternalSignalling|
|ExternalSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalSignalling|External signalling; indicates the actor's state or intent to other actors in its vicinity.|BehaviourSignalling|
|ExternalWarningSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ExternalWarningSignalling|External warning signalling (e.g. hazard lights, horn).|ExternalSignalling|
|FixedSigns|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedSigns|Fixed signs.|SignFeature|
|FixedStructureBuilding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureBuilding|Buildings.|SceneryFixedStructure|
|FixedStructureStreetFurniture|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureStreetFurniture|Street furniture (e.g. bollards).|SceneryFixedStructure|
|FixedStructureStreetlight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureStreetlight|Street lights.|SceneryFixedStructure|
|FixedStructureVegetation|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/FixedStructureVegetation|Vegetation.|SceneryFixedStructure|
|GeometryHorizontal|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/GeometryHorizontal|Horizontal plane geometry of the drivable area.|DrivableAreaGeometry|
|GeometryLongitudinal|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/GeometryLongitudinal|Longitudinal plane geometry of the drivable area.|DrivableAreaGeometry|
|GeometryTransverse|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/GeometryTransverse|Type of transverse geometry.|DrivableAreaGeometry|
|HorizontalCurves|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HorizontalCurves|Presence of curved roadway geometry.|GeometryHorizontal|
|HorizontalStraights|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HorizontalStraights|Presence of straight roadway geometry.|GeometryHorizontal|
|HumanCyclist|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanCyclist|Bicycle (equipment and its rider).|RoadUserHuman|
|HumanDriver|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanDriver|Driver.|RoadUserOccupant|
|HumanEscooter|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanEscooter|E-scooter (equipment and its rider).|RoadUserHuman|
|HumanMotorcycle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanMotorcycle|Motorcycle (equipment and its rider).|RoadUserHuman|
|HumanPassenger|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanPassenger|Passenger.|RoadUserOccupant|
|HumanPedestrian|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanPedestrian|Pedestrian.|RoadUserHuman|
|HumanPersonalTransporter|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanPersonalTransporter|Personal transporter (equipment and its rider).|RoadUserHuman|
|HumanStroller|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanStroller|Stroller (equipment and the person pushing it).|RoadUserHuman|
|HumanWheelchair|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/HumanWheelchair|Wheelchair (equipment and its user).|RoadUserHuman|
|IlluminationArtificial|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationArtificial|Type of artificial illumination.|EnvironmentIllumination|
|IlluminationCloudiness|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationCloudiness|Presence of cloudiness.|EnvironmentIllumination|
|IlluminationDaytime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationDaytime|Daytime (ambient illuminance greater than 2 000 lx).|IlluminationNatural|
|IlluminationLowAmbient|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationLowAmbient|Low-ambient lighting condition (between daytime and night time).|IlluminationNatural|
|IlluminationNatural|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationNatural|Type of natural illumination (daytime, night time or low-ambient lighting).|EnvironmentIllumination|
|IlluminationNightTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IlluminationNightTime|Night time (ambient illuminance less than 1 lx).|IlluminationNatural|
|InformationSignsUniform|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsUniform|Uniform messaging.|SignsInformation|
|InformationSignsUniformFullTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsUniformFullTime|Uniform full-time.|InformationSignsUniform|
|InformationSignsUniformTemporary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsUniformTemporary|Uniform temporary.|InformationSignsUniform|
|InformationSignsVariable|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsVariable|Variable messaging.|SignsInformation|
|InformationSignsVariableFullTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsVariableFullTime|Variable full-time.|InformationSignsVariable|
|InformationSignsVariableTemporary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InformationSignsVariableTemporary|Variable temporary.|InformationSignsVariable|
|InternalEmergencySignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalEmergencySignalling|Internal emergency signalling (e.g. forward collision warning, handover request).|InternalSignalling|
|InternalIntentSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalIntentSignalling|Internal intent signalling (e.g. turning indicators, HMI message for no-user-in-charge vehicles).|InternalSignalling|
|InternalSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalSignalling|Internal signalling; indicates the vehicle's state or intent to its occupants.|BehaviourSignalling|
|InternalWarningSignalling|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/InternalWarningSignalling|Internal warning signalling (e.g. low tyre pressure, engine warning light).|InternalSignalling|
|IntersectionCrossroad|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionCrossroad|Crossroads.|JunctionIntersection|
|IntersectionCrossroadNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionCrossroadNonSignalised|Non-signalised crossroads.|IntersectionCrossroad|
|IntersectionCrossroadSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionCrossroadSignalised|Signalised crossroads.|IntersectionCrossroad|
|IntersectionGradeSeparated|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionGradeSeparated|Grade separated.|JunctionIntersection|
|IntersectionGradeSeparatedNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionGradeSeparatedNonSignalised|Non-signalised grade separated junction.|IntersectionGradeSeparated|
|IntersectionGradeSeparatedSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionGradeSeparatedSignalised|Signalised grade separated junction.|IntersectionGradeSeparated|
|IntersectionStaggered|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionStaggered|Staggered.|JunctionIntersection|
|IntersectionStaggeredNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionStaggeredNonSignalised|Non-signalised staggered junction.|IntersectionStaggered|
|IntersectionStaggeredSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionStaggeredSignalised|Signalised staggered junction.|IntersectionStaggered|
|IntersectionTJunction|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionTJunction|T-Junctions.|JunctionIntersection|
|IntersectionTJunctionNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionTJunctionNonSignalised|Non-signalised T-junction.|IntersectionTJunction|
|IntersectionTJunctionSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionTJunctionSignalised|Signalised T-junction.|IntersectionTJunction|
|IntersectionYJunction|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionYJunction|Y-Junction.|JunctionIntersection|
|IntersectionYJunctionNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionYJunctionNonSignalised|Non-signalised Y-junction.|IntersectionYJunction|
|IntersectionYJunctionSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/IntersectionYJunctionSignalised|Signalised Y-junction.|IntersectionYJunction|
|JunctionIntersection|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/JunctionIntersection|Type of intersection.|SceneryJunction|
|JunctionRoundabout|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/JunctionRoundabout|Type of roundabout.|SceneryJunction|
|LaneSpecificationDimensions|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationDimensions|Presence of specified lane dimensions.|DrivableAreaLaneSpecification|
|LaneSpecificationLaneCount|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationLaneCount|Number of lanes of the tagged road or drivable area.|DrivableAreaLaneSpecification|
|LaneSpecificationMarking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationMarking|Type of lane marking.|DrivableAreaLaneSpecification|
|LaneSpecificationSpeedLimit|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationSpeedLimit|Presence of a specified lane speed limit.|DrivableAreaLaneSpecification|
|LaneSpecificationTravelDirection|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationTravelDirection|Direction of travel.|DrivableAreaLaneSpecification|
|LaneSpecificationType|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationType|Type of lane.|DrivableAreaLaneSpecification|
|LaneSpecificationUsage|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneSpecificationUsage|Presence of a specified lane usage.|DrivableAreaLaneSpecification|
|LaneTypeBus|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeBus|Bus lane.|LaneSpecificationType|
|LaneTypeCycle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeCycle|Cycle lane.|LaneSpecificationType|
|LaneTypeEmergency|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeEmergency|Emergency lane.|LaneSpecificationType|
|LaneTypeShared|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeShared|Shared lane.|LaneSpecificationType|
|LaneTypeSpecial|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeSpecial|Special purpose lane.|LaneSpecificationType|
|LaneTypeTraffic|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeTraffic|Traffic lane.|LaneSpecificationType|
|LaneTypeTram|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LaneTypeTram|Tram lane.|LaneSpecificationType|
|LongitudinalDownSlope|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LongitudinalDownSlope|Presence of a downhill gradient.|GeometryLongitudinal|
|LongitudinalLevelPlane|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LongitudinalLevelPlane|Presence of a level longitudinal plane.|GeometryLongitudinal|
|LongitudinalUpSlope|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/LongitudinalUpSlope|Presence of an uphill gradient.|GeometryLongitudinal|
|MotionAccelerate|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionAccelerate|Accelerate; the vehicle's velocity gradient is positive.|BehaviourMotion|
|MotionCutAcross|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionCutAcross|Cut across; the trajectory of the actor is perpendicular to another actor trajectory.|BehaviourMotion|
|MotionCutIn|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionCutIn|Cut-in; the actor moves in front of another actor by a lane change.|BehaviourMotion|
|MotionCutOut|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionCutOut|Cut-out; the actor changes lane to move away from an actor it is in front of.|BehaviourMotion|
|MotionDecelerate|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionDecelerate|Decelerate; the vehicle's velocity gradient is negative.|BehaviourMotion|
|MotionDrive|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionDrive|Drive in-lane; the vehicle remains in its lane (physically demarcated or virtual lanes).|BehaviourMotion|
|MotionLaneChange|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionLaneChange|Lane change; the vehicle moves from its current lane of travel to an adjacent lane.|BehaviourMotion|
|MotionLaneChangeLeft|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionLaneChangeLeft|Lane change to the left.|MotionLaneChange|
|MotionLaneChangeRight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionLaneChangeRight|Lane change to the right.|MotionLaneChange|
|MotionNonVehicle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicle|Motion performed by a non-vehicle actor (such as a pedestrian or animal); behaviourActor is restricted to traffic agents.|BehaviourMotion|
|MotionNonVehicleCross|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleCross|Cross the road at a demarcated or non-demarcated point (non-vehicle actor).|MotionNonVehicle|
|MotionNonVehicleJog|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleJog|Jog or moderate speed (over 4 km/h but under 6 km/h).|MotionNonVehicle|
|MotionNonVehicleJump|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleJump|Jump (non-vehicle actor).|MotionNonVehicle|
|MotionNonVehicleRun|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleRun|Run or fast speed (over 6 km/h).|MotionNonVehicle|
|MotionNonVehicleSlide|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleSlide|Slide; unintentional movement such as tripping, falling or skidding.|MotionNonVehicle|
|MotionNonVehicleTurnLeft|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleTurnLeft|Turn left by a non-vehicle actor (e.g. pedestrian, animal).|MotionNonVehicle|
|MotionNonVehicleTurnRight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleTurnRight|Turn right by a non-vehicle actor (e.g. pedestrian, animal).|MotionNonVehicle|
|MotionNonVehicleWait|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleWait|Wait (non-vehicle actor).|MotionNonVehicle|
|MotionNonVehicleWalk|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionNonVehicleWalk|Walk or slow speed (under 4 km/h).|MotionNonVehicle|
|MotionOvertake|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionOvertake|Overtake; the actor moves from behind to in front of another actor in the same lane.|BehaviourMotion|
|MotionParkingManoeuvre|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionParkingManoeuvre|Parking manoeuvre; the vehicle moves into a demarcated or non-demarcated parking area, ending stopped.|BehaviourMotion|
|MotionPass|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionPass|Pass; the actor moves in front of another actor in an adjacent lane.|BehaviourMotion|
|MotionReverse|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionReverse|Reverse; the vehicle moves in the reverse or opposite direction.|BehaviourMotion|
|MotionStop|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionStop|Stop position; the vehicle reaches zero velocity and maintains its position.|BehaviourMotion|
|MotionTurnabout|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnabout|Turnabout; the vehicle changes its direction of travel by 180 degrees (e.g. U-turn, three-point turn, K-turn).|BehaviourMotion|
|MotionTurnLeft|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeft|Turn left; the vehicle's trajectory changes its forward direction toward the left where the road layout allows a turn.|BehaviourMotion|
|MotionTurnLeftNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeftNonSignalised|Turn left without working traffic signal infrastructure for aid.|MotionTurnLeft|
|MotionTurnLeftSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeftSignalised|Turn left with working traffic signal infrastructure for aid.|MotionTurnLeft|
|MotionTurnLeftUnprotected|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnLeftUnprotected|Unprotected turn left; working traffic infrastructure for aid may or may not be present, but the turn is still permitted.|MotionTurnLeft|
|MotionTurnRight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRight|Turn right; the vehicle's trajectory changes its forward direction toward the right where the road layout allows a turn.|BehaviourMotion|
|MotionTurnRightNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRightNonSignalised|Turn right without working traffic signal infrastructure for aid.|MotionTurnRight|
|MotionTurnRightSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRightSignalised|Turn right with working traffic signal infrastructure for aid.|MotionTurnRight|
|MotionTurnRightUnprotected|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionTurnRightUnprotected|Unprotected turn right; working traffic infrastructure for aid may or may not be present, but the turn is still permitted.|MotionTurnRight|
|MotionYield|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MotionYield|Yield; the actor stops and waits in reaction to another actor or road feature.|BehaviourMotion|
|MovableSigns|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/MovableSigns|Movable signs.|SignFeature|
|NoLaneMarking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/NoLaneMarking|No lane marking.|LaneSpecificationMarking|
|Odd|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Odd|Operational Design Domain tag.|Tag|
|OddDynamicElements|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/OddDynamicElements|Dynamic elements subset of the operational design domain.|Odd|
|OddEnvironment|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/OddEnvironment|Environment-related subset of the operational design domain.|Odd|
|OddScenery|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/OddScenery|Scenery-related subset of the operational design domain.|Odd|
|ParticulatesBlowingDebris|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesBlowingDebris|Blowing debris.|EnvironmentParticulates|
|ParticulatesDust|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesDust|Dust.|EnvironmentParticulates|
|ParticulatesInsectSwarms|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesInsectSwarms|Insect swarms (e.g. periodic emergence of locusts).|EnvironmentParticulates|
|ParticulatesIntensity|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesIntensity|Presence of a specified particulates intensity.|EnvironmentParticulates|
|ParticulatesPollution|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesPollution|Smoke and pollution.|EnvironmentParticulates|
|ParticulatesSand|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesSand|Sand.|EnvironmentParticulates|
|ParticulatesSize|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesSize|Presence of a specified particulates size.|EnvironmentParticulates|
|ParticulatesVolcanic|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesVolcanic|Volcanic ash.|EnvironmentParticulates|
|ParticulatesWater|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesWater|Non-precipitating water droplets (i.e. mist/fog).|EnvironmentParticulates|
|ParticulatesWaterSpray|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ParticulatesWaterSpray|Water spray.|EnvironmentParticulates|
|PositioningGalileo|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningGalileo|Galileo.|PositioningSatellite|
|PositioningGlonass|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningGlonass|GLObal NAvigation Satellite System (GLONASS).|PositioningSatellite|
|PositioningGps|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningGps|Global Positioning System (GPS).|PositioningSatellite|
|PositioningLocal|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocal|Local positioning.|ConnectivityPositioning|
|PositioningLocalIRNSS|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocalIRNSS|Indian Regional Navigation Satellite System (IRNSS).|PositioningLocal|
|PositioningLocalNavIC|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocalNavIC|NavIC.|PositioningLocal|
|PositioningLocalQZSS|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningLocalQZSS|Quasi-Zenith Satellite System (QZSS).|PositioningLocal|
|PositioningSatellite|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningSatellite|Satellite based global positioning.|ConnectivityPositioning|
|PositioningSatelliteBeiDou|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningSatelliteBeiDou|BeiDou.|PositioningSatellite|
|PositioningSatelliteRTK|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PositioningSatelliteRTK|Real-time kinematic positioning (RTK).|PositioningSatellite|
|PostmanoeuvrePositioning|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PostmanoeuvrePositioning|Post-manoeuvre positioning of the actor after the execution of a manoeuvre.|BehaviourPositioning|
|PremanoeuvrePositioning|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/PremanoeuvrePositioning|Pre-manoeuvre positioning of the actor before the execution of a manoeuvre.|BehaviourPositioning|
|QuantitativeValue|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/QuantitativeValue|A closed or one-sided interval for a quantitative tag value. At least one of minValue and maxValue is required.||
|RainType|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainType|Type of rainfall.|WeatherRain|
|RainTypeConvective|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainTypeConvective|Convective.|RainType|
|RainTypeDynamic|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainTypeDynamic|Dynamic.|RainType|
|RainTypeOrographic|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RainTypeOrographic|Orographic.|RainType|
|RegulatorySignsUniform|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsUniform|Uniform messaging.|SignsRegulatory|
|RegulatorySignsUniformFullTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsUniformFullTime|Uniform full-time.|RegulatorySignsUniform|
|RegulatorySignsUniformTemporary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsUniformTemporary|Uniform temporary.|RegulatorySignsUniform|
|RegulatorySignsVariable|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsVariable|Variable messaging.|SignsRegulatory|
|RegulatorySignsVariableFullTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsVariableFullTime|Variable full-time.|RegulatorySignsVariable|
|RegulatorySignsVariableTemporary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RegulatorySignsVariableTemporary|Variable temporary.|RegulatorySignsVariable|
|RoadTypeDistributor|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeDistributor|Distributor roads.|DrivableAreaType|
|RoadTypeDistributorManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeDistributorManaged|Distributor roads with active traffic management.|RoadTypeDistributor|
|RoadTypeDistributorUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeDistributorUnmanaged|Distributor roads without active traffic management.|RoadTypeDistributor|
|RoadTypeMinor|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMinor|Minor or local roads.|DrivableAreaType|
|RoadTypeMinorManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMinorManaged|Minor or local roads with active traffic management.|RoadTypeMinor|
|RoadTypeMinorUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMinorUnmanaged|Minor or local roads without active traffic management.|RoadTypeMinor|
|RoadTypeMotorway|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMotorway|Motorways.|DrivableAreaType|
|RoadTypeMotorwayManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMotorwayManaged|Motorways with active traffic management (smart motorways).|RoadTypeMotorway|
|RoadTypeMotorwayUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeMotorwayUnmanaged|Motorways without active traffic management.|RoadTypeMotorway|
|RoadTypeParking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeParking|Parking space.|DrivableAreaType|
|RoadTypeParkingManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeParkingManaged|Parking space with active traffic management.|RoadTypeParking|
|RoadTypeParkingUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeParkingUnmanaged|Parking space without active traffic management.|RoadTypeParking|
|RoadTypePrimary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypePrimary|Primary roads.|DrivableAreaType|
|RoadTypePrimaryManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypePrimaryManaged|Primary roads with active traffic management.|RoadTypePrimary|
|RoadTypePrimaryUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypePrimaryUnmanaged|Primary roads without active traffic management.|RoadTypePrimary|
|RoadTypeRadial|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeRadial|Radial roads.|DrivableAreaType|
|RoadTypeRadialManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeRadialManaged|Radial roads with active traffic management.|RoadTypeRadial|
|RoadTypeRadialUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeRadialUnmanaged|Radial roads without active traffic management.|RoadTypeRadial|
|RoadTypeShared|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeShared|Shared space.|DrivableAreaType|
|RoadTypeSharedManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSharedManaged|Shared space with active traffic management.|RoadTypeShared|
|RoadTypeSharedUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSharedUnmanaged|Shared space without active traffic management.|RoadTypeShared|
|RoadTypeSlip|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSlip|Slip roads.|DrivableAreaType|
|RoadTypeSlipManaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSlipManaged|Slip roads with active traffic management.|RoadTypeSlip|
|RoadTypeSlipUnmanaged|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadTypeSlipUnmanaged|Slip roads without active traffic management.|RoadTypeSlip|
|RoadUser|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUser|A road user participating in the scenario.|Tag|
|RoadUserAnimal|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserAnimal|Animal road user.|RoadUser|
|RoadUserHorseRider|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserHorseRider|Horse riders.|RoadUser|
|RoadUserHuman|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserHuman|Vulnerable road user (non-protected road user per ISO 34503:2023, 3.5 and PAS 1883:2025, 5.2).|RoadUser|
|RoadUserNonMotorVehicle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserNonMotorVehicle|Non-motor vehicle.|RoadUser|
|RoadUserOccupant|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserOccupant|Protected in-vehicle human occupant (driver or passenger; not a vulnerable road user).|RoadUser|
|RoadUserVehicle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoadUserVehicle|Motor vehicle road user.|RoadUser|
|RoundaboutCompact|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompact|Compact roundabout.|JunctionRoundabout|
|RoundaboutCompactNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactNonSignalised|Compact non-signalised.|RoundaboutCompact|
|RoundaboutCompactNonSignalisedWithoutYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactNonSignalisedWithoutYielding|Compact non-signalised roundabout without yielding traffic.|RoundaboutCompactNonSignalised|
|RoundaboutCompactNonSignalisedWithYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactNonSignalisedWithYielding|Compact non-signalised roundabout with yielding traffic.|RoundaboutCompactNonSignalised|
|RoundaboutCompactSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutCompactSignalised|Compact signalised.|RoundaboutCompact|
|RoundaboutDouble|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDouble|Double roundabout.|JunctionRoundabout|
|RoundaboutDoubleNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleNonSignalised|Double non-signalised.|RoundaboutDouble|
|RoundaboutDoubleNonSignalisedWithoutYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleNonSignalisedWithoutYielding|Double non-signalised roundabout without yielding traffic.|RoundaboutDoubleNonSignalised|
|RoundaboutDoubleNonSignalisedWithYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleNonSignalisedWithYielding|Double non-signalised roundabout with yielding traffic.|RoundaboutDoubleNonSignalised|
|RoundaboutDoubleSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutDoubleSignalised|Double signalised.|RoundaboutDouble|
|RoundaboutLarge|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLarge|Large roundabout.|JunctionRoundabout|
|RoundaboutLargeNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeNonSignalised|Large non-signalised.|RoundaboutLarge|
|RoundaboutLargeNonSignalisedWithoutYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeNonSignalisedWithoutYielding|Large non-signalised roundabout without yielding traffic.|RoundaboutLargeNonSignalised|
|RoundaboutLargeNonSignalisedWithYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeNonSignalisedWithYielding|Large non-signalised roundabout with yielding traffic.|RoundaboutLargeNonSignalised|
|RoundaboutLargeSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutLargeSignalised|Large signalised.|RoundaboutLarge|
|RoundaboutMini|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMini|Mini roundabout.|JunctionRoundabout|
|RoundaboutMiniNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniNonSignalised|Mini non-signalised.|RoundaboutMini|
|RoundaboutMiniNonSignalisedWithoutYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniNonSignalisedWithoutYielding|Mini non-signalised roundabout without yielding traffic.|RoundaboutMiniNonSignalised|
|RoundaboutMiniNonSignalisedWithYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniNonSignalisedWithYielding|Mini non-signalised roundabout with yielding traffic.|RoundaboutMiniNonSignalised|
|RoundaboutMiniSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMiniSignalised|Mini signalised.|RoundaboutMini|
|RoundaboutMultiple|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultiple|Multiple roundabout complex.|JunctionRoundabout|
|RoundaboutMultipleNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleNonSignalised|Multiple non-signalised.|RoundaboutMultiple|
|RoundaboutMultipleNonSignalisedWithoutYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleNonSignalisedWithoutYielding|Multiple non-signalised roundabout without yielding traffic.|RoundaboutMultipleNonSignalised|
|RoundaboutMultipleNonSignalisedWithYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleNonSignalisedWithYielding|Multiple non-signalised roundabout with yielding traffic.|RoundaboutMultipleNonSignalised|
|RoundaboutMultipleSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutMultipleSignalised|Multiple signalised.|RoundaboutMultiple|
|RoundaboutNormal|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormal|Normal roundabout.|JunctionRoundabout|
|RoundaboutNormalNonSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalNonSignalised|Normal non-signalised.|RoundaboutNormal|
|RoundaboutNormalNonSignalisedWithoutYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalNonSignalisedWithoutYielding|Normal non-signalised roundabout without yielding traffic.|RoundaboutNormalNonSignalised|
|RoundaboutNormalNonSignalisedWithYielding|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalNonSignalisedWithYielding|Normal non-signalised roundabout with yielding traffic.|RoundaboutNormalNonSignalised|
|RoundaboutNormalSignalised|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/RoundaboutNormalSignalised|Normal signalised.|RoundaboutNormal|
|Scenario|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Scenario|A scenario categorized by OpenLABEL tags under open-world semantics: a present tag states that the condition or behaviour occurs in the scenario and an absent tag is unstated (may or may not occur). In the ASAM JSON layer (Section 8.2.2), boundary_list and boundary_mode define a closed-world subset where absent tags inside the subset are negated while tags outside remain open-world.||
|SceneryDrivableArea|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryDrivableArea|Drivable area of the scenery.|OddScenery|
|SceneryFixedStructure|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryFixedStructure|Type of basic road structure present in the scenery.|OddScenery|
|SceneryJunction|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryJunction|Junctions present in the scenery.|OddScenery|
|ScenerySpecialStructure|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ScenerySpecialStructure|Type of special structure present in the scenery.|OddScenery|
|SceneryTemporaryStructure|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryTemporaryStructure|Type of temporary drivable area structure present in the scenery.|OddScenery|
|SceneryZone|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SceneryZone|Type of zone.|OddScenery|
|SignFeature|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignFeature|Sign feature (fixed or movable).|DrivableAreaSigns|
|SignsInformation|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignsInformation|Type of information sign.|DrivableAreaSigns|
|SignsRegulatory|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignsRegulatory|Type of regulatory sign.|DrivableAreaSigns|
|SignsWarning|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SignsWarning|Type of warning sign.|DrivableAreaSigns|
|SpecialStructureAutoAccess|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureAutoAccess|Automatic access control.|ScenerySpecialStructure|
|SpecialStructureBridge|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureBridge|Bridges.|ScenerySpecialStructure|
|SpecialStructurePedestrianCrossing|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructurePedestrianCrossing|Pedestrian crossings.|ScenerySpecialStructure|
|SpecialStructureRailCrossing|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureRailCrossing|Rail crossings.|ScenerySpecialStructure|
|SpecialStructuresDimension|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimension|Dimension of a special structure.|ScenerySpecialStructure|
|SpecialStructuresDimensionHeight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionHeight|Presence of a specified special structure height.|SpecialStructuresDimension|
|SpecialStructuresDimensionLength|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionLength|Presence of a specified special structure length.|SpecialStructuresDimension|
|SpecialStructuresDimensionShoulderWidth|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionShoulderWidth|Presence of a specified special structure shoulder width.|SpecialStructuresDimension|
|SpecialStructuresDimensionWidth|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresDimensionWidth|Presence of a specified special structure width.|SpecialStructuresDimension|
|SpecialStructuresUsage|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresUsage|How the special structure is used by the vehicle (driving on or under it).|ScenerySpecialStructure|
|SpecialStructuresUsageDrivingOn|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresUsageDrivingOn|Driving on.|SpecialStructuresUsage|
|SpecialStructuresUsageDrivingUnder|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructuresUsageDrivingUnder|Driving under.|SpecialStructuresUsage|
|SpecialStructureTollPlaza|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureTollPlaza|Toll plaza.|ScenerySpecialStructure|
|SpecialStructureTunnel|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SpecialStructureTunnel|Tunnels.|ScenerySpecialStructure|
|SubjectVehicleSpeed|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SubjectVehicleSpeed|Presence of a specified subject vehicle speed.|DynamicElementsSubjectVehicle|
|SunPositionBehind|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionBehind|Sun behind.|DaySunPosition|
|SunPositionFront|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionFront|Sun in front.|DaySunPosition|
|SunPositionLeft|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionLeft|Sun on the left.|DaySunPosition|
|SunPositionRight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SunPositionRight|Sun on the right.|DaySunPosition|
|SurfaceConditionContamination|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContamination|Surface contamination.|DrivableAreaSurfaceCondition|
|SurfaceConditionContaminationLava|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContaminationLava|Lava/burning liquid.|SurfaceConditionContamination|
|SurfaceConditionContaminationSandSilt|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContaminationSandSilt|Sand/silt.|SurfaceConditionContamination|
|SurfaceConditionContaminationSettledAsh|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionContaminationSettledAsh|Settled ash.|SurfaceConditionContamination|
|SurfaceConditionFlooded|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionFlooded|Flooded roadways.|DrivableAreaSurfaceCondition|
|SurfaceConditionFloodedFlowingWater|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionFloodedFlowingWater|Flowing water.|SurfaceConditionFlooded|
|SurfaceConditionIcy|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionIcy|Icy.|DrivableAreaSurfaceCondition|
|SurfaceConditionIcyBlack|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionIcyBlack|Black ice.|SurfaceConditionIcy|
|SurfaceConditionIcyPacked|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionIcyPacked|Packed snow/ice.|SurfaceConditionIcy|
|SurfaceConditionSnow|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionSnow|Snow on drivable area.|DrivableAreaSurfaceCondition|
|SurfaceConditionStandingWater|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionStandingWater|Standing water.|DrivableAreaSurfaceCondition|
|SurfaceConditionStandingWaterStill|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionStandingWaterStill|Still water.|SurfaceConditionStandingWater|
|SurfaceConditionWet|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceConditionWet|Wet road.|DrivableAreaSurfaceCondition|
|SurfaceFeatureArtificial|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureArtificial|Artificial surface features (e.g. speed bumps and intentional speed reduction obstacles).|DrivableAreaSurfaceFeature|
|SurfaceFeatureCrack|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureCrack|Cracks.|DrivableAreaSurfaceFeature|
|SurfaceFeatureCutRoadSurface|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureCutRoadSurface|Cut road surface.|DrivableAreaSurfaceFeature|
|SurfaceFeatureEarthquake|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureEarthquake|Earthquake induced road dislocation.|DrivableAreaSurfaceFeature|
|SurfaceFeatureEarthquakeHorizontal|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureEarthquakeHorizontal|Earthquake induced horizontal road dislocation.|SurfaceFeatureEarthquake|
|SurfaceFeatureEarthquakeVertical|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureEarthquakeVertical|Earthquake induced vertical road dislocation.|SurfaceFeatureEarthquake|
|SurfaceFeaturePothole|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeaturePothole|Potholes.|DrivableAreaSurfaceFeature|
|SurfaceFeatureRut|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureRut|Ruts.|DrivableAreaSurfaceFeature|
|SurfaceFeatureSpeedBump|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureSpeedBump|Speed bump.|SurfaceFeatureArtificial|
|SurfaceFeatureSpeedReductionObstacle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureSpeedReductionObstacle|Intentional speed reduction obstacle (e.g. chicane, speed cushion, raised table, rumble strip).|SurfaceFeatureArtificial|
|SurfaceFeatureSwell|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceFeatureSwell|Swells.|DrivableAreaSurfaceFeature|
|SurfaceTypeAsphalt|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeAsphalt|Asphalt.|SurfaceTypeUniform|
|SurfaceTypeCementConcrete|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeCementConcrete|Cement concrete.|DrivableAreaSurfaceType|
|SurfaceTypeCobblestone|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeCobblestone|Cobblestone.|SurfaceTypeSegmented|
|SurfaceTypeGraniteSetts|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeGraniteSetts|Granite setts.|SurfaceTypeSegmented|
|SurfaceTypeGravel|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeGravel|Gravel.|SurfaceTypeLoose|
|SurfaceTypeLoose|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeLoose|Loose surface (e.g. gravel).|DrivableAreaSurfaceType|
|SurfaceTypePavers|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypePavers|Pavers.|SurfaceTypeSegmented|
|SurfaceTypeSegmented|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeSegmented|Segmented surface (e.g. concrete slabs, cobblestones, granite setts).|DrivableAreaSurfaceType|
|SurfaceTypeUniform|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/SurfaceTypeUniform|Uniform surface (e.g. asphalt).|DrivableAreaSurfaceType|
|Tag|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/Tag|The base tag.||
|TemporaryLaneMarking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryLaneMarking|Temporary lane marking.|LaneSpecificationMarking|
|TemporaryStructureConstructionDetour|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureConstructionDetour|Construction site detours.|SceneryTemporaryStructure|
|TemporaryStructureRefuseCollection|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureRefuseCollection|Refuse collection.|SceneryTemporaryStructure|
|TemporaryStructureRoadSignage|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureRoadSignage|Road signage.|SceneryTemporaryStructure|
|TemporaryStructureRoadWorks|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TemporaryStructureRoadWorks|Road works.|SceneryTemporaryStructure|
|TrafficAgentDensity|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficAgentDensity|Presence of a specified traffic agent density.|DynamicElementsTraffic|
|TrafficAgentType|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficAgentType|Presence of a specified traffic agent type.|DynamicElementsTraffic|
|TrafficFlowRate|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficFlowRate|Presence of a specified traffic flow rate.|DynamicElementsTraffic|
|TrafficSpecialVehicle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficSpecialVehicle|Presence of special vehicles.|DynamicElementsTraffic|
|TrafficVolume|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TrafficVolume|Presence of a specified traffic volume.|DynamicElementsTraffic|
|TransverseBarriers|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseBarriers|Barriers on edges.|GeometryTransverse|
|TransverseDivided|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseDivided|Divided.|GeometryTransverse|
|TransverseLanesTogether|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseLanesTogether|Types of lanes together.|GeometryTransverse|
|TransversePavements|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransversePavements|Pavements.|GeometryTransverse|
|TransverseSuperelevationBanking|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseSuperelevationBanking|Superelevation / banking.|GeometryTransverse|
|TransverseUndivided|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TransverseUndivided|Undivided.|GeometryTransverse|
|TravelDirectionLeft|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TravelDirectionLeft|Left.|LaneSpecificationTravelDirection|
|TravelDirectionRight|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/TravelDirectionRight|Right.|LaneSpecificationTravelDirection|
|VehicleAgricultural|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleAgricultural|Agricultural vehicle.|RoadUserVehicle|
|VehicleBus|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleBus|Bus.|RoadUserVehicle|
|VehicleCar|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleCar|Car.|RoadUserVehicle|
|VehicleConstruction|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleConstruction|Construction vehicle.|RoadUserVehicle|
|VehicleCycle|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleCycle|Cycle.|RoadUserNonMotorVehicle|
|VehicleEmergency|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleEmergency|Emergency vehicle.|RoadUserVehicle|
|VehicleTrailer|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleTrailer|Trailer.|RoadUserNonMotorVehicle|
|VehicleTram|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleTram|Tram train.|RoadUserVehicle|
|VehicleTruck|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleTruck|Truck.|RoadUserVehicle|
|VehicleVan|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/VehicleVan|Van.|RoadUserVehicle|
|WarningSignsUniform|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsUniform|Uniform messaging.|SignsWarning|
|WarningSignsUniformFullTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsUniformFullTime|Uniform full-time.|WarningSignsUniform|
|WarningSignsUniformTemporary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsUniformTemporary|Uniform temporary.|WarningSignsUniform|
|WarningSignsVariable|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsVariable|Variable messaging.|SignsWarning|
|WarningSignsVariableFullTime|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsVariableFullTime|Variable full-time.|WarningSignsVariable|
|WarningSignsVariableTemporary|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WarningSignsVariableTemporary|Variable temporary.|WarningSignsVariable|
|WeatherAmbientAirTemperature|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherAmbientAirTemperature|Presence of a specified ambient air temperature.|EnvironmentWeather|
|WeatherRain|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherRain|Presence of rainfall.|EnvironmentWeather|
|WeatherSnow|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherSnow|Presence of snowfall.|EnvironmentWeather|
|WeatherWind|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/WeatherWind|Presence of wind.|EnvironmentWeather|
|ZoneDenseFoliage|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneDenseFoliage|Dense foliage.|ZoneInterference|
|ZoneDynamic|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneDynamic|Dynamic zone.|SceneryZone|
|ZoneEnvironmental|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneEnvironmental|Environmental zone.|ZoneFixed|
|ZoneFixed|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneFixed|Fixed zone.|SceneryZone|
|ZoneFreightDistributionCentre|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneFreightDistributionCentre|Freight distribution centre.|SceneryZone|
|ZoneGeoFenced|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneGeoFenced|Geo-fenced areas.|SceneryZone|
|ZoneIndustrial|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneIndustrial|Industrial zone.|ZoneFixed|
|ZoneInterference|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneInterference|Interference zones.|SceneryZone|
|ZoneMobileWork|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneMobileWork|Mobile work zone.|ZoneDynamic|
|ZoneOverheadWires|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneOverheadWires|Overhead wires.|ZoneInterference|
|ZoneParkingLot|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneParkingLot|Parking lot.|ZoneFixed|
|ZonePort|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZonePort|Port zone.|SceneryZone|
|ZoneRegion|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneRegion|Regions or states.|SceneryZone|
|ZoneSchool|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneSchool|School zones.|ZoneFixed|
|ZoneTrafficManagement|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneTrafficManagement|Traffic management zones.|ZoneDynamic|
|ZoneUrbanCanyon|https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/ZoneUrbanCanyon|Urban canyon.|ZoneInterference|

## Prefixes

- openlabel_v2: <https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/>
- owl: <http://www.w3.org/2002/07/owl#>
- rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
- rdfs: <http://www.w3.org/2000/01/rdf-schema#>
- sh: <http://www.w3.org/ns/shacl#>
- xsd: <http://www.w3.org/2001/XMLSchema#>

### SHACL Properties

#### openlabel_v2:behaviourActor {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-behaviouractor .property-anchor }
#### openlabel_v2:daySunElevationRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-daysunelevationrange .property-anchor }
#### openlabel_v2:daySunElevationValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-daysunelevationvalue .property-anchor }
#### openlabel_v2:drivableAreaSpeedLimitRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-drivableareaspeedlimitrange .property-anchor }
#### openlabel_v2:drivableAreaSpeedLimitValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-drivableareaspeedlimitvalue .property-anchor }
#### openlabel_v2:hasTag {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-hastag .property-anchor }
#### openlabel_v2:horizontalCurvesRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-horizontalcurvesrange .property-anchor }
#### openlabel_v2:horizontalCurvesValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-horizontalcurvesvalue .property-anchor }
#### openlabel_v2:illuminationCloudinessRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-illuminationcloudinessrange .property-anchor }
#### openlabel_v2:illuminationCloudinessValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-illuminationcloudinessvalue .property-anchor }
#### openlabel_v2:laneSpecificationDimensionsRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationdimensionsrange .property-anchor }
#### openlabel_v2:laneSpecificationDimensionsValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationdimensionsvalue .property-anchor }
#### openlabel_v2:laneSpecificationLaneCountRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationlanecountrange .property-anchor }
#### openlabel_v2:laneSpecificationLaneCountValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationlanecountvalue .property-anchor }
#### openlabel_v2:laneSpecificationSpeedLimitRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationspeedlimitrange .property-anchor }
#### openlabel_v2:laneSpecificationSpeedLimitValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationspeedlimitvalue .property-anchor }
#### openlabel_v2:laneSpecificationUsageValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationusagevalue .property-anchor }
#### openlabel_v2:licenseURI {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-licenseuri .property-anchor }
#### openlabel_v2:longitudinalDownSlopeRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinaldownsloperange .property-anchor }
#### openlabel_v2:longitudinalDownSlopeValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinaldownslopevalue .property-anchor }
#### openlabel_v2:longitudinalUpSlopeRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinalupsloperange .property-anchor }
#### openlabel_v2:longitudinalUpSlopeValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinalupslopevalue .property-anchor }
#### openlabel_v2:maxValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-maxvalue .property-anchor }
#### openlabel_v2:minValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-minvalue .property-anchor }
#### openlabel_v2:motionAccelerateRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motionacceleraterange .property-anchor }
#### openlabel_v2:motionAccelerateValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motionacceleratevalue .property-anchor }
#### openlabel_v2:motionDecelerateRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondeceleraterange .property-anchor }
#### openlabel_v2:motionDecelerateValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondeceleratevalue .property-anchor }
#### openlabel_v2:motionDriveRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondriverange .property-anchor }
#### openlabel_v2:motionDriveValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondrivevalue .property-anchor }
#### openlabel_v2:ownerEmail {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-owneremail .property-anchor }
#### openlabel_v2:ownerName {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-ownername .property-anchor }
#### openlabel_v2:ownerURL {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-ownerurl .property-anchor }
#### openlabel_v2:particulatesIntensityRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatesintensityrange .property-anchor }
#### openlabel_v2:particulatesIntensityValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatesintensityvalue .property-anchor }
#### openlabel_v2:particulatesSizeRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatessizerange .property-anchor }
#### openlabel_v2:particulatesSizeValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatessizevalue .property-anchor }
#### openlabel_v2:particulatesWaterRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulateswaterrange .property-anchor }
#### openlabel_v2:particulatesWaterValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulateswatervalue .property-anchor }
#### openlabel_v2:scenarioCreatedDate {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariocreateddate .property-anchor }
#### openlabel_v2:scenarioDefinition {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariodefinition .property-anchor }
#### openlabel_v2:scenarioDefinitionLanguageURI {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariodefinitionlanguageuri .property-anchor }
#### openlabel_v2:scenarioDescription {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariodescription .property-anchor }
#### openlabel_v2:scenarioName {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenarioname .property-anchor }
#### openlabel_v2:scenarioParentReference {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenarioparentreference .property-anchor }
#### openlabel_v2:scenarioUniqueReference {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariouniquereference .property-anchor }
#### openlabel_v2:scenarioVersion {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenarioversion .property-anchor }
#### openlabel_v2:scenarioVisualisationURL {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariovisualisationurl .property-anchor }
#### openlabel_v2:specialStructuresDimensionHeightRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionheightrange .property-anchor }
#### openlabel_v2:specialStructuresDimensionHeightValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionheightvalue .property-anchor }
#### openlabel_v2:specialStructuresDimensionLengthRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionlengthrange .property-anchor }
#### openlabel_v2:specialStructuresDimensionLengthValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionlengthvalue .property-anchor }
#### openlabel_v2:specialStructuresDimensionShoulderWidthRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionshoulderwidthrange .property-anchor }
#### openlabel_v2:specialStructuresDimensionShoulderWidthValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionshoulderwidthvalue .property-anchor }
#### openlabel_v2:specialStructuresDimensionWidthRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionwidthrange .property-anchor }
#### openlabel_v2:specialStructuresDimensionWidthValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionwidthvalue .property-anchor }
#### openlabel_v2:subjectVehicleSpeedRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-subjectvehiclespeedrange .property-anchor }
#### openlabel_v2:subjectVehicleSpeedValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-subjectvehiclespeedvalue .property-anchor }
#### openlabel_v2:trafficAgentDensityRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficagentdensityrange .property-anchor }
#### openlabel_v2:trafficAgentDensityValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficagentdensityvalue .property-anchor }
#### openlabel_v2:trafficAgentTypeValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficagenttypevalue .property-anchor }
#### openlabel_v2:trafficFlowRateRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficflowraterange .property-anchor }
#### openlabel_v2:trafficFlowRateValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficflowratevalue .property-anchor }
#### openlabel_v2:trafficSpecialVehicleValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficspecialvehiclevalue .property-anchor }
#### openlabel_v2:trafficVolumeRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficvolumerange .property-anchor }
#### openlabel_v2:trafficVolumeTimePeriod {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficvolumetimeperiod .property-anchor }
#### openlabel_v2:trafficVolumeValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficvolumevalue .property-anchor }
#### openlabel_v2:unitText {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-unittext .property-anchor }
#### openlabel_v2:weatherAmbientAirTemperatureRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherambientairtemperaturerange .property-anchor }
#### openlabel_v2:weatherAmbientAirTemperatureValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherambientairtemperaturevalue .property-anchor }
#### openlabel_v2:weatherRainRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherrainrange .property-anchor }
#### openlabel_v2:weatherRainValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherrainvalue .property-anchor }
#### openlabel_v2:weatherSnowRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weathersnowrange .property-anchor }
#### openlabel_v2:weatherSnowValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weathersnowvalue .property-anchor }
#### openlabel_v2:weatherWindRange {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherwindrange .property-anchor }
#### openlabel_v2:weatherWindValue {: #prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherwindvalue .property-anchor }

|Shape|Property prefix|Property|MinCount|MaxCount|Description|Datatype/NodeKind|Filename|
|---|---|---|---|---|---|---|---|
|TrafficVolumeTimePeriodShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficvolumetimeperiod"></a>trafficVolumeTimePeriod|1||||openlabel-v2-vocabulary.shacl.ttl|
|QuantitativeValueBoundsShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-minvalue"></a>minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionValueShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-horizontalcurvesvalue"></a>horizontalCurvesValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionValueShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationdimensionsvalue"></a>laneSpecificationDimensionsValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionValueShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatessizevalue"></a>particulatesSizeValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionValueShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionheightvalue"></a>specialStructuresDimensionHeightValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionValueShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionlengthvalue"></a>specialStructuresDimensionLengthValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionValueShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionwidthvalue"></a>specialStructuresDimensionWidthValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionRangeShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|PositiveDimensionRangeShape|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-maxvalue"></a>maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|NonNegativeRangeBoundsShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|NonNegativeRangeBoundsShape|openlabel_v2|maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|LaneCountRangeBoundsShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|LaneCountRangeBoundsShape|openlabel_v2|maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|TrafficVolumeRangeBoundsShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|TrafficVolumeRangeBoundsShape|openlabel_v2|maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|CloudinessRangeBoundsShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|CloudinessRangeBoundsShape|openlabel_v2|maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|SunElevationRangeBoundsShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|SunElevationRangeBoundsShape|openlabel_v2|maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|AmbientTemperatureRangeBoundsShape|openlabel_v2|minValue|||||openlabel-v2-vocabulary.shacl.ttl|
|AmbientTemperatureRangeBoundsShape|openlabel_v2|maxValue|||||openlabel-v2-vocabulary.shacl.ttl|
|Behaviour|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-behaviouractor"></a>behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|BehaviourMotion|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|BehaviourPositioning|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|BehaviourSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationHeadlightFlash|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationHorn|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationSignalEmergency|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationSignalHazard|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationSignalLeft|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationSignalRight|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationSignalSlowing|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|CommunicationWave|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|DaySunElevation|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-daysunelevationvalue"></a>daySunElevationValue|||Sun elevation in degrees (-90 to 90).|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|DaySunElevation|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-daysunelevationrange"></a>daySunElevationRange|||Sun elevation in degrees, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|DrivableAreaSpeedLimit|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-drivableareaspeedlimitvalue"></a>drivableAreaSpeedLimitValue|||Speed limit of the drivable area type in kilometres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|DrivableAreaSpeedLimit|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-drivableareaspeedlimitrange"></a>drivableAreaSpeedLimitRange|||Speed limit of the drivable area type in kilometres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|ExternalEmergencySignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|ExternalIntentSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|ExternalSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|ExternalWarningSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|HorizontalCurves|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-horizontalcurvesrange"></a>horizontalCurvesRange|||Curve radius in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|HorizontalCurves|openlabel_v2|horizontalCurvesValue|||Curve radius in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|IlluminationCloudiness|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-illuminationcloudinessrange"></a>illuminationCloudinessRange|||Cloud cover in okta, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|IlluminationCloudiness|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-illuminationcloudinessvalue"></a>illuminationCloudinessValue|||Cloud cover in okta.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|InternalEmergencySignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|InternalIntentSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|InternalSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|InternalWarningSignalling|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|LaneSpecificationDimensions|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationdimensionsrange"></a>laneSpecificationDimensionsRange|||Lane width in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|LaneSpecificationDimensions|openlabel_v2|laneSpecificationDimensionsValue|||Lane width in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|LaneSpecificationLaneCount|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationlanecountvalue"></a>laneSpecificationLaneCountValue|||Number of lanes of the tagged road or drivable area.|<http://www.w3.org/2001/XMLSchema#positiveInteger>|openlabel-v2.shacl.ttl|
|LaneSpecificationLaneCount|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationlanecountrange"></a>laneSpecificationLaneCountRange|||Number of lanes, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|LaneSpecificationSpeedLimit|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationspeedlimitrange"></a>laneSpecificationSpeedLimitRange|||Lane speed limit in kilometres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|LaneSpecificationSpeedLimit|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationspeedlimitvalue"></a>laneSpecificationSpeedLimitValue|||Lane speed limit in kilometres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|LaneSpecificationUsage|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-lanespecificationusagevalue"></a>laneSpecificationUsageValue|||Description of the lane usage.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|LongitudinalDownSlope|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinaldownslopevalue"></a>longitudinalDownSlopeValue|||Downhill gradient magnitude as a non-negative percentage.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|LongitudinalDownSlope|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinaldownsloperange"></a>longitudinalDownSlopeRange|||Downhill gradient magnitude as a non-negative percentage, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|LongitudinalUpSlope|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinalupsloperange"></a>longitudinalUpSlopeRange|||Uphill gradient magnitude as a non-negative percentage, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|LongitudinalUpSlope|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-longitudinalupslopevalue"></a>longitudinalUpSlopeValue|||Uphill gradient magnitude as a non-negative percentage.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|MotionAccelerate|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motionacceleratevalue"></a>motionAccelerateValue|||Acceleration magnitude in metres per second squared (non-negative).|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|MotionAccelerate|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionAccelerate|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motionacceleraterange"></a>motionAccelerateRange|||Acceleration magnitude in metres per second squared (non-negative), given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|MotionCutAcross|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionCutIn|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionCutOut|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionDecelerate|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondeceleratevalue"></a>motionDecelerateValue|||Deceleration (braking) magnitude in metres per second squared (non-negative; positive values represent deceleration rate).|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|MotionDecelerate|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionDecelerate|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondeceleraterange"></a>motionDecelerateRange|||Deceleration (braking) magnitude in metres per second squared (non-negative), given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|MotionDrive|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondriverange"></a>motionDriveRange|||Absolute speed of the vehicle while driving in-lane, in kilometres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|MotionDrive|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionDrive|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-motiondrivevalue"></a>motionDriveValue|||Absolute speed of the vehicle while driving in-lane, in kilometres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|MotionLaneChange|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionLaneChangeLeft|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionLaneChangeRight|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicle|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleCross|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleJog|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleJump|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleRun|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleSlide|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleTurnLeft|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleTurnRight|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleWait|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionNonVehicleWalk|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionOvertake|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionParkingManoeuvre|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionPass|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionReverse|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionStop|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnLeft|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnLeftNonSignalised|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnLeftSignalised|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnLeftUnprotected|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnRight|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnRightNonSignalised|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnRightSignalised|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnRightUnprotected|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionTurnabout|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|MotionYield|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|ParticulatesIntensity|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatesintensityrange"></a>particulatesIntensityRange|||Intensity of the particulates, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|ParticulatesIntensity|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-unittext"></a>unitText||1|Unit of measurement stated by the specifier (for example ug/m3, um, mm/h, km/h).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|ParticulatesIntensity|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatesintensityvalue"></a>particulatesIntensityValue|||Intensity of the particulates.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|ParticulatesSize|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulatessizerange"></a>particulatesSizeRange|||Size of the particulates, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|ParticulatesSize|openlabel_v2|particulatesSizeValue|||Size of the particulates.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|ParticulatesSize|openlabel_v2|unitText||1|Unit of measurement stated by the specifier (for example ug/m3, um, mm/h, km/h).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|ParticulatesWater|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulateswaterrange"></a>particulatesWaterRange|||Meteorological optical range in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|ParticulatesWater|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-particulateswatervalue"></a>particulatesWaterValue|||Meteorological optical range in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|PostmanoeuvrePositioning|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|PremanoeuvrePositioning|openlabel_v2|behaviourActor||1|Role of the actor performing the behaviour (SubjectVehicle or TrafficAgent).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|QuantitativeValue|openlabel_v2|minValue||1|Minimum value of the range.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|QuantitativeValue|openlabel_v2|unitText||1|Unit of measurement stated by the specifier (for example ug/m3, um, mm/h, km/h).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|QuantitativeValue|openlabel_v2|maxValue||1|Maximum value of the range.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|RainType|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherrainrange"></a>weatherRainRange|||Rainfall intensity in millimetres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|RainType|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherrainvalue"></a>weatherRainValue|||Rainfall intensity in millimetres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|RainTypeConvective|openlabel_v2|weatherRainValue|||Rainfall intensity in millimetres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|RainTypeConvective|openlabel_v2|weatherRainRange|||Rainfall intensity in millimetres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|RainTypeDynamic|openlabel_v2|weatherRainValue|||Rainfall intensity in millimetres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|RainTypeDynamic|openlabel_v2|weatherRainRange|||Rainfall intensity in millimetres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|RainTypeOrographic|openlabel_v2|weatherRainValue|||Rainfall intensity in millimetres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|RainTypeOrographic|openlabel_v2|weatherRainRange|||Rainfall intensity in millimetres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenarioversion"></a>scenarioVersion||1|The version number of the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-ownerurl"></a>ownerURL||1|The URL of the legal entity who owns the rights to the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-ownername"></a>ownerName|||The name of the legal entity who owns the rights to the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-licenseuri"></a>licenseURI||1|The type of license which governs usage of the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-hastag"></a>hasTag|||A tag associated with a scenario.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-owneremail"></a>ownerEmail||1|The email address of the legal entity who owns the rights to the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariocreateddate"></a>scenarioCreatedDate||1|The date that the scenario was created/published.|<http://www.w3.org/2001/XMLSchema#dateTime>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariodefinitionlanguageuri"></a>scenarioDefinitionLanguageURI||1|URI of SDL language used for the definition of the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenarioparentreference"></a>scenarioParentReference||1|Universally unique identifier (UUID) which identifies the scenario which this one has been derived from.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariouniquereference"></a>scenarioUniqueReference||1|Universally unique identifier (UUID) assigned to the scenario which allows the scenario to be identified.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariodescription"></a>scenarioDescription||1|A description of the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenarioname"></a>scenarioName||1|The name of the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariovisualisationurl"></a>scenarioVisualisationURL||1|Relative or absolute URL of a static image or animation of the scenario to allow users to easily see what the scenario represents.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|Scenario|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-scenariodefinition"></a>scenarioDefinition||1|SDL definition of the scenario.|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionHeight|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionheightrange"></a>specialStructuresDimensionHeightRange|||Special structure height in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionHeight|openlabel_v2|specialStructuresDimensionHeightValue|||Special structure height in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionLength|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionlengthrange"></a>specialStructuresDimensionLengthRange|||Special structure length in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionLength|openlabel_v2|specialStructuresDimensionLengthValue|||Special structure length in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionShoulderWidth|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionshoulderwidthrange"></a>specialStructuresDimensionShoulderWidthRange|||Special structure shoulder width in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionShoulderWidth|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionshoulderwidthvalue"></a>specialStructuresDimensionShoulderWidthValue|||Special structure shoulder width in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionWidth|openlabel_v2|specialStructuresDimensionWidthValue|||Special structure width in metres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|SpecialStructuresDimensionWidth|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-specialstructuresdimensionwidthrange"></a>specialStructuresDimensionWidthRange|||Special structure width in metres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|SubjectVehicleSpeed|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-subjectvehiclespeedvalue"></a>subjectVehicleSpeedValue|||Subject vehicle speed in kilometres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|SubjectVehicleSpeed|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-subjectvehiclespeedrange"></a>subjectVehicleSpeedRange|||Subject vehicle speed in kilometres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|TrafficAgentDensity|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficagentdensityvalue"></a>trafficAgentDensityValue|||Traffic agent density in agents per kilometre.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|TrafficAgentDensity|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficagentdensityrange"></a>trafficAgentDensityRange|||Traffic agent density in agents per kilometre, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|TrafficAgentType|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficagenttypevalue"></a>trafficAgentTypeValue|||Types of traffic agents present.||openlabel-v2.shacl.ttl|
|TrafficFlowRate|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficflowratevalue"></a>trafficFlowRateValue|||Traffic flow rate in agents per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|TrafficFlowRate|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficflowraterange"></a>trafficFlowRateRange|||Traffic flow rate in agents per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|TrafficSpecialVehicle|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficspecialvehiclevalue"></a>trafficSpecialVehicleValue|||Types of special vehicles present (Ambulance, Police, WorkVehicle, TrafficManagement, FireEngine).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|TrafficVolume|openlabel_v2|trafficVolumeTimePeriod||1|Measurement time period for the traffic volume (for example PT15M or 15 min).|<http://www.w3.org/2001/XMLSchema#string>|openlabel-v2.shacl.ttl|
|TrafficVolume|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficvolumevalue"></a>trafficVolumeValue|||Number of traffic agents passing a reference point during a specified period of time; the period must be stated via trafficVolumeTimePeriod.|<http://www.w3.org/2001/XMLSchema#nonNegativeInteger>|openlabel-v2.shacl.ttl|
|TrafficVolume|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-trafficvolumerange"></a>trafficVolumeRange|||Number of traffic agents passing a reference point during a specified period of time; the period is stated by the specifier, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|WeatherAmbientAirTemperature|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherambientairtemperaturevalue"></a>weatherAmbientAirTemperatureValue|||Ambient air temperature in degrees Celsius (above absolute zero, -273.15 deg C).|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|WeatherAmbientAirTemperature|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherambientairtemperaturerange"></a>weatherAmbientAirTemperatureRange|||Ambient air temperature in degrees Celsius, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|WeatherRain|openlabel_v2|weatherRainRange|||Rainfall intensity in millimetres per hour, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|WeatherRain|openlabel_v2|weatherRainValue|||Rainfall intensity in millimetres per hour.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|WeatherSnow|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weathersnowvalue"></a>weatherSnowValue|||Visibility in kilometres.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|WeatherSnow|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weathersnowrange"></a>weatherSnowRange|||Visibility in kilometres, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
|WeatherWind|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherwindvalue"></a>weatherWindValue|||Wind speed in metres per second.|<http://www.w3.org/2001/XMLSchema#decimal>|openlabel-v2.shacl.ttl|
|WeatherWind|openlabel_v2|<a id="prop-https---w3id-org-ascs-ev-envited-x-openlabel-v2-0-0-alpha-weatherwindrange"></a>weatherWindRange|||Wind speed in metres per second, given as a range.|<http://www.w3.org/ns/shacl#BlankNodeOrIRI>|openlabel-v2.shacl.ttl|
