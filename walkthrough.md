# Walkthrough: Breast Cancer XGBoost App, from Local Development to Heroku

- **Repository:** https://github.com/rolandlino12/breast-cancer-app
- **Live app:** https://breast-cancer-roland-a34a737f3d1b.herokuapp.com/ (Heroku app `breast-cancer-roland`)

## Phase 1: Local verification
1. **Project files:** all present: `app.py`, `train_model.py`, `test_app.py`, `templates/index.html`, `Breast_Cancer_Data.csv`, `model.pkl`, `requirements.txt`, `Procfile`, `.python-version` (3.13), `.gitignore`, `README.md`, `.github/workflows/deploy.yaml`.
2. **Python:** the system had 3.14.7, which the pinned `pandas==2.2.3` doesn't support. I installed Python 3.13.18 with `uv` and created `.venv` with it (`troubleshooting.md` §3).
3. **Dependencies:** all pinned versions installed. `requirements.txt` unchanged.
4. **XGBoost on macOS:** needed `libomp.dylib`. I used a local-only symlink to scikit-learn's bundled copy (`troubleshooting.md` §4). It isn't part of the Linux or Heroku configuration.
5. **Training** (`python train_model.py`, real output in `training_results.txt`):
   ```
   Training: 512; Testing: 171
   Accuracy: 97.08%
   [[106   5]
    [  0  60]]
   ```
   106 benign correct, 5 benign predicted as malignant, 60 malignant correct, 0 malignant missed. Retraining gives a byte-identical `model.pkl`.
6. **Tests:** `python -m unittest -v` gave **4/4 passed** (`local_test_log.txt`).
7. **Local Flask:** `/health` returns `{"status":"ok"}`. All 1s give Benign, all 10s give Malignant, and an out-of-range value returns HTTP 400.

## Phase 2: Preparing for publication
- Updated the logs with real results and kept the original error logs (`initial_environment_error.txt`, `dependency_install_log.txt`, `original_local_test_error.txt`).
- Extended `.gitignore` (virtual env, caches, `.env*`, `.netrc`, keys, credentials, temporary files).
- Scanned all files for secrets: none found. The workflow reads `HEROKU_API_KEY` from GitHub Secrets.

## Phase 3: GitHub
- `git init`, author `rolandlino12 <rolandlino12@users.noreply.github.com>`.
- Commit `82147b2` "Initial commit - Breast Cancer Classification MLOps Project" (19 files), branch `main`, pushed to `origin`. Authentication used existing macOS Keychain credentials.
- First workflow run: **test** passed. **deploy** failed because the Heroku secret and app weren't set up yet.

## Phase 4: Heroku deployment
1. Added the GitHub secret `HEROKU_API_KEY` and the variable `HEROKU_APP_NAME = breast-cancer-roland`.
2. The deploy then failed with `No such app as breast-cancer-roland.` / `Process completed with exit code 128.`
3. **Fix:** recreated the Heroku app with the exact name in `HEROKU_APP_NAME` and re-ran the failed job (`troubleshooting.md` §5).
4. **Result for commit `82147b2`:**

| Job | Result | Duration |
|---|---|---|
| test | Passed | 35 s |
| deploy | Passed | 2 min 10 s |
| **Workflow** | **Success** | 2 min 18 s (reported total) |

## Phase 5: Production testing
| Test | Result |
|---|---|
| Home page | Displays all nine input fields (browser) |
| All nine inputs = 1 | **Benign** ✅ (browser) |
| All nine inputs = 10 | **Malignant** ✅ (browser) |
| `GET /health` | `{"status":"ok"}`, HTTP 200 (curl) |

## Remaining non-blocking items
- Node.js 20 deprecation warning for `actions/checkout@v4`. The workflow still succeeds (`troubleshooting.md` §6).
- `xgboost` on Linux also installs the unused `nvidia-nccl-cu12` package. The deployment succeeded anyway.

## How to rerun locally
```bash
source .venv/bin/activate
python train_model.py
python -m unittest -v
flask --app app run
```
