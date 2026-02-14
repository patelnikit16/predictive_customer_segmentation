from pymongo import MongoClient

def connect_to_mongodb(mongo_uri):
    # Connect to MongoDB
    client = MongoClient(mongo_uri)
    return client

def insert_dict_to_mongodb(client, db_name, collection_name, data_dict):
    # Connect to the specified database
    db = client[db_name]
    collection = db[collection_name]

    # Insert data into MongoDB
    collection.insert_one(data_dict)

    print("Data successfully inserted into MongoDB.")

def update_dict_to_mongodb(client, db_name, collection_name, filter_dict, update_dict):
    """
    Update an existing document in MongoDB with the provided update dictionary.

    Parameters:
        client (MongoClient): The MongoDB client object.
        db_name (str): The name of the database.
        collection_name (str): The name of the collection.
        filter_dict (dict): The filter to identify the document(s) to update.
        update_dict (dict): The dictionary containing the update operation.

    Returns:
        None
    """
    # Connect to the specified database
    db = client[db_name]
    collection = db[collection_name]

    # Update the document(s) in MongoDB
    collection.update_one(filter_dict, {"$set": update_dict})

    print("Document updated in MongoDB successfully.")


def insert_dataframe_to_mongodb(client, db_name, collection_name, dataframe):
    # Convert DataFrame to dictionary (assuming the index is not needed)
    data_dict = dataframe.to_dict(orient='records')

    # Connect to the specified database
    db = client[db_name]
    collection = db[collection_name]

    # Insert data into MongoDB
    collection.insert_many(data_dict)

    print("Data successfully inserted into MongoDB.")


def get_database_list(client):
    # Get the list of databases
    database_list = client.list_database_names()
    return database_list

def get_collection_list(client, db_name):
    # Get the list of collections in a database
    db = client[db_name]
    collection_list = db.list_collection_names()
    return collection_list

def drop_database(client, db_name):
    # Drop the specified database
    client.drop_database(db_name)
    print("Database", db_name, "dropped successfully.")

def drop_collection(client, db_name, collection_name):
    # Connect to the specified database
    db = client[db_name]
    collection = db[collection_name]

    # Drop the collection
    collection.drop()

    # print("Collection dropped successfully.")

def update_collection(client, db_name, collection_name, filter_query, update_query):
    # Connect to the specified database
    db = client[db_name]
    collection = db[collection_name]

    # Update documents in the collection
    collection.update_many(filter_query, update_query)

    # print("Collection updated successfully.")

def fetch_data_from_collection(client, db_name, collection_name, filter_query=None, projection=None):
    # Connect to the specified database
    db = client[db_name]
    collection = db[collection_name]

    # Fetch data from the collection
    if filter_query:
        data = collection.find(filter_query, projection)
    else:
        data = collection.find()

    return list(data)