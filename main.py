import os
import requests
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware # <-- NEW IMPORT
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv

# --- Configuration ---
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
OLLAMA_URL = "http://localhost:11434/api/generate"

if not SUPABASE_URL or not SUPABASE_KEY:
    raise Exception("Missing Supabase credentials. Check your .env file.")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
app = FastAPI()
security = HTTPBearer()

# --- NEW: Add CORS middleware ---
# This allows your HTML file to talk to the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, you should restrict this to your frontend's URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models for Request Bodies ---
class SignupRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class JokeRequest(BaseModel):
    problem: str

# --- Helper Functions ---
def get_user_from_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        user = supabase.auth.get_user(token)
        if user is None or user.user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user.user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

# --- API Endpoints ---
@app.post("/signup")
def signup(request: SignupRequest):
    try:
        response = supabase.auth.sign_up({"email": request.email, "password": request.password})
        return {"message": "Signup successful. Please check your email to verify.", "user": response.user}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/login")
def login(request: LoginRequest):
    try:
        response = supabase.auth.sign_in_with_password({"email": request.email, "password": request.password})
        return {"access_token": response.session.access_token, "token_type": "bearer"}
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

@app.post("/joke")
def create_joke(request: JokeRequest, user: dict = Depends(get_user_from_token)):
    """Generates a joke from Ollama and saves it to the database."""
    try:
        prompt = f"""
        You are Nova AI, a deeply sarcastic and witty AI. Your purpose is to use dark humor to snap people out of their emotional spirals.
        A user is feeling down because of: "{request.problem}".
        Generate a single, short, brutally funny, and slightly dark joke about this situation. Do not offer any advice or sympathy. Just the joke.
        """
        ollama_payload = {"model": "ALIENTELLIGENCE/humorbot:latest", "prompt": prompt, "stream": False}
        ollama_response = requests.post(OLLAMA_URL, json=ollama_payload)
        ollama_response.raise_for_status()
        joke = ollama_response.json().get("response", "The local brain is empty.").strip()

        data_to_insert = {
            "user_id": user.id,
            "user_problem": request.problem,
            "generated_joke": joke
        }
        supabase.table("joke_history").insert(data_to_insert).execute()

        return {"problem": request.problem, "joke": joke}

    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Failed to connect to Ollama: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An internal error occurred: {e}")

@app.get("/history")
def get_history(user: dict = Depends(get_user_from_token)):
    """Retrieves the joke history for the logged-in user."""
    try:
        response = supabase.table("joke_history").select("*").eq("user_id", user.id).order("created_at", desc=True).execute()
        return {"history": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {e}")