from pydantic import BaseModel, ConfigDict


class CreateUserSchema(BaseModel):
    name : str
    email:str

class UserResponseSchema(BaseModel):
    name : str

    model_config = ConfigDict(from_attributes = True)