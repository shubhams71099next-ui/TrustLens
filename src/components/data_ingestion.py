import os
import sys
import zipfile
from src.logger import logging
from src.exception import CustomException
from pathlib import Path

from src.utils.common import get_size

from src.entity.config_entity import DataIngestionConfig

import urllib.request as request


class DataIngestion:
    def __init__(self, config: DataIngestionConfig):
        self.config = config


    def download_file(self):
        #download the zip from source_URL , unless it already exists

        if not os.path.exists(self.config.local_data_file):
            filename, header = request.urlretrieve(
                url=self.config.source_URL,
                filename=self.config.local_data_file
            )
            logging.info(f"{filename} downloaded!. with following info:{header}")

        else:
            logging.info(f"File already exists of size: {get_size(Path(self.config.local_data_file))} skipping download")



    def extract_zip_file(self):
        "zip_file_path: str"
        "extract the zip file into a data dictiornary"
        "function returns none"
        try:
            unzip_path = self.config.unzip_dir
            os.makedirs(unzip_path,exist_ok=True)
            with zipfile.ZipFile(self.config.local_data_file, 'r') as zip_ref:
                zip_ref.extractall(unzip_path)

            logging.info(f"file unziped at path:{unzip_path}")
        except Exception as e:
            raise CustomException(e,sys)