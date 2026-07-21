from pydantic import BaseModel,Field, validator
from typing import Optional
from bson.objectid import ObjectId

class Project(BaseModel):
    id:Optional[ObjectId]=Field(None, alias="_id") #pydantic deals with any variable starts with _ as private so it cannot be exposed
    project_id:str=Field(...,min_length=1)

    @validator('project_id')
    def validate_project_id(cls, value):
        if not value.isalnum():
            raise ValueError('project_id must be alphanumeric')
        
        return value
    
    class Config:
        arbitrary_types_allowed=True

    @classmethod # @ is a decorator makes the function after static which means it doesnot need object to be defined to call this function
    def get_indexes(cls): # i cannot understand this part i need internet
        return[
            {
                "key":[
                    ("project_id",1)# 1 is ascending order for the ids
                ],
                "name":"project_id_index_1",
                "unique":True

            }
        ]