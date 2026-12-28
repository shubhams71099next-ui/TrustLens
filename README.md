# TrustLens

** claim-level hallucination detection for RAG chatbots **

Trustlens checks every claim in a chatbot's answer against the source document and label it **supported**,**contradicted** or **not in document**, with the evidence sentence and a confidence score.

---

###   ! Problem

RAG chatbots answer questions using company documents, but they sometimes state things the document dont support. In banking , insurance, HR or healthcare, one wrong answer can cause customers complaints, financial loss or compliance issues.

**Example**

> **Document:** "This policy covers fire damange and theft. The maximum claim amount is 5 lakh.Flood damage is not covered."
>
> **chatbot answer:** "Yes, your policy covers flood damage." The maximum claim amount is 5 lakh. Claims are processed withing 7 days."


| Claim | Trustlens verdict |
| --- | --- |

| Policy covers flood damage | ❌ Contradicted |
| Maximum claim is 5 lakh | ✅ Supported |
| Claims processed within 7 days | ⚠️ Not in document |




---

## 💡 How it works

1. **Split** the answer into indivisual claims
2. **Find** the most relevant evidence sentence in the source documents
3. **Verify** each claim with NLI(Natural language interface) model
4. **Decide**: show, fix, block or hand over to a human
5. **Return** verdicts, evidence, confidence and a safe answer


---


## 📊 Baseline result (V1)

Pretrained 'cross-encoder/nli-deberta-v3-base' with sentence-level checking, on 15 test claims across 3 domains (banking, HR policy, SAP interface).

| Metric | Result |
| --- | --- |
| Overall accuracy | 73% (11/15) |
| False "Supported" (critical defects) | 1 |

| Claim type | Correct | Accuracy |
| --- | --- | --- |
| Exact | 2/2 | 100% |
| Paraphrase | 5/5 | 100% |
| Wrong number | 3/3 | 100% |
| Negation | 1/1 | 100% |
| **Quantifier** | 0/1 | 0% |
| **Not mentioned** | 0/3 | 0% |



**Weakness found**

-The model never predicted "Not in document": all 3 of those claims were marked "Contradicted".
-The one false "Supported" is a quantifier error: "All unused leave can be carried forward" was accepted (0.94 confidence), although the document sets a maximum of 10 days.
-Two correct "Contradicted" verdicts cite the wrong evidence sentence. For example, "Interest is paid every month" cites the ATM withdrawals sentence.


These weaknesses drive the next phases: a targeted dataset, fine-tuning and calibration.


---

## 🏗️ Project Structure


```
TrustLens/
├── config/
│   └── config.yaml                    # Data source URL and artifact paths
├── research/
│   ├── 01_baseline.py                 # V1 baseline: NLI model + sentence-level checking
│   └── check_ingestion_config.py      # Quick check of the data ingestion step
├── src/
│   ├── components/
│   │   └── data_ingestion.py          # Downloads and extracts the dataset
│   ├── config/
│   │   └── configuration.py           # Reads YAML files and builds stage configs
│   ├── constants/
│   │   └── __init__.py                # Paths to the config, params and schema files
│   ├── entity/
│   │   └── config_entity.py           # Dataclass for the ingestion config
│   ├── pipelines/
│   │   └── stage_01_data_ingestion.py # Stage 1: data ingestion pipeline
│   ├── utils/
│   │   └── common.py                  # Helpers: read YAML, save/load JSON and binaries
│   ├── exception.py                   # Custom exception
│   └── logger.py                      # Logging setup
├── artifacts/                         # Generated: dataset and baseline results (not in git)
├── logs/                              # Generated: run logs (not in git)
├── design.excalidraw                  # Design diagram
├── main.py                            # Runs the data ingestion pipeline
├── params.yaml                        # Support and contradiction thresholds
├── schema.yaml                        # Data schema (placeholder)
├── requirements.txt                   # Dependencies
├── setup.py                           # Package setup
└── LICENSE
```


## 🛠️ Tech Stack

| Area | Tools |
| --- | --- |
| Language | Python 3.9 |
| NLI model | `cross-encoder/nli-deberta-v3-base` (Hugging Face) |
| Model inference | Sentence-Transformers, Transformers, PyTorch (CPU) |
| Data handling | pandas |
| Configuration | YAML (PyYAML), python-box |
| Type checking at runtime | ensure |
| Saving files | JSON, joblib |
| Logging and errors | Python `logging`, custom exception class |
| Packaging | setuptools |


## ⚙️ Setup

**Requirements:** Python 3.9, Git, and an internet connection for the first run (to download the dataset and model).

**1. Clone the repository**

```bash
git clone https://github.com/shubhams71099next-ui/TrustLens.git
cd TrustLens
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
```

Windows (PowerShell):

```powershell
venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```


**4.Run the data pipeline (Download the dataset)**
 
```bash
python main.py
```

**5. Run the baseline**

```bash
python research/01_baseline.py
```


---



## 🗺️ Roadmap

- [x] **Phase 0: Foundation and baseline**: project structure, logging, config, data ingestion, V1 baseline (73%, 11/15)
- [ ] **Phase 1: Model and dataset research**: compare pretrained NLI models and public datasets, and study the baseline errors
- [ ] **Phase 2: Custom dataset and validation**: 300+ labelled claims, balanced across labels, with extra "not in document" and quantifier cases, schema checks, and train/validation/test splits
- [ ] **Phase 3: Inference pipeline**: claim splitting, evidence search, NLI verification, and the decision step (show, fix, block or hand over to a human)
- [ ] **Phase 4: Fine-tuning and calibration**: fine-tune the best model, calibrate confidence scores, tune thresholds, and compare with the baseline on the same test set
- [ ] **Phase 5: API and demo**: FastAPI service and Streamlit app
- [ ] **Phase 6: End-to-end testing and CI**: integration tests, API tests and GitHub Actions (unit tests are written in every phase)
- [ ] **Phase 7: Deployment and monitoring**: Docker, cloud deployment, and tracking of latency and errors

**Main goal:** reduce false "Supported" verdicts, because telling a user that a wrong claim is correct is the most harmful error.




## 📁 Data

All data is **synthetic or public**. No company or client data is used.



---

## 🥷Author

**Shubham Sonawane**

