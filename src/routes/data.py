# ids in mognodb should be Object Id but in json str
from fastapi import FastAPI, APIRouter, Depends, UploadFile, File, status, Request
from fastapi.responses import JSONResponse
import os
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController, ProcessController
from models import ResponseSignal
import aiofiles
import logging
from .schemas.data import ProcessRequest
from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel
from models.AssetModel import AssetModel
from models.db_schemas import DataChunk, Asset
from models.enums.AssetTypeEnum import AssetTypeEnum

logger= logging.getLogger('uvicorn.error') # create a logger object to log error messages in the server logs(uvicorn.error is the default logger name used by FastAPI)


data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}")
async def upload_data(request: Request, project_id: str, file: UploadFile, # request here has all the data of the request coming to you including the app in the main.py file
                      app_settings: Settings = Depends(get_settings)):
    project_model= await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project=await project_model.get_project_or_create_one( # async functions should be called with await before
        project_id=project_id
    )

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

    # store the assets into the database
    asset_model= await AssetModel.create_instance(
        db_client=request.app.db_client
    )

    asset_resource= Asset(
        asset_project_id=project.id,
        asset_type=AssetTypeEnum.FILE.value,
        asset_name=file_id,
        asset_size=os.path.getsize(file_path)
    )

    asset_record =await asset_model.create_asset(asset=asset_resource)

    return JSONResponse(
            content={ # donot expose data to user that he doesnot need to know
                "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value, 
                "file_id": str(asset_record.id),
                }
        )

@data_router.post("/process/{project_id}")
async def process_endpoint(request: Request, project_id: str, process_request: ProcessRequest):
    
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset=process_request.do_reset

    project_model= await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    project=await project_model.get_project_or_create_one( # async functions should be called with await before
        project_id=project_id
    )

    asset_model= await AssetModel.create_instance(
        db_client=request.app.db_client # create assets here to get the asset that the files i want to make it chunks
        )

    project_files_ids={}
    if process_request.file_id:
        asset_record=await asset_model.get_asset_record(
            asset_project_id=project.id,
            asset_name=process_request.file_id
        )

        if asset_record is None:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"signal": ResponseSignal.FILE_ID_ERROR.value
                }
            )
        
        project_files_ids={
            asset_record.id:asset_record.asset_name
        }


        
    else:
        project_files= await asset_model.get_all_project_assets(
            asset_project_id=project.id, # then get the assets of this project defined before in this endpoint(process)
            asset_type=AssetTypeEnum.FILE.value, # now it is only file but it can be other types(URLs and etc)
        )

        project_files_ids={
            record.id: record.asset_name
            for record in project_files
        }

    if len(project_files_ids)==0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={ 
                "signal": ResponseSignal.NO_FILES_ERROR.value, 
                }
        )



    process_controller = ProcessController(project_id=project_id)

    no_records=0
    no_files=0

    chunk_model=await ChunkModel.create_instance(
            db_client=request.app.db_client
        )
    
    if do_reset == 1:
            _ = await chunk_model.delete_chunks_by_project_id(
                project_id=project.id
            ) # if do_reset here is 1 it will delete using the project_id then insert chunks from insert_many_chunks in the next line

    for asset_id, file_id in project_files_ids.items():

        file_content = process_controller.get_file_content(file_id=file_id)
        
        if file_content is None:
            logger.error(f"Error while processing file:{file_id}")
            continue

        
        file_chunks = process_controller.process_file_content(
            file_content=file_content,
            file_id=file_id,
            chunk_size=chunk_size,
            overlap_size=overlap_size,
            chunk_asset_id=asset_id
        )

        if file_chunks is None or len(file_chunks) == 0:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"signal": ResponseSignal.PROCESSING_FAILED.value
                }
            )

        file_chunks_records=[
            DataChunk(
                chunk_text=chunk.page_content,
                chunk_metadata=chunk.metadata,
                chunk_order=i+1,
                chunk_project_id=project.id

            )
            for i, chunk in enumerate(file_chunks)
        ]

        no_records +=await chunk_model.insert_many_chunks(chunks=file_chunks_records)
        no_files +=1


    return JSONResponse(
        content={
            "signal": ResponseSignal.PROCESSING_SUCCESS.value,
            "inserted_chunks": no_records,
            "processed_files":no_files
        }
    )