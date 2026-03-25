from pydantic import BaseModel, ConfigDict, EmailStr


class UserRequestAddDTO(BaseModel):
    full_name: str
    email: EmailStr
    password: str
class UserRequestLoginDTO(BaseModel):
    email: EmailStr
    password: str


class UserAddDTO(BaseModel):
    role: str
    full_name: str
    email: EmailStr
    hashed_password: str


class UserDTO(BaseModel):
    id: int
    full_name:str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)


class UserWithHashedPassword(UserDTO):
    hashed_password: str
