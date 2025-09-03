# MediNova Healthcare API

A comprehensive FastAPI backend for the MediNova Smart Healthcare Application, providing secure and scalable healthcare management services.

## 🏥 Features

### Core Healthcare Services
- **User Authentication & Management**: Secure JWT-based authentication with OTP verification
- **Appointment Management**: Schedule, reschedule, and manage medical appointments
- **Health Records Vault**: Secure storage and management of medical documents
- **Medication Tracking**: Monitor prescriptions and medication schedules
- **Symptom Checker**: AI-powered symptom analysis and recommendations
- **Emergency Services**: SOS functionality and emergency contact management

### Wellness & Mental Health
- **Mood Tracking**: Monitor emotional well-being and stress levels
- **Breathing Exercises**: Guided breathing sessions for stress relief
- **Mental Health Resources**: Access to mental wellness tools and information

### Community & Education
- **Health Q&A Forum**: Community-driven health discussions
- **Educational Resources**: Interactive health education content
- **Personalized Content**: Health information tailored to user conditions

### Advanced Features
- **Personalized Dashboard**: Custom health insights based on user conditions
- **Health Analytics**: Trend analysis and health metrics tracking
- **Export Functionality**: Generate health reports in multiple formats
- **Multi-language Support**: English and Hindi language support
- **Accessibility Features**: High contrast mode, text-to-speech, and more

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- SQLite (default) or PostgreSQL

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medinova-backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create .env file
   cp .env.example .env
   
   # Edit .env with your configuration
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///./medinova.db
   ```

5. **Initialize database**
   ```bash
   python -c "from database import init_db; init_db()"
   ```

6. **Run the application**
   ```bash
   python run.py
   ```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Interactive API**: http://localhost:8000/redoc

## 📁 Project Structure

```
medinova-backend/
├── main.py                 # FastAPI application entry point
├── database.py            # Database configuration and connection
├── models.py              # SQLAlchemy database models
├── schemas.py             # Pydantic request/response schemas
├── auth.py                # Authentication and authorization
├── services.py            # Business logic services
├── config.py              # Application configuration
├── run.py                 # Startup script
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── uploads/              # File upload directory
│   └── health_records/   # Health record files
└── logs/                 # Application logs
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT secret key | `your-secret-key-change-in-production` |
| `DATABASE_URL` | Database connection string | `sqlite:///./medinova.db` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `RELOAD` | Enable auto-reload | `true` |
| `LOG_LEVEL` | Logging level | `info` |

### Database Configuration

The application supports both SQLite (default) and PostgreSQL:

**SQLite (Development)**
```bash
DATABASE_URL=sqlite:///./medinova.db
```

**PostgreSQL (Production)**
```bash
DATABASE_URL=postgresql://user:password@localhost/medinova
```

## 📚 API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/verify-otp` - OTP verification
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - User logout

### User Management
- `GET /users/me` - Get current user info
- `PUT /users/me` - Update user profile
- `DELETE /users/me` - Delete user account

### Appointments
- `POST /appointments` - Create appointment
- `GET /appointments` - List user appointments
- `GET /appointments/{id}` - Get specific appointment
- `PUT /appointments/{id}` - Update appointment
- `DELETE /appointments/{id}` - Delete appointment
- `GET /appointments/reminders/upcoming` - Get upcoming reminders

### Health Records
- `POST /records` - Upload health record
- `GET /records` - List health records
- `GET /records/{id}` - Get specific record
- `PUT /records/{id}` - Update record
- `DELETE /records/{id}` - Delete record
- `GET /records/{id}/download` - Download record file

### Symptom Checker
- `POST /symptoms/check` - Analyze symptoms
- `POST /symptoms/log` - Log symptoms
- `GET /symptoms/history` - Get symptom history

### Emergency Services
- `POST /emergency/contacts` - Add emergency contact
- `GET /emergency/contacts` - List emergency contacts
- `DELETE /emergency/contacts/{id}` - Remove contact
- `POST /emergency/sos` - Trigger SOS
- `GET /emergency/hospitals/nearby` - Find nearby hospitals

### Wellness
- `POST /wellness/mood` - Log mood
- `GET /wellness/mood/history` - Get mood history
- `POST /wellness/breathing/start` - Start breathing exercise

### Community
- `POST /community/questions` - Post question
- `GET /community/questions` - List questions
- `POST /community/questions/{id}/answers` - Post answer

### Dashboard
- `GET /dashboard/summary` - Get dashboard summary
- `GET /dashboard/health-trends` - Get health trends
- `POST /dashboard/export` - Export health data

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt password hashing
- **OTP Verification**: Two-factor authentication
- **CORS Protection**: Configurable cross-origin resource sharing
- **Input Validation**: Pydantic schema validation
- **SQL Injection Protection**: SQLAlchemy ORM protection

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest httpx

# Run tests
pytest

# Run with coverage
pytest --cov=app tests/
```

## 🚀 Deployment

### Production Deployment

1. **Set production environment variables**
   ```bash
   export SECRET_KEY="your-production-secret-key"
   export DATABASE_URL="postgresql://user:password@localhost/medinova"
   export DEBUG=false
   ```

2. **Use production WSGI server**
   ```bash
   pip install gunicorn
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

3. **Set up reverse proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📊 Monitoring & Logging

The application includes comprehensive logging and monitoring:

- **Structured Logging**: JSON-formatted logs for easy parsing
- **Health Checks**: `/health` endpoint for monitoring
- **Error Tracking**: Detailed error logging with stack traces
- **Performance Metrics**: Request timing and database query logging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:

- **Documentation**: Check the API docs at `/docs`
- **Issues**: Report bugs and feature requests on GitHub
- **Community**: Join our community discussions

## 🔮 Roadmap

- [ ] Real-time notifications
- [ ] AI-powered health insights
- [ ] Integration with wearable devices
- [ ] Telemedicine features
- [ ] Advanced analytics dashboard
- [ ] Multi-tenant support
- [ ] Mobile app API endpoints

---

**Built with ❤️ for better healthcare management**
