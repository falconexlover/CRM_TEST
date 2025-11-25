import random
from sqlalchemy import func, case
from sqlalchemy.orm import Session, joinedload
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
        status=InteractionStatus.OPEN,
        message=data.message,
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

def list_leads_with_interactions(db: Session):
    """Возвращает лидов с вложенными обращениями для эндпоинта чтения."""
    leads = (
        db.query(Lead)
        .options(
            joinedload(Lead.interactions).joinedload(Interaction.source),
            joinedload(Lead.interactions).joinedload(Interaction.operator),
        )
        .all()
    )

    payload = []
    for lead in leads:
        interactions_payload = []
        for interaction in lead.interactions:
            interactions_payload.append(
                {
                    "id": interaction.id,
                    "source_id": interaction.source_id,
                    "source_name": interaction.source.name if interaction.source else None,
                    "operator_id": interaction.operator_id,
                    "operator_name": interaction.operator.name if interaction.operator else None,
                    "status": interaction.status.value,
                    "message": interaction.message,
                }
            )
        payload.append(
            {
                "id": lead.id,
                "external_id": lead.external_id,
                "interactions": interactions_payload,
            }
        )
    return payload

def get_distribution_summary(db: Session):
    """Простая аналитика по операторам и источникам."""
    operator_rows = (
        db.query(
            Operator.id.label("operator_id"),
            Operator.name.label("operator_name"),
            func.count(Interaction.id).label("total_interactions"),
            func.sum(case((Interaction.status == InteractionStatus.OPEN, 1), else_=0)).label(
                "open_interactions"
            ),
        )
        .outerjoin(Interaction, Interaction.operator_id == Operator.id)
        .group_by(Operator.id)
        .all()
    )

    source_rows = (
        db.query(
            Source.id.label("source_id"),
            Source.name.label("source_name"),
            func.count(Interaction.id).label("total_interactions"),
        )
        .outerjoin(Interaction, Interaction.source_id == Source.id)
        .group_by(Source.id)
        .all()
    )

    distribution_rows = (
        db.query(
            Source.id.label("source_id"),
            Source.name.label("source_name"),
            Interaction.operator_id.label("operator_id"),
            Operator.name.label("operator_name"),
            func.count(Interaction.id).label("interactions"),
        )
        .outerjoin(Interaction, Interaction.source_id == Source.id)
        .outerjoin(Operator, Interaction.operator_id == Operator.id)
        .group_by(Source.id, Source.name, Interaction.operator_id, Operator.name)
        .all()
    )

    distribution_map = {
        row.source_id: {
            "source_id": row.source_id,
            "source_name": row.source_name,
            "total_interactions": int(row.total_interactions or 0),
            "operators": [],
        }
        for row in source_rows
    }

    for row in distribution_rows:
        if row.source_id not in distribution_map:
            distribution_map[row.source_id] = {
                "source_id": row.source_id,
                "source_name": row.source_name,
                "total_interactions": 0,
                "operators": [],
            }
        if row.interactions == 0:
            # Пустой хвост от LEFT JOIN, пропускаем
            continue
        distribution_map[row.source_id]["operators"].append(
            {
                "operator_id": row.operator_id,
                "operator_name": row.operator_name,
                "interactions": int(row.interactions or 0),
            }
        )

    operator_stats = [
        {
            "operator_id": row.operator_id,
            "operator_name": row.operator_name,
            "open_interactions": int(row.open_interactions or 0),
            "total_interactions": int(row.total_interactions or 0),
        }
        for row in operator_rows
    ]

    source_stats = [
        {
            "source_id": row.source_id,
            "source_name": row.source_name,
            "total_interactions": int(row.total_interactions or 0),
        }
        for row in source_rows
    ]

    return {
        "operator_stats": operator_stats,
        "source_stats": source_stats,
        "distribution": list(distribution_map.values()),
    }