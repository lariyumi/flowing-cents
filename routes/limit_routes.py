from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dependencies import db_session, validate_token
from schemas import LimitSchema
from models import User, Limit

limit_router = APIRouter(prefix="/limit", tags=["limit"], dependencies=[Depends(validate_token)])

@limit_router.get("/")
async def list_limits(session: Session = Depends(db_session), user: User = Depends(validate_token)):
    limits = session.query(Limit).filter(user.id == Limit.user).all()

    return {
        "limits": limits
    }

@limit_router.get("/{limit_id}")
async def get_limit(limit_id: int, session: Session = Depends(db_session), user: User = Depends(validate_token)):
    limit = session.query(Limit).filter(user.id == Limit.user).filter(limit_id == Limit.id).first()

    if not limit:
        raise HTTPException(status_code=400, detail="Requested limit doesn't exist")
    elif user.id != limit.user:
        raise HTTPException(status_code=403, detail="You don't have permission to view another user's limit")
    else:
        return {
            "start": limit.start,
            "finish": limit.finish,
            "value": limit.value,
            "alert": limit.alert,
            "user": limit.user
        }

@limit_router.post("/add-limit")
async def add_limit(limit_schema: LimitSchema, session: Session = Depends(db_session), user: User = Depends(validate_token)):
    if limit_schema.user != user.id:
        raise HTTPException(status_code=403, detail="User linked to the account doesn't match authenticated user")

    new_limit = Limit(limit_schema.start, limit_schema.finish, limit_schema.value, limit_schema.alert, limit_schema.user)

    session.add(new_limit)
    session.commit()

    return {
        "message": "Limit successfully added"
    }

@limit_router.put("/edit/{limit_id}")
async def edit_limit(limit_id: int, limit_schema: LimitSchema, session: Session = Depends(db_session), user: User = Depends(validate_token)):
    limit = session.query(Limit).filter(user.id == Limit.user).filter(limit_id == Limit.id).first()
    
    if not limit:
        raise HTTPException(status_code=400, detail="Requested limit doesn't exist")
    elif user.id != limit.user:
        raise HTTPException(status_code=403, detail="You don't have permission to view another user's limit")
    else:
        limit.start = limit_schema.start
        limit.finish = limit_schema.finish
        limit.value = limit_schema.value
        limit.alert = limit_schema.alert

        session.commit()

        return {
            "message": "Limit successfully edited"
        }

@limit_router.delete("/delete/{limit_id}")
async def delete_limit(limit_id: int, session: Session = Depends(db_session), user: User = Depends(validate_token)):
    limit = session.query(Limit).filter(user.id == Limit.user).filter(limit_id == Limit.id).first()

    if not limit:
        raise HTTPException(status_code=400, detail="Requested limit doesn't exist")
    elif user.id != limit.user:
        raise HTTPException(status_code=403, detail="You don't have permission to view another user's limit")
    else:
        session.delete(limit)
        session.commit()

        return {
            "message": "Limit successfully deleted"
        }