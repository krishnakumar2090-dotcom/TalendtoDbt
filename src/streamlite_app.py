import os
import sys
import zipfile
import shutil
import streamlit as st
from dotenv import load_dotenv
# from src.agent import Agent

# Fix Python path for Streamlit Cloud
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent import Agent

# Load environment variables
load_dotenv()

# Streamlit app title
st.title("Transform with Ease: Talend → dbt Migration Accelerator")

# Sidebar inputs
st.sidebar.header("Configuration")
endpoint = st.sidebar.text_input("Endpoint", os.getenv("EYQ_INCUBATOR_ENDPOINT", ""))
api_key = st.sidebar.text_input("API Key", os.getenv("EYQ_INCUBATOR_KEY", ""), type="password")
api_version = st.sidebar.text_input("API Version", os.getenv("EYQ_API_VERSION", "v1"))

# File uploader for .zip file
uploaded_file = st.file_uploader("Upload Talend .zip File", type=["zip"])

# Input for number of components to group
chunk_size = st.number_input("Number of Components to Group", min_value=1, value=10, step=1)

# Output directory input
output_dir = st.text_input("Output Directory", "output/dbt_project")

# Process button
if st.button("Process"):
    if not endpoint or not api_key:
        st.error("Please provide the Endpoint and API Key in the sidebar.")
    elif not uploaded_file:
        st.error("Please upload a Talend .zip file.")
    else:
        # Save the uploaded .zip file temporarily
        temp_zip_path = "temp_uploaded_file.zip"
        with open(temp_zip_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # Extract the .item file from the .zip
        temp_item_path = None
        try:
            with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:
                for file_name in zip_ref.namelist():
                    if file_name.endswith(".item"):  # Look for .item files
                        temp_item_path = "temp_extracted_file.item"
                        with open(temp_item_path, "wb") as item_file:
                            item_file.write(zip_ref.read(file_name))
                        break
            if not temp_item_path:
                st.error("No .item file found in the uploaded .zip file.")
                os.remove(temp_zip_path)
                st.stop()
        except Exception as e:
            st.error(f"Failed to extract .item file from .zip: {e}")
            os.remove(temp_zip_path)
            st.stop()

        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

        # Initialize the Agent and process the file
        try:
            agent = Agent(endpoint, api_key, api_version, chunk_size)
            agent.process(temp_item_path, output_dir)  # Pass the .item file as input

            # Create a zip file of the output directory
            output_zip_path = "output_db_project.zip"
            shutil.make_archive("output_db_project", 'zip', output_dir)

            # Provide a download button for the zip file
            with open(output_zip_path, "rb") as zip_file:
                st.download_button(
                    label="Download Output as ZIP",
                    data=zip_file,
                    file_name="output_db_project.zip",
                    mime="application/zip"
                )

            st.success(f"Processing completed! Files saved to: {output_dir}")
        except Exception as e:
            st.error(f"An error occurred: {e}")
        finally:
            # Clean up the temporary files
            if os.path.exists(temp_zip_path):
                os.remove(temp_zip_path)
            if os.path.exists(temp_item_path):
                os.remove(temp_item_path)
            if os.path.exists(output_zip_path):
                os.remove(output_zip_path)