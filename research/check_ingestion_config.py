from src.config.configuration import ConfigurationManager
from src.exception import CustomException
import sys

from src.components.data_ingestion import DataIngestion

config_manger = ConfigurationManager()
ingestion_config = config_manger.get_data_ingestion_config()


data_ingestion = DataIngestion(config=ingestion_config)
data_ingestion.download_file()
data_ingestion.extract_zip_file()
