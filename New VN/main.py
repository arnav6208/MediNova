from fastapi import FastAPI, HTTPException, Depends, status, Request, Form, File, UploadFile
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
import os
from datetime import datetime, timedelta
import json
import uuid

from database import get_db, engine
from models import Base
from schemas import *
from auth import auth_service, get_current_user, get_current_admin_user
from services import *

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MediNova Healthcare API",
    description="Backend API for MediNova Smart Healthcare Application",
    version="3.1.9"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main HTML file"""
    return FileResponse("front_ver_3.1.9.html")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Authentication endpoints
@app.post("/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """User registration"""
    return await auth_service.register_user(user_data, db)

@app.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """User login"""
    return await auth_service.authenticate_user(credentials, db)

@app.post("/auth/verify-otp")
async def verify_otp(otp_data: OTPVerify, db: Session = Depends(get_db)):
    """Verify OTP for user authentication"""
    return await auth_service.verify_otp(otp_data, db)

@app.post("/auth/resend-otp")
async def resend_otp(email: str = Form(...), db: Session = Depends(get_db)):
    """Resend OTP to user email"""
    return await auth_service.resend_otp(email, db)

@app.post("/auth/refresh")
async def refresh_token(refresh_token: str = Form(...)):
    """Refresh access token"""
    return await auth_service.refresh_token(refresh_token)

@app.post("/auth/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """User logout"""
    return await auth_service.logout_user(credentials.credentials)

# User management
@app.get("/users/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user information"""
    return current_user

@app.put("/users/me", response_model=UserResponse)
async def update_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user information"""
    return await user_service.update_user(current_user.id, user_update, db)

@app.delete("/users/me")
async def delete_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete current user account"""
    return await user_service.delete_user(current_user.id, db)

# Appointments
@app.post("/appointments", response_model=AppointmentResponse)
async def create_appointment(
    appointment: AppointmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new appointment"""
    return await appointment_service.create_appointment(appointment, current_user.id, db)

@app.get("/appointments", response_model=List[AppointmentResponse])
async def get_appointments(
    current_user: User = Depends(get_current_user),
    specialty: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get user appointments with optional filters"""
    return await appointment_service.get_user_appointments(
        current_user.id, db, specialty, start_date, end_date
    )

@app.get("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific appointment"""
    return await appointment_service.get_appointment(appointment_id, current_user.id, db)

@app.put("/appointments/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: int,
    appointment_update: AppointmentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update appointment"""
    return await appointment_service.update_appointment(
        appointment_id, appointment_update, current_user.id, db
    )

@app.delete("/appointments/{appointment_id}")
async def delete_appointment(
    appointment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete appointment"""
    return await appointment_service.delete_appointment(appointment_id, current_user.id, db)

@app.get("/appointments/reminders/upcoming")
async def get_upcoming_reminders(
    current_user: User = Depends(get_current_user),
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """Get upcoming appointment reminders"""
    return await appointment_service.get_upcoming_reminders(current_user.id, db, hours)

# Symptom Checker
@app.post("/symptoms/check", response_model=SymptomAnalysisResponse)
async def check_symptoms(
    symptoms: SymptomCheckRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze symptoms and provide recommendations"""
    return await symptom_service.analyze_symptoms(symptoms, current_user.id, db)

@app.post("/symptoms/log", response_model=SymptomLogResponse)
async def log_symptoms(
    symptom_log: SymptomLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Log user symptoms"""
    return await symptom_service.log_symptoms(symptom_log, current_user.id, db)

@app.get("/symptoms/history", response_model=List[SymptomLogResponse])
async def get_symptom_history(
    current_user: User = Depends(get_current_user),
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get user symptom history"""
    return await symptom_service.get_symptom_history(
        current_user.id, start_date, end_date, db
    )

# Health Records
@app.post("/records", response_model=HealthRecordResponse)
async def create_health_record(
    record: HealthRecordCreate,
    file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new health record"""
    return await record_service.create_health_record(record, file, current_user.id, db)

@app.get("/records", response_model=List[HealthRecordResponse])
async def get_health_records(
    current_user: User = Depends(get_current_user),
    tag: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get user health records with optional filters"""
    return await record_service.get_user_records(
        current_user.id, tag, start_date, end_date, db
    )

@app.get("/records/{record_id}", response_model=HealthRecordResponse)
async def get_health_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific health record"""
    return await record_service.get_health_record(record_id, current_user.id, db)

@app.put("/records/{record_id}", response_model=HealthRecordResponse)
async def update_health_record(
    record_id: int,
    record_update: HealthRecordUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update health record"""
    return await record_service.update_health_record(
        record_id, record_update, current_user.id, db
    )

@app.delete("/records/{record_id}")
async def delete_health_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete health record"""
    return await record_service.delete_health_record(record_id, current_user.id, db)

@app.get("/records/{record_id}/download")
async def download_health_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download health record file"""
    return await record_service.download_record_file(record_id, current_user.id, db)

# Medications
@app.post("/medications", response_model=MedicationResponse)
async def create_medication(
    medication: MedicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new medication record"""
    return await medication_service.create_medication(medication, current_user.id, db)

@app.get("/medications", response_model=List[MedicationResponse])
async def get_medications(
    current_user: User = Depends(get_current_user),
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get user medications"""
    return await medication_service.get_user_medications(current_user.id, active_only, db)

@app.put("/medications/{medication_id}", response_model=MedicationResponse)
async def update_medication(
    medication_id: int,
    medication_update: MedicationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update medication"""
    return await medication_service.update_medication(
        medication_id, medication_update, current_user.id, db
    )

@app.delete("/medications/{medication_id}")
async def delete_medication(
    medication_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete medication"""
    return await medication_service.delete_medication(medication_id, current_user.id, db)

# Emergency Services
@app.post("/emergency/contacts", response_model=EmergencyContactResponse)
async def create_emergency_contact(
    contact: EmergencyContactCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create emergency contact"""
    return await emergency_service.create_contact(contact, current_user.id, db)

@app.get("/emergency/contacts", response_model=List[EmergencyContactResponse])
async def get_emergency_contacts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user emergency contacts"""
    return await emergency_service.get_user_contacts(current_user.id, db)

@app.delete("/emergency/contacts/{contact_id}")
async def delete_emergency_contact(
    contact_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete emergency contact"""
    return await emergency_service.delete_contact(contact_id, current_user.id, db)

@app.post("/emergency/sos")
async def trigger_sos(
    sos_data: SOSRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Trigger SOS emergency response"""
    return await emergency_service.trigger_sos(sos_data, current_user.id, db)

@app.get("/emergency/hospitals/nearby")
async def find_nearby_hospitals(
    latitude: float,
    longitude: float,
    radius_km: float = 10.0
):
    """Find nearby hospitals"""
    return await emergency_service.find_nearby_hospitals(latitude, longitude, radius_km)

# Mental Health & Wellness
@app.post("/wellness/mood", response_model=MoodLogResponse)
async def log_mood(
    mood_data: MoodLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Log user mood"""
    return await wellness_service.log_mood(mood_data, current_user.id, db)

@app.get("/wellness/mood/history", response_model=List[MoodLogResponse])
async def get_mood_history(
    current_user: User = Depends(get_current_user),
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get user mood history"""
    return await wellness_service.get_mood_history(current_user.id, days, db)

@app.post("/wellness/breathing/start")
async def start_breathing_exercise(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start breathing exercise session"""
    return await wellness_service.start_breathing_session(current_user.id, db)

# Community & Education
@app.post("/community/questions", response_model=QuestionResponse)
async def post_question(
    question: QuestionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Post a community question"""
    return await community_service.post_question(question, current_user.id, db)

@app.get("/community/questions", response_model=List[QuestionResponse])
async def get_questions(
    category: Optional[str] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get community questions"""
    return await community_service.get_questions(category, limit, db)

@app.post("/community/questions/{question_id}/answers", response_model=AnswerResponse)
async def post_answer(
    question_id: int,
    answer: AnswerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Post answer to a question"""
    return await community_service.post_answer(question_id, answer, current_user.id, db)

# Customization & Personalization
@app.post("/customization/conditions")
async def save_health_conditions(
    conditions: HealthConditionsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save user health conditions for personalization"""
    return await customization_service.save_health_conditions(conditions, current_user.id, db)

@app.get("/customization/conditions")
async def get_health_conditions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user health conditions"""
    return await customization_service.get_health_conditions(current_user.id, db)

@app.get("/customization/services/personalized")
async def get_personalized_services(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get personalized health services based on user conditions"""
    return await customization_service.get_personalized_services(current_user.id, db)

# Dashboard & Analytics
@app.get("/dashboard/summary")
async def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard summary data"""
    return await dashboard_service.get_summary(current_user.id, db)

@app.get("/dashboard/health-trends")
async def get_health_trends(
    current_user: User = Depends(get_current_user),
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get health trends data"""
    return await dashboard_service.get_health_trends(current_user.id, days, db)

@app.post("/dashboard/export")
async def export_health_data(
    export_request: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export user health data"""
    return await dashboard_service.export_health_data(export_request, current_user.id, db)

# Feedback & Contact
@app.post("/feedback")
async def submit_feedback(
    feedback: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit user feedback"""
    return await feedback_service.submit_feedback(feedback, current_user.id, db)

# Admin endpoints (protected)
@app.get("/admin/users", response_model=List[UserResponse])
async def get_all_users(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    return await admin_service.get_all_users(db)

@app.get("/admin/stats")
async def get_admin_stats(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """Get admin statistics (admin only)"""
    return await admin_service.get_system_stats(db)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
