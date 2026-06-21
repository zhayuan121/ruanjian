"""Test backend imports"""
import sys
sys.path.insert(0, r'd:\system\smart_guide\backend')

try:
    from app.main import app
    print("Backend imports OK!")
    print(f"App title: {app.title}")
    print(f"Routes: {len(app.routes)}")
except Exception as e:
    print(f"Import error: {e}")
    import traceback
    traceback.print_exc()
