from pydantic import BaseModel


class ResponseModel(BaseModel):
    code: int
    message: str
    data: dict = None
