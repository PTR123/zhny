"""
AI Decision API endpoints
"""
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.farm import Farm
from app.models.ai_decision import AIDecision, DecisionType, DecisionStatus
from app.models.crop import Crop
from app.models.device import Device
from app.schemas.ai_decision import (
    AIDecision as AIDecisionOut,
    AIDecisionWithDetails,
    AIDecisionListResponse,
    AIDecisionStats,
    AIDecisionGenerateRequest,
    AIDecisionGenerateResponse,
    AIDecisionExecuteRequest,
)
from app.services.rule_engine import RuleEngine

router = APIRouter(prefix="/ai-decisions", tags=["AI Decisions"])


# ==================== Helper Functions ====================

async def check_farm_access(farm_id: int, user_id: int, db: AsyncSession) -> bool:
    """Check if user has access to the farm"""
    result = await db.execute(
        select(Farm).where(Farm.id == farm_id, Farm.owner_id == user_id)
    )
    return result.scalar_one_or_none() is not None


async def get_decision_with_details(decision: AIDecision, db: AsyncSession) -> dict:
    """Get decision with related entity names"""
    result = {
        "id": decision.id,
        "farm_id": decision.farm_id,
        "crop_id": decision.crop_id,
        "device_id": decision.device_id,
        "decision_type": decision.decision_type,
        "title": decision.title,
        "description": decision.description,
        "recommendation": decision.recommendation,
        "action_params": decision.action_params,
        "confidence": decision.confidence,
        "priority": decision.priority,
        "status": decision.status,
        "input_data": decision.input_data,
        "weather_data": decision.weather_data,
        "executed_at": decision.executed_at,
        "execution_result": decision.execution_result,
        "valid_until": decision.valid_until,
        "created_at": decision.created_at,
        "updated_at": decision.updated_at,
        "farm_name": None,
        "crop_name": None,
        "device_name": None,
    }

    if decision.farm_id:
        farm = await db.get(Farm, decision.farm_id)
        result["farm_name"] = farm.name if farm else None

    if decision.crop_id:
        crop = await db.get(Crop, decision.crop_id)
        result["crop_name"] = crop.name if crop else None

    if decision.device_id:
        device = await db.get(Device, decision.device_id)
        result["device_name"] = device.name if device else None

    return result


# ==================== List & Stats ====================

@router.get("", response_model=AIDecisionListResponse)
async def get_decisions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    farm_id: Optional[int] = None,
    decision_type: Optional[DecisionType] = None,
    status: Optional[DecisionStatus] = None,
    priority: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get list of AI decisions"""
    # Get user's farms
    farm_result = await db.execute(
        select(Farm.id).where(Farm.owner_id == current_user.id)
    )
    farm_ids = [f[0] for f in farm_result.fetchall()]

    if not farm_ids:
        return AIDecisionListResponse(total=0, items=[])

    # Build query
    query = select(AIDecision).where(AIDecision.farm_id.in_(farm_ids))

    if farm_id:
        if farm_id not in farm_ids:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        query = query.where(AIDecision.farm_id == farm_id)

    if decision_type:
        query = query.where(AIDecision.decision_type == decision_type)

    if status:
        query = query.where(AIDecision.status == status)

    if priority:
        query = query.where(AIDecision.priority == priority)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(
        AIDecision.priority.desc(), AIDecision.created_at.desc()
    )
    result = await db.execute(query)
    decisions = result.scalars().all()

    # Get details
    items = []
    for decision in decisions:
        item = await get_decision_with_details(decision, db)
        items.append(AIDecisionWithDetails(**item))

    return AIDecisionListResponse(total=total or 0, items=items)


@router.get("/stats", response_model=AIDecisionStats)
async def get_decision_stats(
    farm_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI decision statistics"""
    # Get user's farms
    farm_result = await db.execute(
        select(Farm.id).where(Farm.owner_id == current_user.id)
    )
    farm_ids = [f[0] for f in farm_result.fetchall()]

    if not farm_ids:
        return AIDecisionStats(
            total=0, pending=0, executed=0, dismissed=0, expired=0,
            by_type={}, by_priority={}
        )

    # Build base query
    base_filter = AIDecision.farm_id.in_(farm_ids)
    if farm_id:
        if farm_id not in farm_ids:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        base_filter = AIDecision.farm_id == farm_id

    # Total count
    total = await db.scalar(
        select(func.count()).where(base_filter)
    )

    # Count by status
    pending = await db.scalar(
        select(func.count()).where(and_(base_filter, AIDecision.status == DecisionStatus.PENDING))
    )
    executed = await db.scalar(
        select(func.count()).where(and_(base_filter, AIDecision.status == DecisionStatus.EXECUTED))
    )
    dismissed = await db.scalar(
        select(func.count()).where(and_(base_filter, AIDecision.status == DecisionStatus.DISMISSED))
    )
    expired = await db.scalar(
        select(func.count()).where(and_(base_filter, AIDecision.status == DecisionStatus.EXPIRED))
    )

    # Count by type
    type_result = await db.execute(
        select(AIDecision.decision_type, func.count())
        .where(base_filter)
        .group_by(AIDecision.decision_type)
    )
    by_type = {str(row[0].value): row[1] for row in type_result.fetchall()}

    # Count by priority
    priority_result = await db.execute(
        select(AIDecision.priority, func.count())
        .where(base_filter)
        .group_by(AIDecision.priority)
    )
    by_priority = {f"priority_{row[0]}": row[1] for row in priority_result.fetchall()}

    return AIDecisionStats(
        total=total or 0,
        pending=pending or 0,
        executed=executed or 0,
        dismissed=dismissed or 0,
        expired=expired or 0,
        by_type=by_type,
        by_priority=by_priority
    )


@router.get("/realtime", response_model=List[AIDecisionWithDetails])
async def get_realtime_decisions(
    farm_id: Optional[int] = None,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get realtime AI decisions (most recent pending)"""
    # Get user's farms
    farm_result = await db.execute(
        select(Farm.id).where(Farm.owner_id == current_user.id)
    )
    farm_ids = [f[0] for f in farm_result.fetchall()]

    if not farm_ids:
        return []

    # Build query
    query = select(AIDecision).where(
        AIDecision.farm_id.in_(farm_ids),
        AIDecision.status == DecisionStatus.PENDING
    )

    if farm_id:
        if farm_id not in farm_ids:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        query = query.where(AIDecision.farm_id == farm_id)

    query = query.order_by(AIDecision.priority.desc(), AIDecision.created_at.desc()).limit(limit)

    result = await db.execute(query)
    decisions = result.scalars().all()

    # Get details
    items = []
    for decision in decisions:
        item = await get_decision_with_details(decision, db)
        items.append(AIDecisionWithDetails(**item))

    return items


# ==================== Detail ====================

@router.get("/{decision_id}", response_model=AIDecisionWithDetails)
async def get_decision(
    decision_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI decision by ID"""
    result = await db.execute(
        select(AIDecision).where(AIDecision.id == decision_id)
    )
    decision = result.scalar_one_or_none()

    if not decision:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision not found")

    # Check access
    if not await check_farm_access(decision.farm_id, current_user.id, db):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    item = await get_decision_with_details(decision, db)
    return AIDecisionWithDetails(**item)


# ==================== Generate ====================

@router.post("/generate", response_model=AIDecisionGenerateResponse)
async def generate_decisions(
    request: AIDecisionGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate AI decisions for farms"""
    engine = RuleEngine(db)

    # Get farms to process
    if request.farm_id:
        if not await check_farm_access(request.farm_id, current_user.id, db):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        farms_result = await db.execute(select(Farm).where(Farm.id == request.farm_id))
        farms = [farms_result.scalar_one()]
    else:
        farms_result = await db.execute(select(Farm).where(Farm.owner_id == current_user.id))
        farms = list(farms_result.scalars().all())

    if not farms:
        return AIDecisionGenerateResponse(
            generated_count=0,
            decisions=[],
            message="No farms found"
        )

    generated_decisions = []

    for farm in farms:
        # Check for recent decisions if not forcing regenerate
        if not request.force_regenerate:
            recent = await db.execute(
                select(AIDecision).where(
                    AIDecision.farm_id == farm.id,
                    AIDecision.status == DecisionStatus.PENDING,
                    AIDecision.created_at > datetime.utcnow() - timedelta(hours=6)
                ).limit(1)
            )
            if recent.scalar_one_or_none():
                continue  # Skip if recent decisions exist

        # Generate decisions
        results = await engine.generate_decisions(farm, request.decision_types)

        # Create decision records
        for result in results:
            if result.should_create:
                # Determine crop_id if applicable
                crop_id = None
                if result.decision_type in [DecisionType.FERTILIZATION, DecisionType.HARVEST, DecisionType.YIELD_PREDICTION]:
                    crops_result = await db.execute(
                        select(Crop.id).where(Crop.farm_id == farm.id).limit(1)
                    )
                    crop_row = crops_result.first()
                    crop_id = crop_row[0] if crop_row else None

                decision = await engine.create_decision_from_result(
                    farm=farm,
                    result=result,
                    crop_id=crop_id
                )
                item = await get_decision_with_details(decision, db)
                generated_decisions.append(AIDecisionWithDetails(**item))

    return AIDecisionGenerateResponse(
        generated_count=len(generated_decisions),
        decisions=generated_decisions,
        message=f"Generated {len(generated_decisions)} decisions"
    )


# ==================== Actions ====================

@router.post("/{decision_id}/execute", response_model=AIDecisionOut)
async def execute_decision(
    decision_id: int,
    request: AIDecisionExecuteRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Execute an AI decision"""
    result = await db.execute(
        select(AIDecision).where(AIDecision.id == decision_id)
    )
    decision = result.scalar_one_or_none()

    if not decision:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision not found")

    if not await check_farm_access(decision.farm_id, current_user.id, db):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    if decision.status != DecisionStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Decision already {decision.status.value}"
        )

    # Update status
    decision.status = DecisionStatus.EXECUTED
    decision.executed_at = datetime.utcnow()
    decision.execution_result = request.result_notes

    await db.commit()
    await db.refresh(decision)

    return decision


@router.post("/{decision_id}/dismiss", response_model=AIDecisionOut)
async def dismiss_decision(
    decision_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Dismiss an AI decision"""
    result = await db.execute(
        select(AIDecision).where(AIDecision.id == decision_id)
    )
    decision = result.scalar_one_or_none()

    if not decision:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision not found")

    if not await check_farm_access(decision.farm_id, current_user.id, db):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    if decision.status != DecisionStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Decision already {decision.status.value}"
        )

    decision.status = DecisionStatus.DISMISSED
    await db.commit()
    await db.refresh(decision)

    return decision


@router.delete("/{decision_id}")
async def delete_decision(
    decision_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an AI decision"""
    result = await db.execute(
        select(AIDecision).where(AIDecision.id == decision_id)
    )
    decision = result.scalar_one_or_none()

    if not decision:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision not found")

    if not await check_farm_access(decision.farm_id, current_user.id, db):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    await db.delete(decision)
    await db.commit()

    return {"message": "Decision deleted successfully"}
