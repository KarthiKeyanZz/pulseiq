from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from db.session import get_db
from models.alert import AlertRule
from schemas.alert import AlertRuleCreate, AlertRuleResponse

router = APIRouter()

@router.post("/", response_model=AlertRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_alert_rule(rule_in: AlertRuleCreate, db: AsyncSession = Depends(get_db)):
    db_rule = AlertRule(**rule_in.model_dump())
    db.add(db_rule)
    await db.commit()
    await db.refresh(db_rule)
    return db_rule

@router.get("/", response_model=List[AlertRuleResponse])
async def get_alert_rules(db: AsyncSession = Depends(get_db)):
    stmt = select(AlertRule).where(AlertRule.is_active == True)
    result = await db.execute(stmt)
    return result.scalars().all()
