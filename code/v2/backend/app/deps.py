from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import repositories as repo
from app.database import get_db
from app.models import User
from app.security import decode_token

_bearer = HTTPBearer(auto_error=False)


def current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    uid = decode_token(creds.credentials) if creds else None
    user = repo.get_user(db, uid) if uid else None
    if not user:
        raise HTTPException(status_code=401, detail="Please sign in to continue")
    return user
