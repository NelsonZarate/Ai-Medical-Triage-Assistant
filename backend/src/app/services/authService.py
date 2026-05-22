from sqlalchemy.orm import Session
from app.database.db_models import UserTable
from app.database.database_engine import get_db
from fastapi import Depends
from app.utils.validation import hash_password, verify_password
from app.models.user import UserCreate
from app.utils.auth import create_access_token

class AuthService:

    def check_user_exists(self, email: str, db: Session = Depends(get_db)):
        return db.query(UserTable).filter(
            UserTable.email == email
        ).first()

    def create_user(self, user_data: UserCreate, db: Session = Depends(get_db)):

        user = UserTable(
            name=user_data.name,
            email=user_data.email,
            password_hash=hash_password(user_data.password)
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user.id
        
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return verify_password(plain_password, hashed_password)

    def login_user(self, email: str, password: str, db: Session = Depends(get_db)):
        user = self.check_user_exists(email, db)
        if not user:
            return None
        
        if not self.verify_password(password, user.password_hash):
            return None
        
        return user