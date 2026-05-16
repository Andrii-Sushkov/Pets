from fastapi import FastAPI, APIRouter, Depends, Request
from pathlib import Path
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, Session, sessionmaker
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

DATABASE_URL = "sqlite:///./pets.db"
engine = create_engine(DATABASE_URL)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

class Pet(Base):
    __tablename__ = "pets"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    breed = Column(String)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class PetSchema(BaseModel):
    name: str
    age: int
    breed: str

pet_router = APIRouter(prefix="/pets")

@pet_router.get("/")
def get_pets(db: Session = Depends(get_db)):
    return db.query(Pet).all()

@pet_router.post("/add")
def create_pet(pet: PetSchema, db: Session = Depends(get_db)):
    new_pet = Pet(name=pet.name, age=pet.age, breed=pet.breed)
    db.add(new_pet)
    db.commit()
    db.refresh(new_pet)
    return new_pet

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    all_pets = db.query(Pet).all()
    return templates.TemplateResponse(request=request,name="index.html", context={"request": request, "pets": all_pets})

@pet_router.delete("/delete/{pet_id}")
def delete_pet(pet_id: int, db: Session = Depends(get_db)):
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if pet:
        db.delete(pet)
        db.commit()
        return {"message": f"Тварину з ID {pet_id} видалено"}
    return {"error": "Тварину не знайдено"}

app.include_router(pet_router)