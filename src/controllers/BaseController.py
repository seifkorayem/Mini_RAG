from helpers.config import get_settings, Settings
import os
import random 
import string
class BaseController:
    def __init__(self): # initialize the base controller class with the app settings and the base directory of the project(src) and the directory where the uploaded files will be stored(assets/files)
        self.app_settings = get_settings()
        self.base_dir=os.path.dirname(os.path.dirname(__file__)) # get the base directory of the project(src)
        self.files_dir=os.path.join(
            self.base_dir, 
            "assets/files"
            ) # get the directory where the uploaded files will be stored(assets/files)
    
    def generate_random_string(self, length: int = 12): # generate a random string of fixed length as the given in the input to be used as a unique identifier for the uploaded files
        """Generate a random string of fixed length as the given in the input."""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    