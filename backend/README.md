# DeepGuard FastAPI backend

## Local run
From the repository root:

```bash
python -m pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

The model is loaded lazily from:
`models/deepfake_efficientnet_100k_best.keras`

Set `DEEPGUARD_MODEL_PATH` to override the model location.

## Render deployment
Root directory: repository root.

Build command:
`pip install -r backend/requirements.txt`

Start command:
`uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

Set `FRONTEND_ORIGINS` to your Vercel URL.
