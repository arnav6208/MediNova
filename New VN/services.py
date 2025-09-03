from fastapi import HTTPException, status, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from datetime import datetime, timedelta, date
import os
import shutil
from pathlib import Path
import uuid

from models import *
from schemas import *
from auth import get_password_hash, verify_password, create_access_token, create_refresh_token, SECRET_KEY, ALGORITHM
from jose import JWTError, jwt

# Base service class
class BaseService:
    def __init__(self):
        pass

# Auth Service
class AuthService(BaseService):
    async def register_user(self, user_data: UserCreate, db: Session) -> User:
        """Register a new user"""
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create new user
        hashed_password = get_password_hash(user_data.password)
        db_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            password_hash=hashed_password,
            phone=user_data.phone,
            date_of_birth=user_data.date_of_birth,
            gender=user_data.gender
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    async def authenticate_user(self, credentials: UserLogin, db: Session) -> dict:
        """Authenticate user and return tokens"""
        user = db.query(User).filter(User.email == credentials.email).first()
        if not user or not verify_password(credentials.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        if not user.is_active:
            raise HTTPException(status_code=400, detail="Account is inactive")
        
        access_token = create_access_token(data={"sub": user.email})
        refresh_token = create_refresh_token(data={"sub": user.email})
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": user
        }

    async def verify_otp(self, otp_data: OTPVerify, db: Session) -> dict:
        """Verify OTP for user authentication"""
        # For now, accept any OTP (in production, implement proper OTP verification)
        user = db.query(User).filter(User.email == otp_data.email).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user.is_active = True
        db.commit()
        
        return {"message": "OTP verified successfully", "user": user}

    async def resend_otp(self, email: str, db: Session) -> dict:
        """Resend OTP to user email"""
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # In production, send actual OTP via email/SMS
        return {"message": "OTP sent successfully"}

    async def refresh_token(self, refresh_token: str) -> dict:
        """Refresh access token"""
        try:
            payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
            email: str = payload.get("sub")
            if email is None:
                raise HTTPException(status_code=401, detail="Invalid token")
        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        access_token = create_access_token(data={"sub": email})
        return {"access_token": access_token, "token_type": "bearer"}

    async def logout_user(self, token: str) -> dict:
        """Logout user (invalidate token)"""
        # In production, add token to blacklist
        return {"message": "Logged out successfully"}

# User Service
class UserService(BaseService):
    async def update_user(self, user_id: int, user_update: UserUpdate, db: Session) -> User:
        """Update user information"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        update_data = user_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        
        db.commit()
        db.refresh(user)
        return user

    async def delete_user(self, user_id: int, db: Session) -> dict:
        """Delete user account"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        db.delete(user)
        db.commit()
        return {"message": "User deleted successfully"}

# Appointment Service
class AppointmentService(BaseService):
    async def create_appointment(self, appointment: AppointmentCreate, user_id: int, db: Session) -> Appointment:
        """Create a new appointment"""
        db_appointment = Appointment(
            user_id=user_id,
            patient_name=appointment.patient_name,
            doctor_name=appointment.doctor_name,
            hospital_name=appointment.hospital_name,
            specialty=appointment.specialty,
            appointment_date=appointment.appointment_date,
            mode=appointment.mode,
            notes=appointment.notes
        )
        
        db.add(db_appointment)
        db.commit()
        db.refresh(db_appointment)
        return db_appointment

    async def get_user_appointments(
        self, 
        user_id: int, 
        db: Session,
        specialty: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Appointment]:
        """Get user appointments with filters"""
        query = db.query(Appointment).filter(Appointment.user_id == user_id)
        
        if specialty:
            query = query.filter(Appointment.specialty == specialty)
        
        if start_date:
            query = query.filter(Appointment.appointment_date >= start_date)
        
        if end_date:
            query = query.filter(Appointment.appointment_date <= end_date)
        
        return query.order_by(Appointment.appointment_date).all()

    async def get_appointment(self, appointment_id: int, user_id: int, db: Session) -> Appointment:
        """Get specific appointment"""
        appointment = db.query(Appointment).filter(
            and_(Appointment.id == appointment_id, Appointment.user_id == user_id)
        ).first()
        
        if not appointment:
            raise HTTPException(status_code=404, detail="Appointment not found")
        
        return appointment

    async def update_appointment(
        self, 
        appointment_id: int, 
        appointment_update: AppointmentUpdate, 
        user_id: int, 
        db: Session
    ) -> Appointment:
        """Update appointment"""
        appointment = await self.get_appointment(appointment_id, user_id, db)
        
        update_data = appointment_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(appointment, field, value)
        
        db.commit()
        db.refresh(appointment)
        return appointment

    async def delete_appointment(self, appointment_id: int, user_id: int, db: Session) -> dict:
        """Delete appointment"""
        appointment = await self.get_appointment(appointment_id, user_id, db)
        
        db.delete(appointment)
        db.commit()
        return {"message": "Appointment deleted successfully"}

    async def get_upcoming_reminders(self, user_id: int, db: Session, hours: int = 24) -> List[Appointment]:
        """Get upcoming appointment reminders"""
        now = datetime.utcnow()
        end_time = now + timedelta(hours=hours)
        
        return db.query(Appointment).filter(
            and_(
                Appointment.user_id == user_id,
                Appointment.appointment_date >= now,
                Appointment.appointment_date <= end_time,
                Appointment.status == "Scheduled"
            )
        ).order_by(Appointment.appointment_date).all()

# Symptom Service
class SymptomService(BaseService):
    async def analyze_symptoms(self, symptoms: SymptomCheckRequest, user_id: int, db: Session) -> dict:
        """Analyze symptoms and provide recommendations"""
        # Log the symptoms
        for symptom in symptoms.symptoms:
            symptom_log = SymptomLog(
                user_id=user_id,
                symptom=symptom,
                severity=symptoms.severity,
                notes=symptoms.notes,
                log_date=datetime.utcnow()
            )
            db.add(symptom_log)
        
        db.commit()
        
        # Simple symptom analysis (in production, use AI/ML)
        recommendations = []
        if "fever" in symptoms.symptoms:
            recommendations.append("Consider taking temperature and rest")
        if "headache" in symptoms.symptoms:
            recommendations.append("Stay hydrated and consider pain relief")
        
        return {
            "analysis": "Based on your symptoms, here are some recommendations",
            "recommendations": recommendations,
            "severity": symptoms.severity,
            "suggested_action": "Consult a healthcare provider if symptoms persist"
        }

    async def log_symptoms(self, symptom_log: SymptomLogCreate, user_id: int, db: Session) -> SymptomLog:
        """Log user symptoms"""
        db_symptom = SymptomLog(
            user_id=user_id,
            symptom=symptom_log.symptom,
            severity=symptom_log.severity,
            duration_days=symptom_log.duration_days,
            notes=symptom_log.notes,
            log_date=symptom_log.log_date or datetime.utcnow()
        )
        
        db.add(db_symptom)
        db.commit()
        db.refresh(db_symptom)
        return db_symptom

    async def get_symptom_history(self, user_id: int, start_date: Optional[str], end_date: Optional[str], db: Session) -> List[SymptomLog]:
        """Get user symptom history"""
        query = db.query(SymptomLog).filter(SymptomLog.user_id == user_id)
        
        if start_date:
            query = query.filter(SymptomLog.log_date >= start_date)
        if end_date:
            query = query.filter(SymptomLog.log_date <= end_date)
        
        return query.order_by(SymptomLog.log_date.desc()).all()

# Health Record Service
class HealthRecordService(BaseService):
    async def create_health_record(self, record: HealthRecordCreate, file: Optional[UploadFile], user_id: int, db: Session) -> HealthRecord:
        """Create a new health record"""
        file_path = None
        file_name = None
        file_size = None
        file_type = None
        
        if file:
            # Create uploads directory if it doesn't exist
            upload_dir = Path("uploads/health_records")
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate unique filename
            file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
            file_name = f"{uuid.uuid4()}.{file_extension}"
            file_path = str(upload_dir / file_name)
            file_size = file.size
            file_type = file.content_type
            
            # Save file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        
        db_record = HealthRecord(
            user_id=user_id,
            title=record.title,
            tag=record.tag,
            file_path=file_path,
            file_name=file_name,
            file_size=file_size,
            file_type=file_type,
            description=record.description,
            record_date=record.record_date or datetime.utcnow()
        )
        
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        return db_record

    async def get_user_records(self, user_id: int, tag: Optional[str], start_date: Optional[str], end_date: Optional[str], db: Session) -> List[HealthRecord]:
        """Get user health records with filters"""
        query = db.query(HealthRecord).filter(HealthRecord.user_id == user_id)
        
        if tag:
            query = query.filter(HealthRecord.tag == tag)
        if start_date:
            query = query.filter(HealthRecord.record_date >= start_date)
        if end_date:
            query = query.filter(HealthRecord.record_date <= end_date)
        
        return query.order_by(HealthRecord.record_date.desc()).all()

    async def get_health_record(self, record_id: int, user_id: int, db: Session) -> HealthRecord:
        """Get specific health record"""
        record = db.query(HealthRecord).filter(
            and_(HealthRecord.id == record_id, HealthRecord.user_id == user_id)
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail="Health record not found")
        
        return record

    async def update_health_record(self, record_id: int, record_update: HealthRecordUpdate, user_id: int, db: Session) -> HealthRecord:
        """Update health record"""
        record = await self.get_health_record(record_id, user_id, db)
        
        update_data = record_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(record, field, value)
        
        db.commit()
        db.refresh(record)
        return record

    async def delete_health_record(self, record_id: int, user_id: int, db: Session) -> dict:
        """Delete health record"""
        record = await self.get_health_record(record_id, user_id, db)
        
        # Delete file if exists
        if record.file_path and os.path.exists(record.file_path):
            os.remove(record.file_path)
        
        db.delete(record)
        db.commit()
        return {"message": "Health record deleted successfully"}

    async def download_record_file(self, record_id: int, user_id: int, db: Session) -> dict:
        """Download health record file"""
        record = await self.get_health_record(record_id, user_id, db)
        
        if not record.file_path or not os.path.exists(record.file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        return {"file_path": record.file_path, "file_name": record.file_name}

# Medication Service
class MedicationService(BaseService):
    async def create_medication(self, medication: MedicationCreate, user_id: int, db: Session) -> Medication:
        """Create a new medication record"""
        db_medication = Medication(
            user_id=user_id,
            name=medication.name,
            dosage=medication.dosage,
            schedule=medication.schedule,
            start_date=medication.start_date,
            end_date=medication.end_date,
            notes=medication.notes
        )
        
        db.add(db_medication)
        db.commit()
        db.refresh(db_medication)
        return db_medication

    async def get_user_medications(self, user_id: int, active_only: bool, db: Session) -> List[Medication]:
        """Get user medications"""
        query = db.query(Medication).filter(Medication.user_id == user_id)
        
        if active_only:
            query = query.filter(Medication.is_active == True)
        
        return query.order_by(Medication.start_date.desc()).all()

    async def update_medication(self, medication_id: int, medication_update: MedicationUpdate, user_id: int, db: Session) -> Medication:
        """Update medication"""
        medication = db.query(Medication).filter(
            and_(Medication.id == medication_id, Medication.user_id == user_id)
        ).first()
        
        if not medication:
            raise HTTPException(status_code=404, detail="Medication not found")
        
        update_data = medication_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(medication, field, value)
        
        db.commit()
        db.refresh(medication)
        return medication

    async def delete_medication(self, medication_id: int, user_id: int, db: Session) -> dict:
        """Delete medication"""
        medication = db.query(Medication).filter(
            and_(Medication.id == medication_id, Medication.user_id == user_id)
        ).first()
        
        if not medication:
            raise HTTPException(status_code=404, detail="Medication not found")
        
        db.delete(medication)
        db.commit()
        return {"message": "Medication deleted successfully"}

# Emergency Service
class EmergencyService(BaseService):
    async def create_contact(self, contact: EmergencyContactCreate, user_id: int, db: Session) -> EmergencyContact:
        """Create emergency contact"""
        db_contact = EmergencyContact(
            user_id=user_id,
            name=contact.name,
            phone=contact.phone,
            contact_relationship=contact.contact_relationship,
            is_primary=contact.is_primary
        )
        
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)
        return db_contact

    async def get_user_contacts(self, user_id: int, db: Session) -> List[EmergencyContact]:
        """Get user emergency contacts"""
        return db.query(EmergencyContact).filter(EmergencyContact.user_id == user_id).all()

    async def delete_contact(self, contact_id: int, user_id: int, db: Session) -> dict:
        """Delete emergency contact"""
        contact = db.query(EmergencyContact).filter(
            and_(EmergencyContact.id == contact_id, EmergencyContact.user_id == user_id)
        ).first()
        
        if not contact:
            raise HTTPException(status_code=404, detail="Emergency contact not found")
        
        db.delete(contact)
        db.commit()
        return {"message": "Emergency contact deleted successfully"}

    async def trigger_sos(self, sos_data: SOSRequest, user_id: int, db: Session) -> dict:
        """Trigger SOS emergency response"""
        sos_log = SOSLog(
            user_id=user_id,
            location_lat=sos_data.latitude,
            location_lng=sos_data.longitude,
            emergency_type=sos_data.emergency_type,
            description=sos_data.description
        )
        
        db.add(sos_log)
        db.commit()
        db.refresh(sos_log)
        
        return {
            "message": "SOS alert sent successfully",
            "sos_id": sos_log.id,
            "status": "Active"
        }

    async def find_nearby_hospitals(self, latitude: float, longitude: float, radius_km: float) -> dict:
        """Find nearby hospitals"""
        # Mock data for now (in production, use real hospital database/API)
        hospitals = [
            {
                "name": "City General Hospital",
                "address": "123 Main St, City",
                "phone": "+1-555-0123",
                "distance_km": 2.5,
                "emergency_services": True
            },
            {
                "name": "Regional Medical Center",
                "address": "456 Oak Ave, City",
                "phone": "+1-555-0456",
                "distance_km": 5.2,
                "emergency_services": True
            }
        ]
        
        return {"hospitals": hospitals, "radius_km": radius_km}

# Wellness Service
class WellnessService(BaseService):
    async def log_mood(self, mood_data: MoodLogCreate, user_id: int, db: Session) -> MoodLog:
        """Log user mood"""
        db_mood = MoodLog(
            user_id=user_id,
            mood=mood_data.mood,
            stress_level=mood_data.stress_level,
            notes=mood_data.notes,
            log_date=mood_data.log_date or datetime.utcnow()
        )
        
        db.add(db_mood)
        db.commit()
        db.refresh(db_mood)
        return db_mood

    async def get_mood_history(self, user_id: int, days: int, db: Session) -> List[MoodLog]:
        """Get user mood history"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        return db.query(MoodLog).filter(
            and_(MoodLog.user_id == user_id, MoodLog.log_date >= start_date)
        ).order_by(MoodLog.log_date.desc()).all()

    async def start_breathing_session(self, user_id: int, db: Session) -> dict:
        """Start breathing exercise session"""
        session = BreathingSession(
            user_id=user_id,
            started_at=datetime.utcnow()
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        return {
            "session_id": session.id,
            "started_at": session.started_at,
            "message": "Breathing session started"
        }

# Community Service
class CommunityService(BaseService):
    async def post_question(self, question: QuestionCreate, user_id: int, db: Session) -> Question:
        """Post a community question"""
        db_question = Question(
            user_id=user_id,
            title=question.title,
            content=question.content,
            category=question.category,
            is_anonymous=question.is_anonymous
        )
        
        db.add(db_question)
        db.commit()
        db.refresh(db_question)
        return db_question

    async def get_questions(self, category: Optional[str], limit: int, db: Session) -> List[Question]:
        """Get community questions"""
        query = db.query(Question)
        
        if category:
            query = query.filter(Question.category == category)
        
        return query.order_by(Question.created_at.desc()).limit(limit).all()

    async def post_answer(self, question_id: int, answer: AnswerCreate, user_id: int, db: Session) -> Answer:
        """Post answer to a question"""
        # Check if question exists
        question = db.query(Question).filter(Question.id == question_id).first()
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        db_answer = Answer(
            question_id=question_id,
            user_id=user_id,
            content=answer.content,
            is_anonymous=answer.is_anonymous
        )
        
        db.add(db_answer)
        db.commit()
        db.refresh(db_answer)
        return db_answer

# Customization Service
class CustomizationService(BaseService):
    async def save_health_conditions(self, conditions: HealthConditionsUpdate, user_id: int, db: Session) -> dict:
        """Save user health conditions for personalization"""
        # Delete existing conditions
        db.query(UserHealthCondition).filter(UserHealthCondition.user_id == user_id).delete()
        
        # Add new conditions
        for condition in conditions.conditions:
            db_condition = UserHealthCondition(
                user_id=user_id,
                condition=condition.condition,
                severity=condition.severity,
                diagnosis_date=condition.diagnosis_date,
                notes=condition.notes
            )
            db.add(db_condition)
        
        db.commit()
        return {"message": "Health conditions saved successfully"}

    async def get_health_conditions(self, user_id: int, db: Session) -> List[UserHealthCondition]:
        """Get user health conditions"""
        return db.query(UserHealthCondition).filter(UserHealthCondition.user_id == user_id).all()

    async def get_personalized_services(self, user_id: int, db: Session) -> dict:
        """Get personalized health services based on user conditions"""
        conditions = await self.get_health_conditions(user_id, db)
        
        services = []
        for condition in conditions:
            if condition.condition.lower() == "diabetes":
                services.append("Blood glucose monitoring")
                services.append("Diabetic diet consultation")
            elif condition.condition.lower() == "hypertension":
                services.append("Blood pressure monitoring")
                services.append("Cardiology consultation")
        
        return {"personalized_services": services, "conditions": conditions}

# Dashboard Service
class DashboardService(BaseService):
    async def get_summary(self, user_id: int, db: Session) -> dict:
        """Get dashboard summary data"""
        # Get counts
        appointments_count = db.query(Appointment).filter(Appointment.user_id == user_id).count()
        medications_count = db.query(Medication).filter(
            and_(Medication.user_id == user_id, Medication.is_active == True)
        ).count()
        records_count = db.query(HealthRecord).filter(HealthRecord.user_id == user_id).count()
        
        # Get recent activity
        recent_appointments = db.query(Appointment).filter(
            Appointment.user_id == user_id
        ).order_by(Appointment.appointment_date.desc()).limit(3).all()
        
        return {
            "appointments_count": appointments_count,
            "medications_count": medications_count,
            "records_count": records_count,
            "recent_appointments": recent_appointments
        }

    async def get_health_trends(self, user_id: int, days: int, db: Session) -> dict:
        """Get health trends data"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get mood trends
        mood_logs = db.query(MoodLog).filter(
            and_(MoodLog.user_id == user_id, MoodLog.log_date >= start_date)
        ).order_by(MoodLog.log_date).all()
        
        # Get symptom trends
        symptom_logs = db.query(SymptomLog).filter(
            and_(SymptomLog.user_id == user_id, SymptomLog.log_date >= start_date)
        ).order_by(SymptomLog.log_date).all()
        
        return {
            "mood_trends": mood_logs,
            "symptom_trends": symptom_logs,
            "period_days": days
        }

    async def export_health_data(self, export_request: ExportRequest, user_id: int, db: Session) -> dict:
        """Export user health data"""
        # Get all user data
        appointments = db.query(Appointment).filter(Appointment.user_id == user_id).all()
        medications = db.query(Medication).filter(Medication.user_id == user_id).all()
        records = db.query(HealthRecord).filter(HealthRecord.user_id == user_id).all()
        
        return {
            "export_type": export_request.export_type,
            "data": {
                "appointments": appointments,
                "medications": medications,
                "health_records": records
            },
            "exported_at": datetime.utcnow()
        }

# Feedback Service
class FeedbackService(BaseService):
    async def submit_feedback(self, feedback: FeedbackCreate, user_id: int, db: Session) -> Feedback:
        """Submit user feedback"""
        db_feedback = Feedback(
            user_id=user_id,
            subject=feedback.subject,
            message=feedback.message,
            rating=feedback.rating,
            category=feedback.category
        )
        
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        return db_feedback

# Admin Service
class AdminService(BaseService):
    async def get_all_users(self, db: Session) -> List[User]:
        """Get all users (admin only)"""
        return db.query(User).all()

    async def get_system_stats(self, db: Session) -> dict:
        """Get admin statistics (admin only)"""
        total_users = db.query(User).count()
        total_appointments = db.query(Appointment).count()
        total_medications = db.query(Medication).count()
        total_records = db.query(HealthRecord).count()
        
        return {
            "total_users": total_users,
            "total_appointments": total_appointments,
            "total_medications": total_medications,
            "total_records": total_records,
            "generated_at": datetime.utcnow()
        }

# Create service instances
user_service = UserService()
appointment_service = AppointmentService()
symptom_service = SymptomService()
record_service = HealthRecordService()
medication_service = MedicationService()
emergency_service = EmergencyService()
wellness_service = WellnessService()
community_service = CommunityService()
customization_service = CustomizationService()
dashboard_service = DashboardService()
feedback_service = FeedbackService()
admin_service = AdminService()
