# Disclosure note

**What the agent did.** (Claude)
- Loaded the MLIT file, reproduced my checkpoint numbers, and found and counted the data problems.
- Tested which models and filters worked.
- Wrote the first drafts of `model.ipynb`, `app.py`, the model card, the data note and the verification log.

**What I did.**
- Chose the decision (an agent setting an asking price before any offer), the grain, the target and its exclusions, the time split, both baselines, RMSE as the headline, and the 10% line where a miss would change the price.
- Found the MLIT Real Estate Information Library data and downloaded the Tokyo pre-owned condo file for 2019 Q1–2026 Q2.
- Found and fixed a version problem: the deployed model failed to load because the requirements file was pinned to scikit-learn 1.9.1, while my environment had 1.10.0. I re-ran the notebook under 1.10.0 and pinned my actual package versions.
- Tested the app against the model card: the Nerima 3LDK case (¥56.3M ± ¥10.9M) and the numbers on all three tabs.
- Deployed the app on Streamlit Community Cloud.

**Where I overrode it.**
- Claude's first version used gradient boosting with a target-encoded station feature. It scored better (RMSE ¥23.9M against ¥28.5M), but it went beyond what we covered in class and I wasn't fully understanding it. I had it rebuild the model with the class tools (a pipeline with `OneHotEncoder`, `LinearRegression` and `RandomForestRegressor`)
- Its `requirements.txt` pinned versions that didn't match my environment. I replaced them with the versions I actually ran.

**Where it was wrong.**
- Its first linear model crashed, because about 380 rows have no coverage or floor area ratio. The final version drops those rows in cleaning (step 5) instead of filling them in.
