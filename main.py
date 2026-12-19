from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from auth import signup, login, create_token, verify_token
from storage import create_tables, get_medications_for_user, save_medication, delete_medication, get_labs_for_user, get_lab_for_user, save_lab_record, save_pet, get_pets_for_user, get_pet, delete_pet, delete_lab, get_medications_for_pet, check_database
from med_refill import MedRefill
from datetime import date
from lab_record import LabRecord
from fastapi.middleware.cors import CORSMiddleware
from demo import reset_demo_account, DEMO_EMAIL
from pet import Pet
from lab_explainer import explain_lab
from fastapi.responses import JSONResponse
import logging
import time
from fastapi import Request


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("health_tracker")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://personal-health-tracker-web.onrender.com",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (time.perf_counter() - start) * 1000
        logger.exception("request method=%s path=%s status=500 duration_ms=%.1f",
                         request.method, request.url.path, duration_ms)
        raise
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info("request method=%s path=%s status=%s duration_ms=%.1f",
                request.method, request.url.path, response.status_code, duration_ms)
    return response

create_tables()

class SignupRequest(BaseModel):
    first_name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class MedicationRequest(BaseModel):
    medication_name: str
    dosage: str
    instructions: str
    last_refill_date: date
    days_per_supply: int
    refills_remaining: int

class LabRequest(BaseModel):
    test_name: str
    value: float
    test_date: date
    reference_low: float
    reference_high: float
    doctor_notes: str

class PetRequest(BaseModel):
    name: str = Field(min_length=1)
    species: str = Field(min_length=1)
    breed: str | None = None
    birth_date: date | None = None
    weight_kg: float | None = None

bearer = HTTPBearer()

@app.get("/")
def home():
    return {"message": "Health tracker API is running"}

@app.post("/signup")
def signup_route(data: SignupRequest):
    if data.email.strip().lower() == DEMO_EMAIL:
        raise HTTPException(status_code=400, detail="This email is reserved for the demo")
    user = signup(data.email, data.password, data.first_name)
    if user is None:
        raise HTTPException(status_code=400, detail="Email already registered")
    return {"user_id": user.user_id, "email": user.email, "first_name": user.first_name}

@app.post("/login")
def login_route(data:LoginRequest):
    user = login(data.email, data.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(user.user_id)
    return {"access_token": token, "token_type": "bearer", "first_name": user.first_name}

@app.post("/demo")
def demo_route():
    user = reset_demo_account()
    token = create_token(user.user_id)
    return {"access_token": token, "token_type": "bearer", "first_name": user.first_name}

def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    payload = verify_token(creds.credentials)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload["user_id"]

@app.get("/medications")
def my_medications(user_id: int = Depends(get_current_user)):
    meds = get_medications_for_user(user_id)
    return [med.to_dict() for med in meds]

@app.post("/medications")
def add_medication(data: MedicationRequest, user_id: int = Depends(get_current_user)):
    med = MedRefill(None, user_id, data.medication_name, data.dosage, data.instructions, data.last_refill_date, data.days_per_supply, data.refills_remaining)
    new_id = save_medication(med)
    med.medication_id = new_id
    return med.to_dict()

@app.delete("/medications/{medication_id}")
def remove_medication(medication_id: int, user_id: int = Depends(get_current_user)):
    deleted = delete_medication(medication_id, user_id)
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Medication not found")
    return {"message": "Medication deleted", "medication_id": medication_id}

@app.get("/labs")
def my_labs(user_id: int = Depends(get_current_user)):
    labs = get_labs_for_user(user_id)
    return [lab.to_dict() for lab in labs]

@app.post("/labs")
def add_labs(data: LabRequest, user_id: int = Depends(get_current_user)):
    lab = LabRecord(None, user_id, data.test_name, data.value, data.test_date, data.reference_low, data.reference_high, data.doctor_notes)
    new_id = save_lab_record(lab)
    lab.lab_id = new_id
    return lab.to_dict()

@app.get("/medications/alerts")
def get_medication_alerts(user_id: int = Depends(get_current_user)):
    meds = get_medications_for_user(user_id)
    today = date.today()
    return [med.to_dict() for med in meds if med.alert_date() <= today]

@app.post("/pets")
def add_pet(data: PetRequest, user_id: int = Depends(get_current_user)):
    pet = Pet(None, user_id, data.name, data.species, data.breed, data.birth_date, data.weight_kg)
    pet.pet_id = save_pet(pet)
    return pet.to_dict()

@app.get("/pets")
def my_pets(user_id: int = Depends(get_current_user)):
    pets = get_pets_for_user(user_id)
    return [pet.to_dict() for pet in pets]

@app.get("/pets/{pet_id}")
def one_pet(pet_id: int, user_id: int = Depends(get_current_user)):
    pet = get_pet(pet_id, user_id)
    if pet is None:
        raise HTTPException(status_code=404, detail="Pet not found")
    return pet.to_dict()

@app.delete("/pets/{pet_id}")
def remove_pet(pet_id: int, user_id: int = Depends(get_current_user)):
    deleted = delete_pet(pet_id, user_id)
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Pet not found")
    return {"message": "Pet deleted", "pet_id": pet_id}

@app.post("/labs/{lab_id}/explain")
def explain_lab_route(lab_id: int, user_id: int = Depends(get_current_user)):
    lab = get_lab_for_user(lab_id, user_id)
    if lab is None:
        raise HTTPException(status_code=404, detail="Lab result not found")
    return explain_lab(lab)

@app.delete("/labs/{lab_id}")
def remove_lab(lab_id: int, user_id: int = Depends(get_current_user)):
    deleted = delete_lab(lab_id, user_id)
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Lab result not found")
    return {"message": "lab deleted", "lab_id":lab_id }

@app.get("/pets/{pet_id}/medications")
def list_pet_medications(pet_id: int, user_id: int = Depends(get_current_user)):
    if get_pet(pet_id, user_id) is None:
        raise HTTPException(status_code=404, detail="Pet not found")
    meds = get_medications_for_pet(pet_id, user_id)
    return [med.to_dict() for med in meds]


@app.post("/pets/{pet_id}/medications")
def add_pet_medication(pet_id: int, data: MedicationRequest, user_id: int = Depends(get_current_user)):
    if get_pet(pet_id, user_id) is None:
        raise HTTPException(status_code=404, detail="Pet not found")
    med = MedRefill(None, user_id, data.medication_name, data.dosage, data.instructions,
                    data.last_refill_date, data.days_per_supply, data.refills_remaining,
                    pet_id=pet_id)
    med.medication_id = save_medication(med)
    return med.to_dict()

@app.get("/health")
def health():
    try:
        check_database()
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "database": "unreachable"},
        )
    return {"status": "ok", "database": "ok"}