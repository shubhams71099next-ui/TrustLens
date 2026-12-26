from src.logger import logging
from src.exception import CustomException
from src.pipelines.stage_01_data_ingestion import DataIngestionTrainingPipeline
import sys

STAGE_NAME = "Data ingestion stage"


try:
    logging.info(f">>>>>>>>>> stage {STAGE_NAME} started <<<<<<<<<<<")
    data_ingestion = DataIngestionTrainingPipeline()
    data_ingestion.main()
    logging.info(f" >>>>>>>>>> stage {STAGE_NAME} completed <<<<<<<<<<< \n\nx===========x")
except Exception as e:
    logging.exception(e)
    raise CustomException(e, sys)