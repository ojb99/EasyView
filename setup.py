"""Setup script for EasyView - initializes database and validates installation."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.database import init_db

def main():
    print("=" * 60)
    print("🚀 EasyView Setup")
    print("=" * 60)
    
    print("\n📦 Initializing database...")
    try:
        init_db()
        print("✅ Database initialized successfully!")
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False
    
    print("\n📁 Project structure:")
    print(f"  Root: {project_root}")
    print(f"  Backend: {project_root / 'backend'}")
    print(f"  Core: {project_root / 'core'}")
    print(f"  Pages: {project_root / 'pages'}")
    print(f"  Data: {project_root / 'data'}")
    
    print("\n" + "=" * 60)
    print("✅ Setup Complete! Next steps:")
    print("=" * 60)
    print("\n1. Install dependencies:")
    print("   pip install -r requirements.txt")
    print("\n2. Start the FastAPI backend (Terminal 1):")
    print("   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload")
    print("\n3. Start the Streamlit dashboard (Terminal 2):")
    print("   streamlit run dashboard.py")
    print("\n4. Open http://localhost:8501 in your browser")
    print("\n5. Go to Credential Setup page and configure Jira + MS Graph")
    print("\n" + "=" * 60)
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
