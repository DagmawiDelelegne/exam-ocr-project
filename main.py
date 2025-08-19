from pathlib import Path
from dotenv import load_dotenv
import os

from google.api_core.client_options import ClientOptions
from google.cloud import documentai_v1 as documentai

load_dotenv()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getenv("GOOGLE_DOCUMENT_AI_KEY")
PROJECT_ID = os.getenv("DOCUMENT_AI_PROJECT")
LOCATION = os.getenv("DOCUMENT_AI_LOCATION")
PROCESSOR_ID = os.getenv("DOCUMENT_AI_PROCESSOR_ID")
GCS_INPUT_PREFIX  = os.getenv("GCS_INPUT_PREFIX")   
GCS_OUTPUT_PREFIX = os.getenv("GCS_OUTPUT_PREFIX")


# Processes all the documents in the bucket
def batch_process_document( 
        gcs_input_prefix: str, 
        gcs_output_prefix: str, 
        field_mask: str | None = None,
        timeout: int = 400,
    ):
    
    opts = ClientOptions(api_endpoint=f"{LOCATION}-documentai.googleapis.com")

    client = documentai.DocumentProcessorServiceClient(client_options=opts)

    processor_name = client.processor_path(PROJECT_ID, LOCATION, PROCESSOR_ID)
    
    # configuring where the input comes from 
    input_config = documentai.BatchDocumentsInputConfig(gcs_prefix= documentai.GcsPrefix(gcs_uri_prefix=gcs_input_prefix)) 
    
    # configuring the output bucket 
    gcs_output_config = documentai.DocumentOutputConfig.GcsOutputConfig(gcs_uri=gcs_output_prefix, field_mask=field_mask)

    output_config = documentai.DocumentOutputConfig(gcs_output_config=gcs_output_config)

    # enabling font detection
    ocr_config = documentai.OcrConfig(compute_style_info=True)

    # enabling layout image detection to capture figures
    layout_config = documentai.ProcessOptions.LayoutConfig(return_images=True)

    process_options = documentai.ProcessOptions(ocr_config=ocr_config, layout_config=layout_config)
    
    request = documentai.BatchProcessRequest(name=processor_name,
                                             input_documents=input_config,
                                             document_output_config=output_config,
                                             process_options=process_options
                                             )
    
    operation = client.batch_process_documents(request)
    print("Started batch process")
    operation.result(timeout=timeout)  
    print("Batch complete.")

if __name__ == "__main__":
    batch_process_document(
        gcs_input_prefix=GCS_INPUT_PREFIX,
        gcs_output_prefix=GCS_OUTPUT_PREFIX,
        
        )