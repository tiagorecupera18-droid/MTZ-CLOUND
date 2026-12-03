
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from database import get_db
from models import User, Organization, Membership
from security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

router = APIRouter(prefix="/auth", tags=["Autenticação"])
bearer = HTTPBearer(auto_error=False)


class RegisterData(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    organization_name: str = Field(min_length=2, max_length=150)


class LoginData(BaseModel):
    email: EmailStr
    password: str


def current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db)
):
    if not credentials:
        raise HTTPException(status_code=401, detail="Token não informado")

    user_id = decode_access_token(credentials.credentials)

    if not user_id:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Usuário não encontrado ou inativo")

    return user


@router.post("/register")
def register(data: RegisterData, db: Session = Depends(get_db)):
    email = data.email.lower()

    existing = db.query(User).filter(User.email == email).first()

    if existing:
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado")

    user = User(
        name=data.name,
        email=email,
        password_hash=hash_password(data.password)
    )

    db.add(user)
    db.flush()

    organization = Organization(name=data.organization_name)
    db.add(organization)
    db.flush()

    membership = Membership(
        user_id=user.id,
        organization_id=organization.id,
        role="owner"
    )

    db.add(membership)
    db.commit()
    db.refresh(user)
    db.refresh(organization)

    token = create_access_token(user.id)

    return {
        "message": "Conta criada com sucesso",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        },
        "organizations": [{
            "id": organization.id,
            "name": organization.name,
            "role": "owner"
        }]
    }


@router.post("/login")
def login(data: LoginData, db: Session = Depends(get_db)):
    email = data.email.lower()
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Conta desativada")

    memberships = (
        db.query(Membership, Organization)
        .join(Organization, Membership.organization_id == Organization.id)
        .filter(Membership.user_id == user.id)
        .all()
    )

    token = create_access_token(user.id)

    return {
        "message": "Login realizado com sucesso",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        },
        "organizations": [
            {
                "id": org.id,
                "name": org.name,
                "role": membership.role
            }
            for membership, org in memberships
        ]
    }


@router.get("/me")
def me(user: User = Depends(current_user)):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email
    }
