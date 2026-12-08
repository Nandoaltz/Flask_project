from pydantic import BaseModel, EmailStr

class Update_User(BaseModel):
    nome: str
    email: EmailStr