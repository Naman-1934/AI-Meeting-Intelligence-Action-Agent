from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[Session, Depends(get_db)],) -> User:

    credentials_exception = HTTPException(status_code = status.HTTP_401_UNAUTHORISED, detail = "could not validate credentails.", headers = {"WWW-Authenticate": "Bearer"})

    try:
        payload=decode_access_token(token)
    except InvalidTokenError as exc:
        raise credentials_exception from exc

    subject = payload.get("sub")
    if not isinstance(subject, str):
        raise credentials_exception

    try: 
        user_id = UUID(subject)
    except ValueError as exc:
        raise credentials_exception from exc

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise credentials_exception

    return user