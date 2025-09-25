#!/usr/bin/env python3
"""
Quick startup script for the Streamlit template.
Use this for development and testing.
"""
import subprocess
import sys
import os
from pathlib import Path

def main():
    """Start the Streamlit app with proper environment."""
    
    # Ensure we're in the right directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    print("🚀 Starting Streamlit Template...")
    print(f"📁 Working directory: {script_dir}")
    
    # Check if virtual environment is available
    python_cmd = "python"
    if (script_dir.parent / ".venv" / "Scripts" / "python.exe").exists():
        python_cmd = str(script_dir.parent / ".venv" / "Scripts" / "python.exe")
        print(f"🐍 Using virtual environment: {python_cmd}")
    
    # Set environment for development
    os.environ["APP_PROFILE"] = "dev"
    
    try:
        # Run streamlit
        cmd = [python_cmd, "-m", "streamlit", "run", "app.py", "--server.runOnSave", "true"]
        print(f"🔧 Command: {' '.join(cmd)}")
        
        subprocess.run(cmd, check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start app: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down gracefully...")
        sys.exit(0)

if __name__ == "__main__":
    main()
