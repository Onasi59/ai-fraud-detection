from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.predict import router as predict_router
from routes.history import router as history_router
from routes.stats import router as stats_router

app = FastAPI(title="AI Fraud Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict_router)
app.include_router(history_router)
app.include_router(stats_router)


@app.get("/")
def root():
    return {"message": "AI Fraud Detection API is running"}