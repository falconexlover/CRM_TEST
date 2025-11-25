from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Enum as SqEnum, Text
from sqlalchemy.orm import relationship
import enum
from database import Base

class InteractionStatus(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"

class Operator(Base):
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    is_active = Column(Boolean, default=True)
    load_limit = Column(Integer, default=10)

    configs = relationship("SourceOperatorConfig", back_populates="operator")
    interactions = relationship("Interaction", back_populates="operator")

class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)

    configs = relationship("SourceOperatorConfig", back_populates="source")

class SourceOperatorConfig(Base):
    """Связь М-ко-М: какой оператор работает с каким источником и с каким весом"""
    __tablename__ = "source_operator_configs"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"))
    operator_id = Column(Integer, ForeignKey("operators.id"))
    weight = Column(Integer, default=1)

    source = relationship("Source", back_populates="configs")
    operator = relationship("Operator", back_populates="configs")

class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    # Уникальный идентификатор (например, телефон или ID telegram)
    external_id = Column(String, unique=True, index=True)

    interactions = relationship("Interaction", back_populates="lead")

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    source_id = Column(Integer, ForeignKey("sources.id"))
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True)
    status = Column(SqEnum(InteractionStatus), default=InteractionStatus.OPEN)
    message = Column(Text, nullable=True)

    lead = relationship("Lead", back_populates="interactions")
    source = relationship("Source")
    operator = relationship("Operator", back_populates="interactions")