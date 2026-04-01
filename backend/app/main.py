from fastapi import FastAPI

app = FastAPI(title="Budget Platform API")

@app.get("/health")
def health_check():
    return {"status": "ok"}
