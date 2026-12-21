from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.schemas.ai import AIAskRequest, AIAskResponse
from app.services.ai_service import ask_store_question_service

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/ask", response_model=AIAskResponse)
def ask_store_question(
    payload: AIAskRequest,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return ask_store_question_service(db, payload)
