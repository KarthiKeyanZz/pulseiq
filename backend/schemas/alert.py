from pydantic import BaseModel, ConfigDict
from uuid import UUID
from typing import Optional

class AlertRuleCreate(BaseModel):
    name: str
    metric_tracked: str
    operator: str
    threshold: float
    is_active: Optional[bool] = True

class AlertRuleResponse(AlertRuleCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
