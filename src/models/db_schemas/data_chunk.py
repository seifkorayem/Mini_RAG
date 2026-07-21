from pydantic import BaseModel,Field, validator
from typing import Optional
from bson.objectid import ObjectId

class DataChunk(BaseModel):
    id:Optional[ObjectId]=Field(None, alias="_id") #pydantic deals with any variable starts with _ as private so it cannot be exposed
    chunk_text:str=Field(...,min_length=1)
    chunk_metadata:dict
    chunk_order:int=Field(...,greaterthan=0)
    chunk_project_id:ObjectId

    class Config:
        arbitrary_types_allowed=True

    @classmethod 
    def get_indexes(cls): # i cannot understand this part i need internet
        return[
            {
                "key":[
                    ("chunk_project_id",1)
                ],
                "name":"chunk_project_id_index_1",
                "unique":False

            }
        ]