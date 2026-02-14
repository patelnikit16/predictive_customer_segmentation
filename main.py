from script.variable import *
from script.create_files import *
from script.exception_handling import CustomException,my_exception_handler
from script.mongo_db import *

import pandas as pd
import numpy as np
import json

from tensorflow.keras.models import load_model
from sklearn.preprocessing import StandardScaler


# api serving packages
from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel



# list of collection 
sales_collection = 'sales_order_data'
customer_service_collection = 'customer_service_data'
customer_master_collection =  'customer_master_data'
product_master_collection = 'product_master_data'
review_data_collection = 'review_data'

#load pickle file
file = open(os.path.join(model_path, column_feature_pkl),'rb')
column_dtype = pickle.load(file)   

with open(os.path.join(model_path, "encoding_pkl.pkl"), 'rb') as file:
    encoding_pkl = pickle.load(file)

with open(os.path.join(model_path, "columns_sequence.pkl"), 'rb') as file:
    columns_sequence_pkl = pickle.load(file)

# Load the scaler from the pickle file
with open(os.path.join(model_path, "scaler.pkl"), 'rb') as file:
    loaded_scaler = pickle.load(file)

# Load the model
loaded_model = load_model(os.path.join(model_path,'customer_segmentation_model.h5'))

cluster_mapping = {
    0: "Medium Purchase",
    1: "High Purchase",
    2: "Low Purchase",
    999 : "No Data Available"
}

app = FastAPI()

#  API Router added to a Fast API
app.add_exception_handler(CustomException, my_exception_handler)

# # connection string of elastic 
# client = elastic_conn()

class Item(BaseModel):
    Customer_ID: int



@app.post("/cdp_segmentation")
def ml_api(item : Item):
    try:
        Customer_ID = item.Customer_ID

        # Connect to MongoDB
        client = connect_to_mongodb(MONGO_URI)

        # Query to fetch data based on customer ID
        Customer_ID_query = {"Customer_ID": Customer_ID}

        # Fetch data from MongoDB based on the query
        cursor = fetch_data_from_collection(client,DB_NAME,sales_collection,Customer_ID_query)
        sales_order_data = pd.DataFrame(list(cursor))
        sales_order_data.drop("_id", axis=1, inplace=True)

        # List of product IDs you want to match
        product_ids = list(sales_order_data.product_id.unique()) # Update to your list of product IDs
        product_ids = [int(x) for x in product_ids]  # Convert values to int32

        product_master_data_columns = ['product_id', 'main_category']

        # Query to fetch data based on product IDs
        query = {"product_id": {"$in": product_ids}}

        cursor = fetch_data_from_collection(client,DB_NAME,product_master_collection,query,projection={column: True for column in product_master_data_columns})
        product_master_data = pd.DataFrame(list(cursor))
        product_master_data.drop("_id", axis=1, inplace=True)

        # Query to fetch data based on  customer ID
        customer_data_columns = ['Customer_ID','Gender', 'Age', 'Device_Type', 'Education_Level','Interests_Hobbies','Occupation',
            'city_Name', 'state_name','country_name']

        cursor = fetch_data_from_collection(client,DB_NAME,customer_master_collection,Customer_ID_query,projection={column: True for column in customer_data_columns})
        customer_data = pd.DataFrame(list(cursor))
        customer_data.drop("_id", axis=1, inplace=True)

        result = pd.merge(sales_order_data, product_master_data[product_master_data_columns], on='product_id', how='left')

        result_column = ['order_id', 'Customer_ID', 'product_id', 'status', 'payment_mode',
       'order_purchase_timestamp', 'order_approval_timestamp',
       'payment_timestamp', 'payment_date', 'order_estimated_delivery_date',
       'order_delivered_customer_date','based_price','sales_price', 'tax_class',
       'aws_category', 'order_type', 'CourierMode', 'Quantity',
       'DiscountPercent', 'tax_amount', 'DiscountAmount', 'total_price',
       'assigned_channel', 'Division', 'country_sales_org',
       'main_category']
        
        result = result[result_column]
        result = result[result['status'] != 'unavailable'].reset_index(drop=True)

        # Specify the columns containing dates
        date_columns = ['order_purchase_timestamp', 'order_approval_timestamp',
            'payment_timestamp', 'payment_date', 'order_estimated_delivery_date',
            'order_delivered_customer_date']

        # Convert the date columns to datetime format, handling null values
        result[date_columns] = result[date_columns].apply(pd.to_datetime, errors='coerce')

        # Specify the statuses for which price should be set to zero
        zero_price_statuses = ['created', 'approved', 'invoice', 'cancel', 'unavailable']

        # Set the price to zero for the specified statuses
        result.loc[result['status'].isin(zero_price_statuses), 'total_price'] = 0

        # Sort DataFrame by 'Customer_ID' and 'Purchase_Date' in ascending order
        result = result.sort_values(by=['Customer_ID', 'order_purchase_timestamp'])

        # Calculate time differences between consecutive purchase dates for each customer
        result['Duration_add_cart'] = result.groupby('Customer_ID')['order_purchase_timestamp'].diff().dt.days
        result['Duration_payment'] = result.groupby('Customer_ID')['payment_timestamp'].diff().dt.days
        result["sub_addcart_payment"]  = (result['payment_timestamp'] - result['order_purchase_timestamp']).dt.days

        # Group by client and category, then sum the number of items added
        df_category = result.groupby(['Customer_ID', 'aws_category']).size().reset_index()

        # Rename the last column to 'Count'
        df_category = df_category.rename(columns={0: 'Count'})
        pivot_df_category = df_category.pivot(index='Customer_ID', columns='aws_category', values='Count').fillna(0)

        aws_category = [ 'All_Beauty', 'Appliances', 'Arts_Crafts_and_Sewing',
       'Beauty_and_Personal_Care', 'Electronics', 'Grocery_and_Gourmet_Food',
       'Home_and_Kitchen', 'Musical_Instruments', 'Sports_and_Outdoors',
       'Toys_and_Games']
        
        # Iterate over master categories and add missing rows with 0s
        for category in aws_category:
            if category not in pivot_df_category.columns:
                pivot_df_category[category] = 0

        purchase_df = result.groupby('Customer_ID').agg(
            {
                'Duration_add_cart' :  ['mean','min','max'],
                'sub_addcart_payment' : 'mean',
                'order_id': 'count',        
                'Quantity': 'sum',
                'total_price': ['sum','mean','max']
            }
        )

        purchase_df.columns = ['Avgcartdays', 'Mincartdays','Maxcartdays','AvgPaymentTime','TotalOrders',
                        'TotalQuantity','TotalPurchasePrice','AvgPurchasePrice',
                        'MaxPurchasePrice']
        purchase_df = purchase_df.reset_index()

        final_df = pd.merge(purchase_df, pivot_df_category, on='Customer_ID', how='left')


        status_columns = ['cancel', 'created', 'delivered', 'invoice','approved']
        status_df = result.groupby(['Customer_ID', 'status'], as_index=False).size()
        status_df_pivot = status_df.pivot(index='Customer_ID', columns='status', values='size').fillna(0).reset_index()

        # Iterate over master categories and add missing rows with 0s
        for category in status_columns:
            if category not in status_df_pivot.columns:
                status_df_pivot[category] = 0
        # Drop the 'status' column
        status_df_pivot = status_df_pivot.drop(columns=['approved'])

        final_df = pd.merge(final_df, status_df_pivot, on='Customer_ID', how='left')
        final_df = pd.merge(final_df, customer_data, on='Customer_ID', how='left')

        
       # Replace missing values in string columns with "Value_Not_Found"
        for column in column_dtype["string_column"]:
            final_df[column] = final_df[column].fillna("Value_Not_Found")

        # Replace missing values in int columns with 0
        for column in column_dtype["int_column"]:
            final_df[column] = final_df[column].fillna(0)

        # Replace missing values in float columns with 0.0
        for column in column_dtype["float_column"]:
            final_df[column] = final_df[column].fillna(0.0)

        # Apply label transformation using loaded label encoders
        def label_transform(encoding_pkl, values):
            le = encoding_pkl[values]
            final_df[values] = le.transform(final_df[values])

        for i in column_dtype["string_column"]:
            label_transform(encoding_pkl, i)

        final_df = final_df[columns_sequence_pkl]

        
        data_scaled = loaded_scaler.transform(final_df)
        predictions = loaded_model.predict(data_scaled)

        # Convert probabilities to class labels
        y_pred = np.argmax(predictions, axis=1)

        # Map sentiment prediction to sentiment label
        cluster_pred = cluster_mapping[int(y_pred[0])]
 
      # Create a dictionary with predictions and Customer_ID
        final_data = {"Customer_ID": int(Customer_ID),"cluster_segmentation_info":{"cluster_prediction": int(y_pred[0]), "cluster_info": cluster_pred}}

        # Serialize the dictionary to JSON format
        # final_score = json.dumps(final_data)
        update_collection(client, DB_NAME, customer_master_collection,{"Customer_ID":int(Customer_ID)},{"$set": {"cluster": int(y_pred[0])}})

        # Close MongoDB connection
        client.close()
        return final_data


    except Exception as error:
        # Close MongoDB connection
    
        error_type, message, traceback = sys.exc_info()
        raise CustomException(404,error_type.__name__, message, 
                          traceback.tb_frame.f_code.co_filename,
                          traceback.tb_frame.f_code.co_name,
                          traceback.tb_lineno)


        
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=3000)