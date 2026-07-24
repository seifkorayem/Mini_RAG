from .BaseController import BaseController
from .ProjectController import ProjectController
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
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

        if not os.path.exists(file_path):
            return None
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

    def process_file_content(self,file_content:list, file_id:str, chunk_size:int=100, overlap_size:int=20,chunk_asset_id=str):
        """Process the content of the file."""

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size, # size of each chunk
            chunk_overlap=overlap_size, # overlap between chunks
            length_function=len # function to calculate the length of each chunk
        )

        file_content_texts=[
            rec.page_content for rec in file_content # get the text content of each page in the file content because loader.load() returns a list of Document objects, and each Document object has a page_content attribute that contains the text content of the page
        ]

        file_content_metadata=[
            rec.metadata for rec in file_content # get the metadata of each page in the file content
        ]

        chunks=text_splitter.create_documents(
            file_content_texts, # split the text content of the file into chunks
            metadatas=file_content_metadata # add the metadata of each page to the corresponding chunk
        )

        return chunks # return the list of chunks