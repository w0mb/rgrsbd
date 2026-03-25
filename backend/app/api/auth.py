from fastapi import APIRouter, Response

from app.api.dependencies import UserIdDep, DBDep
from app.schemas.users import UserRequestAddDTO, UserRequestLoginDTO
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["Авторизация и аутентификация"])


@router.post("/register")
async def register_user(
    data: UserRequestAddDTO,
    response: Response,
    db: DBDep,
):
    await AuthService(db).register_user(data)
    access_token = await AuthService(db).login_user(data)
    response.set_cookie("access_token", access_token)
    return {"access_token": access_token}


@router.post("/login")
async def login_user(
    data: UserRequestLoginDTO,
    response: Response,
    db: DBDep,
):
    access_token = await AuthService(db).login_user(data)

    response.set_cookie("access_token", access_token)
    return {"access_token": access_token}


@router.get("/me", summary="🧑‍💻 Мой профиль")
async def get_me(
    user_id: UserIdDep,
    db: DBDep,
):
    return await AuthService(db).get_one_or_none_user(user_id)


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    return {"status": "OK"}
