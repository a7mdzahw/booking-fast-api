from fastapi import FastAPI

# import Routers
from routers.room_router import room_router
from routers.user_router import user_router
from routers.reservation_router import reservation_router

app = FastAPI()

app.include_router(room_router)
app.include_router(user_router)
app.include_router(reservation_router)


@app.get("/")
def read_root():
    return {"message": "Hello World"}
