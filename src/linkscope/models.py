from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum, auto
import math

class EntityType(StrEnum):
    DEVICE = auto()
    LINK = auto()

"""
    use of kwargs to avoid the positional errors of args.
    to avoid altering fetched measurements we will freeze the dataclass
"""
@dataclass(frozen = True)
class Measurement:
    timestamp:datetime
    entity_type: EntityType
    entity_id:str
    metric:str 
    value:float
    unit:str

    def __post_init__(self):

        """
            To check TypeErrors i have the option of using pydantic here to bypass the manual code check 
            but for now  i wont.
        """
        if not isinstance(self.entity_type,EntityType):
            raise TypeError(f"Invalid entity_type: {self.entity_type!r}")
        if not isinstance(self.entity_id,str):
            raise TypeError(f"Invalid entity_id: {self.entity_id!r}")
        if not isinstance(self.metric,str):
            raise TypeError(f"Invalid metric: {self.metric!r}")
        if not isinstance(self.unit,str):
            raise TypeError(f"Invalid Unit: {self.unit!r}")
        if isinstance(self.value, bool) or not isinstance(self.value,(int,float)):
            raise TypeError(f"Invalid value: {self.value!r}")
        object.__setattr__(self,"value", float(self.value))
        if not isinstance(self.timestamp,datetime):
            raise TypeError(f"Invalid TimeStamp: {self.timestamp!r}")
        
        #Removing white spaces from str values

        entity_id = self.entity_id.strip()
        metric = self.metric.strip()
        unit = self.unit.strip()
        """
            Value error checks.
        """   
        if not metric or not entity_id or not unit:
            raise ValueError("unit, metric and entity_id must be non-empty strings")
        if not math.isfinite(self.value):
            raise ValueError("value must be a finite number")
        if self.timestamp.utcoffset() is None:
            raise ValueError('The timestamp must be Timezone Aware')

        try:
            utc_timestamp = self.timestamp.astimezone(timezone.utc)
        except (ValueError, TypeError, OSError, OverflowError) as exc:
            raise ValueError(f"Unable to convert timestamp to UTC: {self.timestamp!r}") from exc

        object.__setattr__(self, "entity_id", entity_id)
        object.__setattr__(self, "metric", metric)
        object.__setattr__(self, "unit", unit)
        object.__setattr__(self, "value", float(self.value))
        object.__setattr__(self, "timestamp", utc_timestamp)

