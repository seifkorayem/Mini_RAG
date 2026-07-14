from .BaseController import BaseController
from models import ResponseSignal
from fastapi import UploadFile
import os

class ProjectController(BaseController):
    
    def __init__(self):
        super().__init__()

    def get_project_path(self, project_id: str):
        project_dir=os.path.join(
            self.files_dir, 
            project_id)
        if not os.path.exists(project_dir): # if the project directory does not exist, create it
            os.makedirs(project_dir) # create the project directory

        return project_dir