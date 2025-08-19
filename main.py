from fastapi import FastAPI
import uvicorn

app = FastAPI(title="DevSkyy Clean Start", version="1.0.0")

@app.get("/")
def read_root():
    return {"message": "DevSkyy Platform - Clean Start", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "All systems operational"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)