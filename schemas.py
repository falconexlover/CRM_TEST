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

    class Config:
        from_attributes = True

class InteractionStatusUpdate(BaseModel):
    status: str  # "closed"