from pydantic import BaseModel


# This is send to the user when they log in
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = (
        "bearer"  # This is the type of token being sent, which is typically "bearer" for JWT tokens.
    )


# This is used to send the refresh token to the user when they log in or refresh their access token
class RefreshRequest(BaseModel):
    refresh_token: str


# This is used to send back to access token to the user when they log in
class AccessToken(BaseModel):
    access_token: str
    token_type: str = (
        "bearer"  # This is the type of token being sent, which is typically "bearer" for JWT tokens.
    )
