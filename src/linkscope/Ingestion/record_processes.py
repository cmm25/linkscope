from dataclasses import dataclass
from ..models import Measurement, EntityType
from datetime import datetime


def convert_record(record:dict[str,str])-> Measurement:
            timestamp = datetime.fromisoformat(record["timestamp"])
            entity_type = EntityType[record["entity_type"]]
            value= float(record["value"])
            entity_id = record["entity_id"]
            metric:str = record["metric"]
            unit:str = record["unit"]

            return Measurement(
                        timestamp=timestamp,
                        entity_id=entity_id,
                        entity_type=entity_type,
                        metric=metric,
                        value=value,
                        unit=unit,
                    )

@dataclass(frozen=True)
class IngestionIssue:
    record_number: int
    message: str

def process_records(records:list[dict[str,str]]) ->tuple[list[Measurement], list[IngestionIssue]]:
    measurements: list[Measurement] = []
    issues: list[IngestionIssue] = []
    for record_number, record in enumerate( records, start =1):
        try:
            measurements.append(convert_record(record))
        except (ValueError, TypeError, KeyError) as e:
            issues.append(
                IngestionIssue(record_number=record_number, message=str(e))
            )
    return (measurements, issues)