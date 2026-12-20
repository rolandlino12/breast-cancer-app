# Local Verification – Breast Cancer XGBoost App

## 1. Project files
All present: `app.py`, `train_model.py`, `test_app.py`, `templates/index.html`, `Breast_Cancer_Data.csv`, `model.pkl`, `requirements.txt`, `Procfile`, `.python-version` (3.13), `.gitignore`, `README.md`, `.github/workflows/deploy.yaml`, plus the earlier log files.

## 2–4. Environment
| Item | Value |
|---|---|
| Python on the system | 3.14.7 |
| Python in `.venv` | 3.13.18 (matches `.python-version` and CI) |
| Dependencies | All pinned versions installed, `requirements.txt` unchanged |

## 5–6. Training results (`python train_model.py`)
```
Training: 512; Testing: 171
Accuracy: 97.08%
[[106   5]
 [  0  60]]
```
- 106 benign correct, 5 benign predicted as malignant (false positives)
- 60 malignant correct, 0 malignant missed (no false negatives)

## 7. Tests
`python -m unittest -v test_app` → **4/4 passed** (home, health, prediction, invalid input).

## 8–9. Flask app running locally
- `GET /health` → `{"status":"ok"}`
- Every feature set to 1 → **Benign**; every feature set to 10 → **Malignant**
- Out-of-range input (11) → HTTP **400** with an error message
- App opened in the browser at http://127.0.0.1:5000

## 10. Errors and how they were fixed
| # | Error | Cause | Fix |
|---|---|---|---|
| 1 | `No matching distribution found for pandas==2.2.3` | The system Python is 3.14, and pandas 2.2.3 has no 3.14 build | Installed `uv` and used it to install Python 3.13.18. Rebuilt `.venv` with 3.13. Requirements unchanged. |
| 2 | `XGBoostError: libomp.dylib could not be loaded` | XGBoost on macOS needs the OpenMP runtime, and Homebrew isn't installed | Linked scikit-learn's bundled `libomp.dylib` into the uv Python `lib/` folder, which XGBoost already searches. |
| 3 | (Earlier `initial_environment_error.txt`) `No module named 'pandas'` | Dependencies weren't installed | Fixed by step 4 |

> [!NOTE]
> Fix #2 only affects this Mac. GitHub Actions (ubuntu) and Heroku come with libgomp, so they need no change. On another Mac, `brew install libomp` is the standard fix.

## How to rerun
```bash
source .venv/bin/activate
python train_model.py
python -m unittest -v
flask --app app run
```
