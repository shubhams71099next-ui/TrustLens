"""
Baseline check
Pretrained NLI model + sentence level checking (v1)
Reads data downloaded by stage 1 and saves results to artifacts/baseline/

Run from the project root: python research/01_baseliine.py
"""

import sys


import re

from pathlib import Path

import pandas as pd
from sentence_transformers import CrossEncoder

from src.constants import CONFIG_FILE_PATH,PARAMS_FILE_PATH,SCHEMA_FILE_PATH
from src.logger import logging
from src.exception import CustomException
from src.utils.common import read_yaml,create_directories,save_json


MODEL_NAME =  "cross-encoder/nli-deberta-v3-base"

LABLES = ["Contradicted", "Supported", "Not in document"]  #model output order
OUTPUT_dir = Path("artifacts/baseline")


#------------1. helper functions ------------------


def split_sentences(text:str) -> list[str]:
    '''
    split text in sentences at . ! or ? followed by spaces
    '''
    return [s.strip() for s in re.split( r"(?<=[.!?])\s+"  , text) if s.strip()]
 


def verify_claim(model, document:str, claim:str, thresholds) -> tuple:
    '''check one claim aginst every sentence of the document.
    returns (Verdict, evidence_sentence, confidence)'''

    sentences = split_sentences(document)
    scores = model.predict([(s, claim) for s in sentences] , apply_softmax=True)
    #scores has one row per sentence: [contradiction, supported, neutral]


    if scores[:,1].max() > thresholds.support:
        i = scores[:,1].argmax()
        return "Supported", sentences[i], float(scores[i,1])

    if scores[:,0].max() > thresholds.contradiction:
        i = scores[:,0].argmax()
        return "Contradicted", sentences[i], float(scores[i,0]) 

    return "Not in document", "" , float(scores[:,2].max())   


#------------2. Main baseline run ------------------

def run_baseline():
    try:
        #load settings
        config = read_yaml(CONFIG_FILE_PATH)
        params = read_yaml(PARAMS_FILE_PATH)
        data_dir = Path(config.data_ingestion.unzip_dir) / "trustlens_data"

        #load data downloaded by stage 1
        document = pd.read_csv(data_dir / "documents.csv").set_index("doc_id") ["text"]
        claims = pd.read_csv(data_dir/"claims.csv")

        logging.info(f"loaded{len(document)} documents and {len(claims)} claims from {data_dir}")

        #  load model

        logging.info(f" loading model {MODEL_NAME}")
        model = CrossEncoder(MODEL_NAME)

        #verify every claim
        result = []

        for row in claims.itertuples():
            verdict,evidence,conf = verify_claim(model=model,document=document[row.doc_id],claim=row.claim,thresholds=params.Thresholds)
            result.append((verdict, evidence, conf))
        claims[["predicted","evidence","confidence"]] = result
        claims["correct"] = claims["label"] == claims["predicted"]

        # ..............3. Metrics.....................

        accuracy = claims["correct"].mean()
        false_supported = int(((claims["predicted"] == "Supported") &
                               (claims["label"] != "Supported")).sum())

        by_claim_type = claims.groupby("claim_type")["correct"].agg(["sum","count"])
        by_label = claims.groupby("label")["correct"].agg(["sum","count"])
        confusion_matrix = pd.crosstab(claims["label"],claims["predicted"],rownames=["Actual"], colnames=["Predicted"])  

        #-------4. Print report----------------------

        print("\n===========CLAIM RESULTS ==============")
        print(claims[["claim","label","predicted", "confidence","correct"]].to_string(index=False))

        print("\n============== Accuracy by claim =============")
        print(by_claim_type.to_string())

        print("\n==============Accuracy by label=============")
        print(by_label.to_string())


        print("\n=========Confusion matrix================-")
        print(confusion_matrix.to_string())

        logging.info(f"Overall accuracy : {claims['correct'].sum()}/{len(claims)}= {accuracy:.0%}")
        logging.info(f"False 'Supported' (critical defects): {false_supported}")

        # ------------------5. save results --------------------------

        create_directories([OUTPUT_dir])
        claims.to_csv(OUTPUT_dir / "basline_results.csv", index=False)
        save_json(OUTPUT_dir / "baseline_results.json", {
            "model" : MODEL_NAME,
            "version" : "v1_baseline",
            "thresholds" : dict(params.Thresholds),
            "total_claims" : len(claims),
            "accuracy" : round(float(accuracy), 4),
            "false_supported" : false_supported,
            "accuracy_by_claim_type" : {k : round(v["sum"]/v["count"], 2) for k, v in by_claim_type.iterrows()},
        })

    except Exception as e:
        raise CustomException(e, sys)



if __name__ == "__main__":
    run_baseline()