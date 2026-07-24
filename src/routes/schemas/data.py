from pydantic import BaseModel
from typing import Optional

class ProcessRequest(BaseModel): # class that has the shape of the request body for processing a file
    file_id: Optional[str]= None
    chunk_size: Optional[int] = 100 # chunk size for processing the file
    overlap_size: Optional[int] = 20 #  overlap between chunks
    do_reset: Optional[int] = 0 # we put do here because there is action will be done on the file, so we need to reset the file if it is already processed