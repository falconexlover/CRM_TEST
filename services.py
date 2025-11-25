import random
from sqlalchemy.orm import Session
from models import Operator, Source, SourceOperatorConfig, Lead, Interaction, InteractionStatus
import schemas

def create_operator(db: Session, op: schemas.OperatorCreate):
    db_op = Operator(name=op.name, load_limit=op.load_limit, is_active=op.is_active)
    db.add(db_op)
    db.commit()
    db.refresh(db_op)
    return db_op

def get_operator_current_load(db: Session, operator_id: int) -> int:
    """Считаем количество активных обращений у оператора"""
    return db.query(Interaction).filter(
        Interaction.operator_id == operator_id,
        Interaction.status == InteractionStatus.OPEN
    ).count()

def assign_operator_to_source(db: Session, source_id: int, config: schemas.SourceConfigCreate):
    """Создает или обновляет связь источника и оператора с весом"""
    link = db.query(SourceOperatorConfig).filter(
        SourceOperatorConfig.source_id == source_id,
        SourceOperatorConfig.operator_id == config.operator_id
    ).first()

    if link:
        link.weight = config.weight
    else:
        link = SourceOperatorConfig(
            source_id=source_id, 
            operator_id=config.operator_id, 
            weight=config.weight
        )
        db.add(link)
    db.commit()
    return link

def _select_weighted_operator(db: Session, source_id: int) -> Operator | None:
    """
    Внутренняя логика выбора:
    1. Берем конфиги для источника.
    2. Фильтруем активных и не перегруженных.
    3. Случайный выбор с учетом веса.
    """
    configs = db.query(SourceOperatorConfig).filter(SourceOperatorConfig.source_id == source_id).all()
    
    candidates = []
    weights = []

    for conf in configs:
        operator = conf.operator
        if not operator.is_active:
            continue
        
        load = get_operator_current_load(db, operator.id)
        if load < operator.load_limit:
            candidates.append(operator)
            weights.append(conf.weight)
    
    if not candidates:
        return None
    
    # random.choices возвращает список, берем [0]
    return random.choices(candidates, weights=weights, k=1)[0]

def process_interaction(db: Session, data: schemas.InteractionCreate) -> Interaction:
    """Главный метод обработки входящего лида"""

    # 1. Найти или создать лида
    lead = db.query(Lead).filter(Lead.external_id == data.lead_external_id).first()
    if not lead:
        lead = Lead(external_id=data.lead_external_id)
        db.add(lead)
        db.commit()
        db.refresh(lead)

    # 2. Выбрать оператора
    operator = _select_weighted_operator(db, data.source_id)

    # 3. Создать обращение
    interaction = Interaction(
        lead_id=lead.id,
        source_id=data.source_id,
        operator_id=operator.id if operator else None,
        status=InteractionStatus.OPEN
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    return interaction

def update_operator(db: Session, operator_id: int, data: schemas.OperatorUpdate):
    op = db.query(Operator).filter(Operator.id == operator_id).first()
    if not op:
        return None

    if data.load_limit is not None:
        op.load_limit = data.load_limit
    if data.is_active is not None:
        op.is_active = data.is_active

    db.commit()
    db.refresh(op)
    return op

def close_interaction(db: Session, interaction_id: int):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return None

    interaction.status = InteractionStatus.CLOSED
    db.commit()
    db.refresh(interaction)
    return interaction