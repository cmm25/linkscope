# DATA MODELLING

This markdown seeks to explain the nature of data the first version of the app will handle.
This is relation to what entities are being targeted, the specific metrics for this peoject version, what observations will be recorded , data samples, the given statistics sought to be extracted from the data, alerts from defined boundaries and incident boundaries.

## TERMS.

|**Term**|**Meaning**|
|:-----:|:------:|
|Entity| The thing being assesed that has its own unique identity|
|Metric| The specific quantity being measured|
|Observation| A specific value of one metric from one entity at a given time|
|Sample| A select group of observations used for analysis|
|Alert| A record that a set rule was met, surpassed, achieved or violated|
|Incident| A group of related alerts under this projects correlation rule|

### OBSERVATION FIELDS AND RECORDS.

Under Observation, this project version is concerned with the following:

|**Field**|**Internal type**|**Need**|
|:-------:|:------:| :----------:|
|Timestamp| datetime |Provide occurence context to an event.|
|Entity_type| EntityType | Identifies occurence origin.|
|Entity_id | str |The occurence origin unique identifier.|
|Metric | str | Identity of what is being measured.|
|Value | float | Numeric measurement.|
|Unit | str | Numeric measurement unit of measurement.|

This version of the project currently seeks to handle numeric telemetry due to the nature of the analysis engine being developed.

> **Note:** Always store timestamps in UTC.
>
> **Note:** Machine metrics are an open-ended set that keeps growing, so don't model them as enums. Store them as data instead.

Record type examples are as below:
```text
timestamp,entity_id,entity_type,metric,value,unit
2026-12-15T10:00:00Z,edge-01,link,latency,20.0,ms
2026-12-15T10:00:00Z,router-a,device,cpu_usage,35.0,percent
2026-12-15T10:01:00Z,edge-01,link,latency,25.0,ms
```