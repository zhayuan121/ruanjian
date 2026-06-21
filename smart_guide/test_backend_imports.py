"""Test backend imports"""
import sys
sys.path.insert(0, 'backend')

try:
    from app.main import app
    print("✓ Backend main app imported successfully")
except Exception as e:
    print(f"✗ Failed to import main app: {e}")

try:
    from app.database import Base, engine, get_db
    print("✓ Database module imported successfully")
except Exception as e:
    print(f"✗ Failed to import database: {e}")

try:
    from app.api import admin, tourist, knowledge, digital_human, voice, websocket
    print("✓ All API modules imported successfully")
except Exception as e:
    print(f"✗ Failed to import API modules: {e}")

try:
    from app.services.ai_service import ai_service
    print("✓ AI service imported successfully")
except Exception as e:
    print(f"✗ Failed to import AI service: {e}")

try:
    from app.services.knowledge_service import knowledge_service
    print("✓ Knowledge service imported successfully")
except Exception as e:
    print(f"✗ Failed to import knowledge service: {e}")

try:
    from app.services.digital_human_service import digital_human_service
    print("✓ Digital human service imported successfully")
except Exception as e:
    print(f"✗ Failed to import digital human service: {e}")

try:
    from app.auth import create_token, verify_password, hash_password
    print("✓ Auth module imported successfully")
except Exception as e:
    print(f"✗ Failed to import auth module: {e}")

print("\nAll imports test completed!")