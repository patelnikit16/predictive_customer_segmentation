# python file import
from script.variable import *

import os,sys

def create_dir_files():
    try:
    # make a folder if not available 
        folderpath = os.path.join(root_path, log_dir)
        if not os.path.exists(folderpath):
            os.makedirs(os.path.join(root_path, log_dir))

        folderpath = os.path.join(root_path, model_dir)
        if not os.path.exists(folderpath):
            os.makedirs(os.path.join(root_path, model_dir))
        
        folderpath = os.path.join(root_path, plot_dir)
        if not os.path.exists(folderpath):
            os.makedirs(os.path.join(root_path, plot_dir))

        folderpath = os.path.join(root_path, script_dir)
        if not os.path.exists(folderpath):
            os.makedirs(os.path.join(root_path, script_dir))

        # make a log file if not abailable
        logpath = os.path.join(root_path, log_dir)
        filepath = os.path.join(root_path, log_dir,log_error)
        if not os.path.exists(filepath):
            with open(os.path.join(logpath, log_error), 'w') as fp:
                pass

        return True
    
    except Exception as error:
        error_type, message, traceback = sys.exc_info()
        print("404",error_type.__name__, message, 
                          traceback.tb_frame.f_code.co_filename,
                          traceback.tb_frame.f_code.co_name,
                          traceback.tb_lineno)