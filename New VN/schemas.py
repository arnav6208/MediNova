from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from enum import Enum

# Enums
class AppointmentMode(str, Enum):
    IN_PERSON = "In-Person"
    TELECONSULTATION = "Teleconsultation"

class AppointmentStatus(str, Enum):
    SCHEDULED = "Scheduled"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

class SymptomSeverity(str, Enum):
    MILD = "Mild"
    MODERATE = "Moderate"
    SEVERE = "Severe"

class MoodType(str, Enum):
    HAPPY = "Happy"
    SAD = "Sad"
    ANXIOUS = "Anxious"
    NEUTRAL = "Neutral"
    TIRED = "Tired"
    ANGRY = "Angry"

# Base schemas
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }

# User schemas
class UserBase(BaseSchema):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)
    password_confirm: str

    @validator('password_confirm')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v

class UserLogin(BaseSchema):
    email: EmailStr
    password: str

class UserUpdate(BaseSchema):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None

class UserResponse(UserBase):
    id: int
    uuid: str
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

# Authentication schemas
class TokenResponse(BaseSchema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class OTPVerify(BaseSchema):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)

class RefreshTokenRequest(BaseSchema):
    refresh_token: str

# Appointment schemas
class AppointmentBase(BaseSchema):
    patient_name: str = Field(..., min_length=1, max_length=255)
    doctor_name: Optional[str] = None
    hospital_name: Optional[str] = None
    specialty: str = Field(..., min_length=1, max_length=100)
    appointment_date: datetime
    mode: AppointmentMode = AppointmentMode.IN_PERSON
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseSchema):
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
    hospital_name: Optional[str] = None
    specialty: Optional[str] = None
    appointment_date: Optional[datetime] = None
    mode: Optional[AppointmentMode] = None
    status: Optional[AppointmentStatus] = None
    notes: Optional[str] = None

class AppointmentResponse(AppointmentBase):
    id: int
    user_id: int
    status: AppointmentStatus
    created_at: datetime
    updated_at: Optional[datetime] = None

# Health Record schemas
class HealthRecordBase(BaseSchema):
    title: str = Field(..., min_length=1, max_length=255)
    tag: Optional[str] = None
    description: Optional[str] = None
    record_date: Optional[date] = None

class HealthRecordCreate(HealthRecordBase):
    pass

class HealthRecordUpdate(BaseSchema):
    title: Optional[str] = None
    tag: Optional[str] = None
    description: Optional[str] = None
    record_date: Optional[date] = None

class HealthRecordResponse(HealthRecordBase):
    id: int
    user_id: int
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    file_type: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

# Medication schemas
class MedicationBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=255)
    dosage: Optional[str] = None
    schedule: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None

class MedicationCreate(MedicationBase):
    pass

class MedicationUpdate(BaseSchema):
    name: Optional[str] = None
    dosage: Optional[str] = None
    schedule: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None

class MedicationResponse(MedicationBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

# Symptom schemas
class SymptomCheckRequest(BaseSchema):
    primary_symptom: str = Field(..., min_length=1, max_length=255)
    duration_days: int = Field(..., ge=0)
    age_group: str = Field(..., min_length=1, max_length=50)
    additional_symptoms: Optional[List[str]] = None
    severity: Optional[SymptomSeverity] = None

class SymptomAnalysisResponse(BaseSchema):
    possible_causes: List[str]
    recommendations: List[str]
    urgency_level: str  # Low, Medium, High, Emergency
    next_steps: List[str]
    disclaimer: str

class SymptomLogCreate(BaseSchema):
    symptom: str = Field(..., min_length=1, max_length=255)
    severity: SymptomSeverity
    duration_days: int = Field(..., ge=0)
    notes: Optional[str] = None
    log_date: date

class SymptomLogResponse(SymptomLogCreate):
    id: int
    user_id: int
    created_at: datetime

# Emergency schemas
class EmergencyContactBase(BaseSchema):
    name: str = Field(..., min_length=1, max_length=255)
    phone: str = Field(..., min_length=1, max_length=20)
    contact_relationship: Optional[str] = None
    is_primary: bool = False

class EmergencyContactCreate(EmergencyContactBase):
    pass

class EmergencyContactResponse(EmergencyContactBase):
    id: int
    user_id: int
    created_at: datetime

class SOSRequest(BaseSchema):
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None
    emergency_type: Optional[str] = None
    description: Optional[str] = None

# Wellness schemas
class MoodLogCreate(BaseSchema):
    mood: MoodType
    stress_level: int = Field(..., ge=1, le=10)
    notes: Optional[str] = None
    log_date: date

class MoodLogResponse(MoodLogCreate):
    id: int
    user_id: int
    created_at: datetime

# Community schemas
class QuestionBase(BaseSchema):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    category: Optional[str] = None
    is_anonymous: bool = False

class QuestionCreate(QuestionBase):
    pass

class QuestionResponse(QuestionBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    answer_count: int = 0

class AnswerBase(BaseSchema):
    content: str = Field(..., min_length=1)
    is_anonymous: bool = False

class AnswerCreate(AnswerBase):
    pass

class AnswerResponse(AnswerBase):
    id: int
    question_id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

# Customization schemas
class HealthConditionsUpdate(BaseSchema):
    conditions: List[str] = Field(..., min_items=0, max_items=20)

class PersonalizedService(BaseSchema):
    service_name: str
    description: str
    relevance_score: float
    category: str

# Dashboard schemas
class ExportRequest(BaseSchema):
    start_date: date
    end_date: date
    data_types: List[str] = Field(..., min_items=1)
    format: str = "pdf"  # pdf, csv, json

class DashboardSummary(BaseSchema):
    total_appointments: int
    upcoming_appointments: int
    active_medications: int
    health_records_count: int
    recent_symptoms: int
    mood_trend: str

class HealthTrend(BaseSchema):
    date: date
    metric_type: str
    value: float
    unit: str

# Feedback schemas
class FeedbackCreate(BaseSchema):
    subject: Optional[str] = None
    message: str = Field(..., min_length=1)
    rating: Optional[int] = Field(None, ge=1, le=5)
    category: Optional[str] = None

# Notification schemas
class NotificationCreate(BaseSchema):
    user_id: int
    title: str
    message: str
    notification_type: str
    data: Optional[Dict[str, Any]] = None

class NotificationResponse(BaseSchema):
    id: int
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime] = None

# Health Metrics schemas
class HealthMetricCreate(BaseSchema):
    metric_type: str = Field(..., min_length=1, max_length=100)
    value: float
    unit: str = Field(..., min_length=1, max_length=20)
    additional_data: Optional[Dict[str, Any]] = None
    recorded_at: datetime

class HealthMetricResponse(HealthMetricCreate):
    id: int
    user_id: int
    created_at: datetime

# Breathing Session schemas
class BreathingSessionCreate(BaseSchema):
    session_type: str = "4-4-4"
    duration_minutes: Optional[int] = None

class BreathingSessionResponse(BaseSchema):
    id: int
    user_id: int
    session_type: str
    duration_minutes: Optional[int] = None
    completed: bool
    started_at: datetime
    completed_at: Optional[datetime] = None
    created_at: datetime

# System Settings schemas
class SystemSettingCreate(BaseSchema):
    setting_key: str = Field(..., min_length=1, max_length=255)
    setting_value: str
    description: Optional[str] = None
    is_public: bool = False

class SystemSettingResponse(SystemSettingCreate):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
