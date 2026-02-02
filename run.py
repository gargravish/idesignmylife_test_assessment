"""Entry point for the Assessment Platform."""

import os
import sys
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    port = int(os.getenv("APP_PORT", 8000))
    debug = os.getenv("DEBUG_MODE", "false").lower() == "true"
    
    print(f"""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   🎓 idesignmylife: Assessment Platform                       ║
    ║                                                               ║
    ║   Server running at: http://localhost:{port}                   ║
    ║   API Documentation: http://localhost:{port}/docs              ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=port,
        reload=debug,
        log_level="info" if not debug else "debug"
    )
