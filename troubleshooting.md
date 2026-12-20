# Troubleshooting

Errors I hit while setting the project up, and how I fixed them. The original error output is kept unchanged in these files:

| File | Contents |
|---|---|
| `initial_environment_error.txt` | First test run, with no dependencies installed (`No module named 'pandas'`) |
| `dependency_install_log.txt` | pip failing in a sandbox with no network (`No matching distribution found for Flask==3.1.2`) |
| `original_local_test_error.txt` | Original contents of `local_test_log.txt` before it was replaced (`No module named 'flask'`) |

---

## 1. `ModuleNotFoundError: No module named 'pandas'` / `'flask'`
**Where:** first test runs (`initial_environment_error.txt`, `original_local_test_error.txt`)
**Cause:** tests were run before installing the packages in `requirements.txt`.
**Fix:** create and activate a virtual environment, then run `pip install -r requirements.txt`.

## 2. `No matching distribution found for Flask==3.1.2`
**Where:** `dependency_install_log.txt` (earlier sandbox environment)
**Cause:** that environment had no network access, so pip couldn't download any package.
**Fix:** install on a machine that has internet access. This worked on the local Mac.

## 3. `No matching distribution found for pandas==2.2.3` (local Mac)
**Cause:** the Mac's default Python was **3.14.7**, and pandas 2.2.3 has no 3.14 build. The project targets **3.13** (`.python-version` and the GitHub Actions workflow).
**Fix (pinned versions unchanged):** installed Python 3.13 with [uv](https://docs.astral.sh/uv/):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
~/.local/bin/uv python install 3.13
~/.local/bin/uv venv .venv --python 3.13
~/.local/bin/uv pip install --python .venv/bin/python -r requirements.txt
```
Alternatives: python.org installer, `brew install python@3.13` or `pyenv install 3.13`.

## 4. `XGBoostError: XGBoost Library (libxgboost.dylib) could not be loaded … libomp.dylib` (macOS only)
**Cause:** on macOS, XGBoost needs the OpenMP runtime (`libomp.dylib`). It isn't part of macOS, and Homebrew wasn't installed.
**Standard fix:** `brew install libomp`.
**Fix used here (no Homebrew):** scikit-learn's macOS wheel already includes `libomp.dylib`. I symlinked it into the uv Python `lib/` folder, which XGBoost already searches:
```bash
ln -sf "$PWD/.venv/lib/python3.13/site-packages/sklearn/.dylibs/libomp.dylib" \
  ~/.local/share/uv/python/cpython-3.13.18-macos-aarch64-none/lib/libomp.dylib
```
> **This workaround is for the local Mac only.** It lives outside the repository and is **not** part of `requirements.txt`, `Procfile`, `.python-version` or `.github/workflows/deploy.yaml`. GitHub Actions (Ubuntu) and Heroku (Linux) use the system `libgomp`, so nothing is needed there. If you recreate `.venv`, re-create the symlink, since it points into `.venv`.

---

## Deployment checklist (if GitHub Actions or Heroku fails)
- GitHub secret `HEROKU_API_KEY` and variable `HEROKU_APP_NAME` exist and are correct.
- The Heroku app uses the Python buildpack. Python 3.13 is selected through `.python-version`.
- Slug size: on Linux, `xgboost` also installs `nvidia-nccl-cu12` (a large GPU library). If the build fails because the slug is too large, see the README's Known issues section.
- Read the logs: GitHub Actions job logs and `heroku logs --tail --app YOUR_APP_NAME`.
