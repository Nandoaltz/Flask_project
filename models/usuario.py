from pydantic import BaseModel, EmailStr
from bson import ObjectId

class Usuario(BaseModel):
    nome: str
    email: EmailStr
    senha: str
