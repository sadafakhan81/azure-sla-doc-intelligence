from pydantic import BaseModel
from typing import Optional

class CreditTier(BaseModel):
    uptime_below_percent: float
    credit_percent: float

class SlaCommitment(BaseModel):
    service_name: str
    configuration_condition: Optional[str] = None
    uptime_commitment_percent: Optional[float] = None
    credit_tiers: list[CreditTier] = []
    measurement_period: Optional[str] = None
    claim_window_days: Optional[int] = None
    exclusions: list[str] = []
    edition_date: Optional[str] = None
