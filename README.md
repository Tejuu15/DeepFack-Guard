---
title: DeepGuard Inference API
emoji: 🛡️
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# DeepGuard — FastAPI inference service

This Docker Space exposes the DeepGuard EfficientNet-B0 image classifier through FastAPI.

- `GET /` — service status
- `GET /health` — checks whether the trained model file is present
- `POST /predict` — multipart upload field named `file`; accepts JPG, PNG, WEBP up to 10 MB

The model is loaded lazily on the first prediction request. It uses the same RGB conversion, 224×224 resize, float32 preprocessing and REAL-probability threshold (0.48) as the original Streamlit predictor.

The React/Vite frontend lives in `frontend/` and is deployed separately on Vercel.
