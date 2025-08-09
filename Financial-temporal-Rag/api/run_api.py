
import os
import sys
import uvicorn
from api.config import settings

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
    
def main():
    """Run the FastAPI server"""
    
    print(f"Starting {settings.app_name} v{settings.version}")
    print(f"Server will run on http://{settings.host}:{settings.port}")
    print(f"Documentation: http://{settings.host}:{settings.port}/docs")
    print("-" * 50)
    
    try:
        uvicorn.run(
            "api.main:app",
            host=settings.host,
            port=settings.port,
            reload=settings.debug,
            log_level=settings.log_level.lower(),
            access_log=True
        )
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except Exception as e:
        print(f"Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()