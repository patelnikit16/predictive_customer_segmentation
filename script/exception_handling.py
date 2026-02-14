# python file import
from script.variable import *

# required package import for Exception
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

import os

import logging

# manage log file
from script.create_files import *
# create log files
create_dir_files()

### set log file configuration
logpath = os.path.join(root_path, log_dir)
filename = os.path.join(logpath, log_error)
logging.basicConfig(filename = filename, level=logging.INFO,
                    format='%(asctime)s %(levelname)s %(name)s %(message)s')
logger=logging.getLogger(__name__)

"""An API Error Exception"""
class CustomException(Exception):

    def __init__(self, status:int, error_type:str, message:str,
                 file_name:str, function_name:str, line_no:str):
        self.status = status
        self.error_type = error_type
        self.message = message
        self.file_name = file_name
        self.function_name = function_name
        self.line_no = line_no

app = FastAPI()

# return function of exception_handler
# this function cover the error type, message, filename, function name and line no of code
@app.exception_handler(CustomException)
async def my_exception_handler(request: Request, exc: CustomException):
    logger.error("error %s",  {"error_type": f"{exc.error_type}","message": f"{exc.message}",
                "file_name": f"{exc.file_name}","function_name": f"{exc.function_name}",
                "line_no": f"{exc.line_no}" })
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, 
        content={"error_type": f"{exc.error_type}","message": f"{exc.message}",
                "file_name": f"{exc.file_name}","function_name": f"{exc.function_name}",
                "line_no": f"{exc.line_no}" })

