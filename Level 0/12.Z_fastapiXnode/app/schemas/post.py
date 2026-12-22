from pydantic import BaseModel, ConfigDict

class createPostSchema(BaseModel):
    title : str
    description : str


class createPostResponseObject(BaseModel):
    id: int
    title : str

    model_config = ConfigDict(from_attributes = True)