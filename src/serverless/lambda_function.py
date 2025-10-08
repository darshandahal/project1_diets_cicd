from azure.storage.blob import BlobServiceClient
import pandas as pd
import io
import json
import os

# Ensure output folder exists
os.makedirs("simulated_nosql", exist_ok=True)

def process_nutritional_data_from_azurite():
    # Connection string for Azurite
    connect_str = (
        "DefaultEndpointsProtocol=http;"
        "AccountName=devstoreaccount1;"
        "AccountKey=Eby8vdM02xNOcqFeqCnrC4xF..."
        "BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;"
    )

    blob_service_client = BlobServiceClient.from_connection_string(connect_str)
    container_name = 'datasets'
    blob_name = 'All_Diets.csv'

    container_client = blob_service_client.get_container_client(container_name)
    blob_client = container_client.get_blob_client(blob_name)

    # Download blob content to bytes
    stream = blob_client.download_blob().readall()
    df = pd.read_csv(io.BytesIO(stream))

    # Handle missing values
    df.fillna(df.mean(numeric_only=True), inplace=True)

    # Calculate averages per diet type
    avg_macros = df.groupby('Diet_type')[['Protein(g)', 'Carbs(g)', 'Fat(g)']].mean()

    # Save results as JSON (simulate NoSQL)
    result = avg_macros.reset_index().to_dict(orient='records')
    with open('simulated_nosql/results.json', 'w') as f:
        json.dump(result, f, indent=4)

    return "Data processed and stored successfully."

if __name__ == "__main__":
    print(process_nutritional_data_from_azurite())
