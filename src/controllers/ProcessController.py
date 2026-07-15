from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from models import ProcessingEnum


class ProcessController(BaseController):

    def __init__(self, project_id: str):
        super().__init__() # call the constructor of the base controller class to initialize the app settings and the base directory of the project(src) and the directory where the uploaded files will be stored(assets/files)

        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id=project_id) # get the path to the project directory where the uploaded files will be 
        
    def get_file_extension(self, file_id: str):
        """Get the extension of the file."""
        return os.path.splitext(file_id)[-1] # splits the file name into a tuple of (file_name, file_extension) and returns the file extension

    def get_file_loader(self, file_id: str):

        file_ext=self.get_file_extension(file_id=file_id) 
        file_path=os.path.join(self.project_path, file_id)

        if file_ext == ProcessingEnum.TXT.value: # if the file extension is .txt, use the TextLoader to load the file
            return TextLoader(file_path, encoding='utf-8') # load the file with utf-8 encoding, encoding is important because it tells the loader how to interpret the bytes in the file as characters, and utf-8 is a widely used encoding that can represent a wide range of characters from different languages and scripts, because the file can be in for ex: arabic this can be a problem. 
        if file_ext == ProcessingEnum.PDF.value: # if the file extension is .pdf, use the PyMuPDFLoader to load the file
            return PyMuPDFLoader(file_path)

        return None 

    def get_file_content(self, file_id: str):
        """Get the content of the file."""
        loader=self.get_file_loader(file_id=file_id) # get the loader for the file based on its extension
        if loader is None: # if the loader is None, return None
            return None
        return loader.load() # load the file and return its content