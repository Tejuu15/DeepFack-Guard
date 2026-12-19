# DeepGuard: Vercel frontend + FastAPI inference API

The migration is isolated on branch `vercel-fastapi-migration`. The existing Streamlit app remains at `src/app.py` and is not replaced.

## Architecture

- React/Vite frontend: deploy the `frontend` directory on Vercel.
- FastAPI inference API: deploy the repository root as a Python web service on Render.
- Model: `models/deepfake_efficientnet_100k_best.keras`.
- Inference: same OpenCV BGR decode, BGR-to-RGB conversion, 224x224 resize, float32 input, REAL-probability output, and 0.48 threshold as the current Streamlit predictor.

## Deploy the API on Render

Use the repository `Tejuu15/DeepFack-Guard` and branch `vercel-fastapi-migration`.

- Runtime: Python
- Root directory: repository root
- Build command: `pip install -r backend/requirements.txt`
- Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`
- Python version: `3.13.5` (also pinned in root `.python-version`)
- Environment variable: `FRONTEND_ORIGINS` = the Vercel frontend URL

The Render blueprint selects the 1 CPU / 2 GB RAM Standard plan. Render currently lists this plan at $25/month. The free web service has 512 MB RAM and is not a suitable initial choice for a TensorFlow service. Review the plan and price in Render before provisioning; do not deploy a paid service unless you approve the cost.

## Deploy the frontend on Vercel

Import the same GitHub repository and select branch `vercel-fastapi-migration`.

- Framework preset: Vite
- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Environment variable: `VITE_API_URL` = the deployed Render API base URL (no trailing slash)

After Vercel gives you the frontend URL, set Render's `FRONTEND_ORIGINS` to that exact URL and redeploy the API.

## Local test

Terminal 1, from repository root:

```powershell
python -m pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
cd frontend
npm install
$env:VITE_API_URL="http://127.0.0.1:8000"
npm run dev
```

Open the Vite URL shown in Terminal 2. Check `http://127.0.0.1:8000/health`; it should report `model_file_present: true`.

## API contract

- `GET /` service status
- `GET /health` model file availability
- `POST /predict` multipart field named `file`, accepts JPG/JPEG, PNG, WEBP up to 10 MB

Prediction JSON includes `result`, `real_probability`, `fake_probability`, `confidence`, and `threshold`.

## Important

The model's reported output is the probability of REAL. REAL probability >= 0.48 gives REAL; below 0.48 gives DEEPFAKE. The reported model performance on the existing test set is not a guarantee for all image domains. The API performs image classification only; it does not yet perform video frame extraction.
