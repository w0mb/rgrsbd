from app.repositories.mappers.base import DataMapper
from app.models.publication import PublicationOrm
from app.models.users import User
from app.schemas.publication import PublicationListItem
from app.schemas.users import UserDTO, UserWithHashedPassword

class Publication(DataMapper):
    db_model = PublicationOrm
    # Для списка витрины нужны поля вида/рейтинга и имена категории/редактора.
    schema = PublicationListItem


class UserMapper(DataMapper):
    db_model = User
    schema = UserDTO


class UserWithPasswordMapper(DataMapper):
    db_model = User
    schema = UserWithHashedPassword