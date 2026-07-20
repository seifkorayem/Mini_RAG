from .BaseDataModel import BaseDataModel
from .db_schemas import Project
from .enums.DataBaseEnum import DataBaseEnum

class ProjectModel(BaseDataModel):

    def __init__(self,db_client:object):
        super().__init__(db_client=db_client)
        self.collection=self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

    async def create_project(self,project:Project): # 

        result=await self.collection.insert_one(project.dict(by_alias=True, # by_alias means you can get the value it's alias
                                                                exclude_unset=True)) # exclude any variable that is None
        project._id=result.inserted_id
        return project

    async def get_project_or_create_one(self,project_id:str):
        record= await self.collection.find_one({
            "project_id":project_id
        })

        if record is None:
            #create new project
            project=Project(project_id=project_id)
            project=await self.create_project(project=project)

            return project

        return Project(**record) # return the the record as the schema Project not a dict as the find_one returns

    async def get_all_projects(self,page:int=1,page_size:int=10):
        # count total number of documents 
        total_documents= await self.collection_count_documents({}) # here in the condition {} i did not give it anything because i want it to count all records
        # calculate total number of pages
        total_pages=total_documents // page_size
        if total_documents % page_size >0:
            total_pages +=1

        cursor=self.collection.find().skip((page-1)*page_size ).limit(page_size) # this returns a cursor to scroll through the data, if the page we will skip 0, if the page is 1 we will skip 10 documents and limit the number of documents we will gwt to the page size.
        # documents=list(cursor) # to list all values in the cursor
        project=[]
        async for document in cursor:
            projects.append( # put document by document here in the list projects
                Project(**document) # return the the document as the schema Project not a dict
            )

        return projects, total_pages




