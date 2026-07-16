from fastapi import FastAPI, APIRouter, Depends, UploadFile, File, status
from fastapi.responses import JSONResponse
import os
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController, ProcessController
from models import ResponseSignal
import aiofiles
import logging
from .schemas.data import ProcessRequest

logger= logging.getLogger('uvicorn.error') # create a logger object to log error messages in the server logs(uvicorn.error is the default logger name used by FastAPI)


data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile, 
                      app_settings: Settings = Depends(get_settings)):
    # validate the file properties
    data_controller = DataController()
    is_valid, result_signal = data_controller.validate_uploaded_file(file=file)
    
    if not is_valid: # if the file is not valid, return an error response of http status code 400 with the result signal as the message
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": result_signal}
        )
    
    project_dir_path = ProjectController().get_project_path(project_id=project_id)
    file_path, file_id = data_controller.generate_unique_filepath(
        orig_file_name=file.filename, 
        project_id=project_id
        ) # generate a unique file name for the uploaded file and get the full path to save the file in the project directory
    
    try:
        async with aiofiles.open(file_path, 'wb') as f: # open the file in write binary mode to save the uploaded file to the project directory as a binary file in chunks of size FILE_DEFAULT_CHUNK_SIZE
            while chunk :=await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE): # read the file in chunks of size FILE_DEFAULT_CHUNK_SIZE
                await f.write(chunk) # write the chunk to the file

    except Exception as e:
        logger.error(f"Error occurred while saving the file: {e}") # log the error message in the server logs 
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": ResponseSignal.FILE_UPLOAD_FAILED.value}
        )

    return JSONResponse(
            content={
                "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value, 
                "file_path": file_path,
                "file_id": file_id}
        )

@data_router.post("/process/{project_id}")
async def process_endpoint(project_id: str, process_request: ProcessRequest):
    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size

    process_controller = ProcessController(project_id=project_id)

    file_content = process_controller.get_file_content(file_id=file_id)
    
    file_chunks = process_controller.process_file_content(
        file_content=file_content,
        file_id=file_id,
        chunk_size=chunk_size,
        overlap_size=overlap_size
    )

    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": ResponseSignal.PROCESSING_FAILED.value
            }
        )
    for i, chunk in enumerate(file_chunks):
        print(f"Chunk {i}")
        print(f"Length: {len(chunk.page_content)}")
        print(repr(chunk.page_content))
        print("-" * 50)

    return file_chunks