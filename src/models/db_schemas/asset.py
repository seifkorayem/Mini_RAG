from pydantic import BaseModel,Field, validator
from typing import Optional
from bson.objectid import ObjectId
from datetime import datetime
from typing import Any

class Asset(BaseModel):
    id:Optional[ObjectId]=Field(None, alias="_id")
    asset_project_id:ObjectId
    asset_type:str=Field(...,min_length=1) # .., means its mandatory
    asset_name:str=Field(...,min_length=1) # id after uploading
    asset_size: int | None = Field(default=None, ge=0) # without ... so its optional and ge means ge
    asset_config: dict[str, Any] | None = None # for any further info
    asset_pushed_at: datetime=Field(default=datetime.utcnow) # datetime module that returns the current date and time in UTC (Coordinated Universal Time).

    class Config:
        arbitrary_types_allowed=True

    @classmethod # @ is a decorator makes the function after static which means it doesnot need object to be defined to call this function
    def get_indexes(cls): # i cannot understand this part i need internet
        return[
            {
                "key":[
                    ("asset_project_id",1)# this is the key to search by # 1 is ascending order for the ids
                ],
                "name":"asset_project_id_index_1", # this is only the name of the key
                "unique":False

            },
            {
                "key":[
                    ("asset_project_id",1),# 1 is ascending order for the ids
                    ("asset_name",1)
                ],
                "name":"asset_project_id_name_index_1",
                "unique":True # it is unique because file id and file name can not be repeated

            }
        ]