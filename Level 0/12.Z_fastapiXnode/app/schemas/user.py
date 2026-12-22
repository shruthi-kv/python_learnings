from pydantic import BaseModel, ConfigDict

class CreateUserSchema(BaseModel):
    username : str
    password: str

class ResponseSchema(BaseModel):
    id: int
    username : str

    model_config = ConfigDict(from_attributes=True)

