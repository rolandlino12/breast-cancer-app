# Breast Cancer Classification: XGBoost · Flask · GitHub Actions · Heroku

An MLOps assignment. An **XGBoost** classifier predicts whether a breast tumour is **benign** or **malignant** from nine cytology scores. The model is served by a **Flask** web app, tested and deployed by **GitHub Actions**, and hosted on **Heroku**.

> Educational demonstration only. Not for clinical diagnosis. Do not enter identifying patient information.

## Dataset
- UCI Breast Cancer Wisconsin (Original): https://archive.ics.uci.edu/dataset/15/breast+cancer+wisconsin+original
- `Breast_Cancer_Data.csv` is the original headerless file: 699 records, 683 after dropping rows with missing `Bare_Nuclei` (`?`). The ID column is excluded.
- Features (each scored 1–10): Clump Thickness, Uniformity of Cell Size, Uniformity of Cell Shape, Marginal Adhesion, Single Epithelial Cell Size, Bare Nuclei, Bland Chromatin, Normal Nucleoli, Mitoses.
- Target: `2` (benign) maps to `0`, and `4` (malignant) maps to `1`.

## Model results
Stratified 75/25 train/test split with `random_state=42`, using `XGBClassifier(random_state=42, n_jobs=1, eval_metric='logloss')`.
Actual output of `python train_model.py` (see `training_results.txt`):

```
Training: 512; Testing: 171
Accuracy: 97.08%
[[106   5]
 [  0  60]]
```

|                     | Predicted benign | Predicted malignant |
|---------------------|-----------------:|--------------------:|
| **Actual benign**    | 106 | 5 |
| **Actual malignant** | 0   | 60 |

No malignant cases were missed (0 false negatives). 5 benign cases were flagged as malignant.

## Project structure
```
app.py                       Flask app (/, /predict, /health)
train_model.py               Trains XGBoost and writes model.pkl
test_app.py                  unittest suite (4 tests)
model.pkl                    Trained model (committed and deployed)
Breast_Cancer_Data.csv       Dataset
templates/index.html         Web form
requirements.txt             Pinned dependencies
Procfile                     Heroku start command (gunicorn)
.python-version              Python 3.13 (used by Heroku and as the local reference)
.github/workflows/deploy.yaml  CI tests, then deploy to Heroku
training_results.txt         Latest real training output
local_test_log.txt           Latest real local test output
troubleshooting.md           Errors encountered and their fixes
walkthrough.md               Local verification walkthrough
initial_environment_error.txt, dependency_install_log.txt, original_local_test_error.txt   Original error logs
```

## Requirements
- **Python 3.13** (verified locally with 3.13.18). Python 3.14 is **not** supported by the pinned `pandas==2.2.3`.
- Packages: Flask 3.1.2, gunicorn 23.0.0, pandas 2.2.3, numpy 2.3.5, scikit-learn 1.8.0, xgboost 3.1.3.
- macOS only: XGBoost needs OpenMP. Run `brew install libomp` (see `troubleshooting.md` §4 for a workaround without Homebrew).

## Local installation
```sh
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python train_model.py              # retrains and rewrites model.pkl
```
If Python 3.13 isn't installed, see `troubleshooting.md` §3 (uv, python.org, Homebrew or pyenv).

## Running locally
```sh
flask --app app run                # or: python app.py
```
Open http://127.0.0.1:5000 and enter nine scores from 1 to 10.
Quick checks: all scores 1 give **Benign**; all scores 10 give **Malignant**. `GET /health` returns `{"status":"ok"}`. An out-of-range or non-integer value returns HTTP 400.

## Testing
```sh
python -m unittest -v
```
The suite covers the home page, health check, benign and malignant predictions, and invalid input (missing, out-of-range or decimal values). Latest local run: **4 tests, all passed** (`local_test_log.txt`).

## CI/CD and Heroku deployment
`.github/workflows/deploy.yaml` runs on pushes and PRs to `main`, and can also be started manually:
1. **test** (ubuntu-latest, Python 3.13): install requirements, run the tests, retrain, run the tests again.
2. **deploy** (only on `main`, and only if `test` passes): push the repository to Heroku Git with `HEROKU_API_KEY`. Heroku installs `requirements.txt`, reads `.python-version` (3.13) and starts `gunicorn` from the `Procfile`.

Setup steps:
1. Create an empty GitHub repository (e.g. `breast-cancer-app`) and a Heroku app that uses the Python buildpack.
2. In GitHub, open **Settings → Secrets and variables → Actions** and add:
   - Secret `HEROKU_API_KEY` (from `heroku auth:token` or your Heroku account settings). Never commit it.
   - Variable `HEROKU_APP_NAME` (the exact Heroku app name).
3. Push:
   ```sh
   git init
   git add .
   git commit -m "Breast cancer XGBoost app"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/breast-cancer-app.git
   git push -u origin main
   ```
4. Watch the **Actions** tab. Then open the Heroku app URL and test the benign and malignant inputs.
5. If anything fails, check the Actions logs and `heroku logs --tail --app YOUR_APP_NAME`. See `troubleshooting.md`.

## Known issues
- **Heroku slug size:** on Linux, `xgboost` 3.x also installs `nvidia-nccl-cu12`, a large GPU library this app doesn't use. This can push the Heroku slug close to or over its size limit. If the build fails for that reason, replace `xgboost==3.1.3` with `xgboost-cpu==3.1.3` in `requirements.txt`. It is the same XGBoost algorithm and API, built without GPU support.

## Verification status
- Verified locally on macOS 14.4 (arm64) with Python 3.13.18: dependencies installed, model retrained (97.08%), 4/4 tests passed, Flask app tested in the browser.
- Not yet pushed to GitHub or deployed to Heroku.
