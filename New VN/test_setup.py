#!/usr/bin/env python3
"""
Test script to verify MediNova Healthcare API setup
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        from database import get_db, engine, init_db
        print("✅ Database module imported successfully")
    except ImportError as e:
        print(f"❌ Database module import failed: {e}")
        return False
    
    try:
        from models import Base, User, Appointment
        print("✅ Models module imported successfully")
    except ImportError as e:
        print(f"❌ Models module import failed: {e}")
        return False
    
    try:
        from schemas import UserCreate, UserResponse
        print("✅ Schemas module imported successfully")
    except ImportError as e:
        print(f"❌ Schemas module import failed: {e}")
        return False
    
    try:
        from auth import auth_service, get_current_user
        print("✅ Auth module imported successfully")
    except ImportError as e:
        print(f"❌ Auth module import failed: {e}")
        return False
    
    try:
        from services import user_service, appointment_service
        print("✅ Services module imported successfully")
    except ImportError as e:
        print(f"❌ Services module import failed: {e}")
        return False
    
    try:
        from config import settings
        print("✅ Config module imported successfully")
    except ImportError as e:
        print(f"❌ Config module import failed: {e}")
        return False
    
    return True

def test_database_connection():
    """Test database connection"""
    print("\n🔍 Testing database connection...")
    
    try:
        from database import engine, init_db
        
        # Test connection
        with engine.connect() as conn:
            print("✅ Database connection successful")
        
        # Initialize database
        init_db()
        print("✅ Database initialization successful")
        
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n🔍 Testing configuration...")
    
    try:
        from config import settings
        
        print(f"✅ App Name: {settings.app_name}")
        print(f"✅ App Version: {settings.app_version}")
        print(f"✅ Database URL: {settings.database_url}")
        print(f"✅ Secret Key: {'Set' if settings.secret_key != 'your-secret-key-change-in-production' else 'Default (change in production)'}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_directory_structure():
    """Test if required directories exist or can be created"""
    print("\n🔍 Testing directory structure...")
    
    required_dirs = [
        "uploads",
        "uploads/health_records",
        "logs"
    ]
    
    for dir_path in required_dirs:
        try:
            os.makedirs(dir_path, exist_ok=True)
            if os.path.exists(dir_path):
                print(f"✅ Directory exists: {dir_path}")
            else:
                print(f"❌ Failed to create directory: {dir_path}")
                return False
        except Exception as e:
            print(f"❌ Error with directory {dir_path}: {e}")
            return False
    
    return True

def main():
    """Main test function"""
    print("🚀 MediNova Healthcare API Setup Test")
    print("=" * 50)
    
    tests = [
        ("Module Imports", test_imports),
        ("Database Connection", test_database_connection),
        ("Configuration", test_configuration),
        ("Directory Structure", test_directory_structure)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! Your MediNova Healthcare API is ready to run.")
        print("\nTo start the API server, run:")
        print("  python run.py")
        print("\nOr on Windows:")
        print("  run.bat")
        print("\nThe API will be available at:")
        print("  http://localhost:8000")
        print("  http://localhost:8000/docs (API documentation)")
    else:
        print("⚠️  Some tests failed. Please check the errors above and fix them.")
        print("\nCommon issues:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Check Python version (3.8+ required)")
        print("  3. Verify database connection settings")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
