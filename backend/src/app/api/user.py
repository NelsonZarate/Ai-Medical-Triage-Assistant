from fastapi import APIRouter, HTTPException,Depends
from app.utils.auth import create_access_token
from app.agents.crew import run_safety_check, run_nurse_triage, run_doctor_diagnosis
from app.database.database_engine import get_db
from sqlalchemy.orm import Session
from app.models.user import UserCreate, UserLogin
from app.services.authService import AuthService




router = APIRouter(prefix="/auth", tags=["users"])

@router.post("/register")
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        auth_service = AuthService()
        existing_user = auth_service.check_user_exists(user_data.email, db)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email já registrado")
        
        user_id = auth_service.create_user(user_data, db)
        return {"status": "success", "user_id": user_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@router.post("/login")
async def login_user(login_data: UserLogin, db: Session = Depends(get_db)):
    try:
        auth_service = AuthService()
        user = auth_service.login_user(login_data.email, login_data.password, db)
        if not user:
            raise HTTPException(status_code=401, detail="Credenciais inválidas")

        access_token = create_access_token({"sub": user.email})
        return {"status": "success", "user_id": user.id, "access_token": access_token}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
