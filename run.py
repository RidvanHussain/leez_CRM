#!/usr/bin/env python
"""
Setup and run Django backend
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(command, description=""):
    """Run a shell command"""
    print(f"\n{'='*60}")
    if description:
        print(f"📦 {description}")
    print(f"{'='*60}")
    print(f"Running: {command}\n")
    
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        print(f"❌ Command failed: {command}")
        return False
    return True


def main():
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    print("\n" + "="*60)
    print("🍔 LEEZ Burger House - Django Backend Setup")
    print("="*60)
    
    # Check if virtual environment exists
    venv_path = backend_dir / '.venv'
    if not venv_path.exists():
        print("\n⚠️  Virtual environment not found!")
        print("Run this first:")
        print("  python -m venv .venv")
        print("\nThen activate it:")
        print("  # Windows:")
        print("  .venv\\Scripts\\activate")
        print("  # Linux/Mac:")
        print("  source .venv/bin/activate")
        sys.exit(1)
    
    # Install/Update dependencies
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        sys.exit(1)
    
    # Run migrations
    if not run_command("python manage.py migrate", "Running database migrations"):
        sys.exit(1)
    
    # Initialize sample data
    if not run_command("python manage.py init_data", "Initializing sample data"):
        sys.exit(1)
    
    # Collect static files
    if not run_command("python manage.py collectstatic --noinput", "Collecting static files"):
        sys.exit(1)
    
    print("\n" + "="*60)
    print("✅ Backend setup completed successfully!")
    print("="*60)
    print("\n🚀 Starting development server...\n")
    
    # Run development server
    run_command("python manage.py runserver 8000", "Starting Django development server")


if __name__ == '__main__':
    main()
