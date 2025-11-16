from fastapi import Depends, Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from models.user import User
from db import get_db
from clerk_backend_api import Clerk
from clerk_backend_api.security import AuthenticateRequestOptions

security = HTTPBearer()


clerk = Clerk(bearer_auth="sk_test_97L6DnZZIelE4h0iBza0f7aeOSJPg18Eje8QWmyPrc")


async def get_current_clerk_user(
    request: Request, db: Session = Depends(get_db),
    token: HTTPAuthorizationCredentials = Depends(security),
):

    # try:
    #     # Use SDK’s authenticate_request
    #     state = clerk.authenticate_request(
    #         request,
    #         AuthenticateRequestOptions(
    #             authorized_parties=["http://localhost:3000"],
    #         ),
    #     )
    #     if not state.is_signed_in:
    #         raise Exception("Not signed in")
    # except Exception:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Invalid or jj unauthenticated Clerk session",
    #     )

    # print("Request Headers:", request.headers)

    state = clerk.authenticate_request(
            request,
            AuthenticateRequestOptions(
                secret_key='sk_test_97L6DnZZIelE4h0iBza0f7aeOSJPg18Eje8QWmyPrc',
            ),
        )

    # Check if authentication was successful
    if not state.is_signed_in or state.payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated or invalid Clerk session",
        )

    clerk_user_id = state.payload.get('sub')
    if clerk_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Clerk session: missing user ID",
        )
    # Sync with your database
    user = db.query(User).filter(User.clerk_id == clerk_user_id).first()
    if user is None:
        # Fetch full user from Clerk AaPI
        clerk_user = clerk.users.get(user_id=clerk_user_id)
        user = User(
            clerk_id=clerk_user_id,
            email=clerk_user.email_addresses[0].email_address,
            username=clerk_user.username or clerk_user.first_name,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def sync_clerk_user(
    session_data,
    db: Session = Depends(get_db),
) -> User:
    clerk_id = session_data.user_id
    user = db.exec(select(User).where(User.clerk_id == clerk_id)).first()

    if user:
        return user

    clerk_user = clerk.users.get_user(clerk_id)

    new_user = User(
        clerk_id=clerk_id,
        email=clerk_user.email_addresses[0].email_address,
        username=clerk_user.username or clerk_user.first_name,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
