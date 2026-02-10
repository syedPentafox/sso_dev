from pydantic import BaseModel, EmailStr, Field

class UserSignUp(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role_code: str = Field(..., min_length=1)
    mobile: str | None = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)
    lon_lat: str = Field(..., min_length=1)

class Token(BaseModel):
    access_token: str
    token_type: str
    user: "UserResponse"

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    mobile: str | None
    role_code: str
    is_active: bool

    class Config:
        from_attributes = True

# Update forward references
Token.model_rebuild()
