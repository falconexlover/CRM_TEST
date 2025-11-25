from pydantic import BaseModel
from typing import Optional, List

# --- Оператор ---
class OperatorCreate(BaseModel):
    name: str
    load_limit: int = 10
    is_active: bool = True

class OperatorResponse(OperatorCreate):
    id: int
    current_load: int = 0  # Поле, которое мы будем вычислять вручную

    class Config:
        from_attributes = True  # Для совместимости с ORM объектами

class OperatorUpdate(BaseModel):
    load_limit: Optional[int] = None
    is_active: Optional[bool] = None

# --- Источник ---
class SourceCreate(BaseModel):
    name: str

class SourceResponse(BaseModel):
    id: int
    name: str
    class Config:
        from_attributes = True

# --- Конфигурация весов ---
class SourceConfigCreate(BaseModel):
    operator_id: int
    weight: int

# --- Обращение ---
class InteractionCreate(BaseModel):
    source_id: int
    lead_external_id: str
    message: Optional[str] = None

class InteractionResponse(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    status: str
    message: Optional[str] = None

    class Config:
        from_attributes = True

class InteractionStatusUpdate(BaseModel):
    status: str  # "closed"

# --- Лиды и аналитика ---
class LeadInteraction(BaseModel):
    id: int
    source_id: int
    source_name: Optional[str]
    operator_id: Optional[int]
    operator_name: Optional[str]
    status: str
    message: Optional[str] = None

class LeadResponse(BaseModel):
    id: int
    external_id: str
    interactions: List[LeadInteraction]

class OperatorStats(BaseModel):
    operator_id: int
    operator_name: str
    open_interactions: int
    total_interactions: int

class SourceStats(BaseModel):
    source_id: int
    source_name: str
    total_interactions: int

class SourceOperatorStats(BaseModel):
    operator_id: Optional[int]
    operator_name: Optional[str]
    interactions: int

class SourceDistribution(BaseModel):
    source_id: int
    source_name: str
    total_interactions: int
    operators: List[SourceOperatorStats]

class AnalyticsSummary(BaseModel):
    operator_stats: List[OperatorStats]
    source_stats: List[SourceStats]
    distribution: List[SourceDistribution]