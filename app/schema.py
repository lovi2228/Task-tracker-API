from pydantic import BaseModel,ConfigDict,Field,field_validator
from typing import Literal


class TaskBase(BaseModel):
    title: str = Field(min_length=3,max_length=20)
    description:str
    completed:bool=False
    priority:Literal["low","medium","high"] = "medium"
    
    @field_validator("title")
    @classmethod
    def validate_title(cls,value):
        if not value.strip():
            raise ValueError("Title cannot contains the Spaces only")
        return value.strip()

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id:int
    
    model_config=ConfigDict(from_attributes=True)
    
class TaskUpdate(TaskBase):
    title:str | None=Field(default=None, min_length=3, max_length=20)
    description:str | None=None
    completed:bool| None=None
    priority:Literal["low","medium","high"] | None=None


class UserCreate(BaseModel):
    username:str=Field(min_length=3,max_length=15)
    email:str
    password:str=Field(min_length=8)
    
    
class UserResponse(BaseModel):
    id:int
    username:str
    email:str
    
    model_config=ConfigDict(from_attributes=True)
    
class UserLogin(BaseModel):
    username:str
    password:str