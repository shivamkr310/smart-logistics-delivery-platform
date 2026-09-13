from dataclasses import dataclass
from enum import Enum
from typing import Iterator

class DeliveryStatus(str,Enum):
    CREATED="CREATED"; ASSIGNED="ASSIGNED"; PICKED_UP="PICKED_UP"
    IN_TRANSIT="IN_TRANSIT"; OUT_FOR_DELIVERY="OUT_FOR_DELIVERY"
    DELIVERED="DELIVERED"; CANCELLED="CANCELLED"

class LogisticsError(Exception): pass
class InvalidStatusTransition(LogisticsError): pass
class PartnerUnavailable(LogisticsError): pass

@dataclass(frozen=True)
class ETAInput:
    weight_kg: float
    priority: int

@dataclass(frozen=True)
class ETAResult:
    minutes: int
    reason: str

def calculate_eta(data: ETAInput) -> ETAResult:
    if data.weight_kg <= 0: raise ValueError("Weight must be positive")
    base=30+int(data.weight_kg*2)
    bonus={1:0,2:5,3:10}.get(data.priority,0)
    return ETAResult(max(10,base-bonus), "weight + priority heuristic")

TRANSITIONS={
    "CREATED":{"ASSIGNED","CANCELLED"},"ASSIGNED":{"PICKED_UP","CANCELLED"},
    "PICKED_UP":{"IN_TRANSIT","CANCELLED"},"IN_TRANSIT":{"OUT_FOR_DELIVERY","CANCELLED"},
    "OUT_FOR_DELIVERY":{"DELIVERED","CANCELLED"},"DELIVERED":set(),"CANCELLED":set()
}
def validate_transition(old:str,new:str)->None:
    if new not in TRANSITIONS.get(old,set()):
        raise InvalidStatusTransition(f"Cannot change {old} -> {new}")

def chunked(items:list,size:int)->Iterator[list]:
    for i in range(0,len(items),size): yield items[i:i+size]
