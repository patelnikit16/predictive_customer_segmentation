import os
import pickle
from dotenv import load_dotenv
from pathlib import Path

dotenv_path = Path('./.env')
load_dotenv(dotenv_path=dotenv_path)
env_var = os.environ

project_folder = "cdp_customer_segmentation"
data_folder = "dataset"
script_folder = "script"
ipynb_folder  = "script_ipynb"
plot_folder = "plot"
model_folder = "model"

column_feature_pkl = "column_dtype.pkl"
encoding_pkl = "encoding.pkl"

# MONGO credential admin
DB_User = env_var['DB_User']
DB_PASSWORD = env_var['DB_PASSWORD']
DB_NAME = env_var['DB_NAME']
# MONGO_URI = f'mongodb+srv://{DB_User}:{DB_PASSWORD}@dev.zlhzld2.mongodb.net/'
MONGO_URI_TEMPLATE = os.getenv('MONGO_URI')

# Construct the MONGO_URI using the retrieved variables
MONGO_URI = MONGO_URI_TEMPLATE.format(DB_User=DB_User, DB_PASSWORD=DB_PASSWORD)

script_directory = os.path.dirname(os.path.abspath(__file__))  # Get the directory of the current script
root_path = os.path.dirname(script_directory)  # Get the parent directory of the script directory
datset_path = os.path.join(root_path,data_folder)
script_path = os.path.join(root_path,script_folder)
ipynb_path =  os.path.join(root_path,ipynb_folder)
plot_path =  os.path.join(root_path,plot_folder)
model_path = os.path.join(root_path,model_folder)

# root_dir = os.path.abspath(os.path.join(os.getcwd() ,"../.."))
log_dir = str("log")
model_dir = str("model")
script_dir = str("script")
plot_dir = str("plot")

# log file name
log_error = str("error_log.log")

# mongodb://atlas-sql-660f9f28a514f0528a6dc378-jucpi.a.query.mongodb.net/sample_mflix?ssl=true&authSource=admin