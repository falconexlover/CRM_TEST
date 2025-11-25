from typing import List
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

# Импортируем наши модули
import models
import schemas
import services
from database import engine, get_db, ensure_sqlite_schema

# Создаем таблицы в БД при запуске
models.Base.metadata.create_all(bind=engine)
ensure_sqlite_schema(engine)

app = FastAPI(title="Mini-CRM Lead Distributor")

# --- Операторы ---

@app.post("/operators/", response_model=schemas.OperatorResponse)
def create_operator(op: schemas.OperatorCreate, db: Session = Depends(get_db)):
    return services.create_operator(db, op)

@app.get("/operators/", response_model=List[schemas.OperatorResponse])
def read_operators(db: Session = Depends(get_db)):
    operators = db.query(models.Operator).all()
    # Обогащаем данными о нагрузке для отображения
    for op in operators:
        op.current_load = services.get_operator_current_load(db, op.id)
    return operators

@app.patch("/operators/{operator_id}", response_model=schemas.OperatorResponse)
def update_operator(operator_id: int, op_data: schemas.OperatorUpdate, db: Session = Depends(get_db)):
    op = services.update_operator(db, operator_id, op_data)
    if not op:
        raise HTTPException(status_code=404, detail="Operator not found")
    # Нужно вручную подтянуть нагрузку для ответа, так как это вычисляемое поле
    op.current_load = services.get_operator_current_load(db, op.id)
    return op

# --- Источники ---

@app.post("/sources/", response_model=schemas.SourceResponse)
def create_source(source: schemas.SourceCreate, db: Session = Depends(get_db)):
    db_source = models.Source(name=source.name)
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source

@app.get("/sources/", response_model=List[schemas.SourceResponse])
def list_sources(db: Session = Depends(get_db)):
    return db.query(models.Source).all()

@app.post("/sources/{source_id}/config/")
def configure_source(source_id: int, config: schemas.SourceConfigCreate, db: Session = Depends(get_db)):
    # Простейшая валидация существования
    source = db.query(models.Source).filter(models.Source.id == source_id).first()
    operator = db.query(models.Operator).filter(models.Operator.id == config.operator_id).first()
    
    if not source or not operator:
        raise HTTPException(status_code=404, detail="Source or Operator not found")
        
    services.assign_operator_to_source(db, source_id, config)
    return {"status": "ok", "detail": "Config updated"}

# --- Обращения (Главная функция) ---

@app.post("/interactions/", response_model=schemas.InteractionResponse)
def register_interaction(interaction_in: schemas.InteractionCreate, db: Session = Depends(get_db)):
    # Проверка источника
    source = db.query(models.Source).filter(models.Source.id == interaction_in.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    # Вся логика внутри сервиса
    return services.process_interaction(db, interaction_in)

@app.get("/interactions/", response_model=List[schemas.InteractionResponse])
def list_interactions(db: Session = Depends(get_db)):
    return db.query(models.Interaction).all()

@app.post("/interactions/{interaction_id}/close", response_model=schemas.InteractionResponse)
def close_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = services.close_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction

# --- Состояние и аналитика ---
@app.get("/leads/", response_model=List[schemas.LeadResponse])
def list_leads(db: Session = Depends(get_db)):
    return services.list_leads_with_interactions(db)

@app.get("/analytics/distribution", response_model=schemas.AnalyticsSummary)
def analytics_distribution(db: Session = Depends(get_db)):
    return services.get_distribution_summary(db)