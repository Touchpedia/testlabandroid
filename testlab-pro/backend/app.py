from fastapi import FastAPI
from backend.device_manager_patch import list_devices

def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/health")
    def health():
        return "ok"

    @app.get("/devices")
    def devices():
        try:
            return list_devices()
        except Exception as e:
            return {"error": str(e)}

    return app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=8000)
