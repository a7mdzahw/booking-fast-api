from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# import Routers
from routers.room_router import room_router
from routers.user_router import user_router
from routers.reservation_router import reservation_router

from dotenv import load_dotenv
load_dotenv()

app = FastAPI(prefix="/api/v1",   swagger_ui_parameters={
    "persistAuthorization": True
})

# allow all origins, credentials, methods, and headers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(room_router)
app.include_router(user_router)
app.include_router(reservation_router)


@app.get("/")
def read_root():
    return {"message": "Hello World"}
