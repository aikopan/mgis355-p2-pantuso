# MGIS 355 Project 2: Tokyo condo starting price

A random forest that gives a Tokyo real estate agent a starting asking price for one pre-owned condo in the 23 wards. It is trained on real MLIT sale prices, 2019–2025.

- **App:** https://mgis355-p2-pantuso.streamlit.app
- **Video:** https://drive.google.com/file/d/1zhEMPg3zW1MYNpLrsbvontlLRIZiHvmC/view?usp=sharing 
- **Author:** Aiko Pantuso

## Files
| File | What it is |
|---|---|
| `app.py` | Streamlit app. Loads the model and never retrains. |
| `model.ipynb` | Load, check, split, fit, evaluate. Saves the files below. |
| `model.joblib` | The trained random forest the app loads. |
| `model_info.json` | Scores, valid input values and the rule-of-thumb table, used by the app. |
| `data/Tokyo_20191_20262.csv` | The MLIT export (Shift-JIS). |
| `data/test_results.csv` | 2025 test predictions, written by the notebook and used by the app. |
| `model_card.md`, `data.md`, `verification.md`, `disclosure.md` | The write-ups. |

## Run it
```
pip install -r requirements.txt matplotlib jupyter
jupyter notebook model.ipynb     # run all: about 5–15 minutes, the forests are the slow part
streamlit run app.py
```
The saved model only loads under the scikit-learn version that saved it. The notebook prints its version in step 1, and `requirements.txt` must pin the same one.
