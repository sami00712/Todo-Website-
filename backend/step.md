# Backend Setup Guide for Todo Web Application

This guide provides a complete step-by-step setup for the backend of the Todo Web Application, including solutions for common installation issues.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [System Requirements](#system-requirements)
3. [Step-by-Step Installation](#step-by-step-installation)
4. [Solving Rust Compilation Issues](#solving-rust-compilation-issues)
5. [Environment Configuration](#environment-configuration)
6. [Running the Application](#running-the-application)
7. [API Documentation](#api-documentation)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

Before starting the setup, ensure you have the following installed:

- Python 3.11+ (compatible with Python 3.14.1)
- pip package manager
- Git version control
- Rust and Cargo (required for some packages compilation)

## System Requirements

- Operating System: Windows, macOS, or Linux
- RAM: Minimum 4GB (8GB recommended)
- Disk Space: 500MB free space for dependencies
- Internet Connection (for package downloads)

## Step-by-Step Installation

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd todo-web-II
```

### Step 2: Navigate to Backend Directory
```bash
cd backend
```

### Step 3: Create Virtual Environment
```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment
**On Windows:**
```bash
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
source venv/bin/activate
```

### Step 5: Upgrade pip (Recommended)
```bash
python -m pip install --upgrade pip
```

### Step 6: Install Rust (Critical for Windows users)
This is the most important step to resolve the pydantic-core compilation issue:

**Option A: Install Rust using rustup (Recommended)**
1. Visit https://rustup.rs/
2. Download and run the installer
3. Follow the installation prompts (accept defaults)
4. Restart your terminal/command prompt after installation

**Option B: Using PowerShell (Windows)**
```powershell
# Open PowerShell as Administrator and run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-RestMethod -Uri https://win.rustup.rs/ -OutFile rustup-init.exe
.\rustup-init.exe
```

**Option C: Using Command Prompt (Windows)**
```cmd
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

### Step 7: Verify Rust Installation
```bash
rustc --version
cargo --version
```

### Step 8: Install Backend Dependencies
```bash
pip install -r requirements.txt
```

If you still encounter issues, try installing packages individually or with pre-compiled wheels:

```bash
# Alternative: Install with --only-binary flag to avoid compilation
pip install --only-binary=all -r requirements.txt
```

Or install packages one by one to identify problematic ones:
```bash
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install sqlmodel==0.0.16
pip install python-jose[cryptography]==3.3.0
pip install passlib[bcrypt]==1.7.4
pip install pydantic==2.5.0
# ... and so on for each requirement
```

## Solving Rust Compilation Issues

The error you encountered occurs because certain packages (like pydantic-core and asyncpg) require Rust to compile from source on Windows. Here's how to solve it:

### Problem Description
```
× Preparing metadata (pyproject.toml) did not run successfully.
│ exit code: 1
╰─> [24 lines of output]
      Python reports SOABI: cp314-win_amd64
      Computed rustc target triple: x86_64-pc-windows-msvc
      Installation directory: C:\Users\hp\AppData\Local\puccinialin\puccinialin\Cache
      Rustup already downloaded
      Installing rust to C:\Users\hp\AppData\Local\puccinialin\puccinialin\Cache\rustup
      warn: It looks like you have an existing rustup settings file at:
      warn: C:\Users\hp\.rustup\settings.toml
      warn: Rustup will install the default toolchain as specified in the settings file,
      warn: instead of the one inferred from the default host triple.
      warn: installing msvc toolchain without its prerequisites
      info: profile set to 'minimal'
      info: default host triple is x86_64-pc-windows-msvc
      warn: Updating existing toolchain, profile choice will be ignored
      info: syncing channel updates for 'stable-x86_64-pc-windows-msvc'
      info: default toolchain set to 'stable-x86_64-pc-windows-msvc'
      Checking if cargo is installed
      cargo 1.92.0 (344c4567c 2025-10-21)

      Cargo, the Rust package manager, is not installed or is not on PATH.
      This package requires Rust and Cargo to compile extensions. Install it through
      the system's package manager or via https://rustup.rs/

      Checking for Rust toolchain....
      Rust not found, installing into a temporary directory
      [end of output]

  note: This error originates from a subprocess, and is likely not a problem with pip.
error: metadata-generation-failed

× Encountered error while generating package metadata.
╰─> pydantic-core

note: This is an issue with the package mentioned above, not pip.
```

### Solution Steps

1. **Install Rust properly:**
   - Visit https://rustup.rs/
   - Download and run the installer
   - Choose "Default installation" (should select stable toolchain)
   - Make sure to add Rust to PATH when prompted
   - Restart your terminal/command prompt after installation

2. **Verify Installation:**
   ```bash
   rustc --version
   cargo --version
   ```

3. **If you already have Rust installed but it's not working:**
   - Check if Rust is in your PATH:
   ```bash
   where rustc
   where cargo
   ```

   - If not found, add Rust to PATH manually or reinstall:
   ```bash
   # Find your Rust installation and add to PATH
   rustup toolchain list
   rustup default stable
   ```

4. **Retry Installation:**
   ```bash
   pip install -r requirements.txt
   ```

### Alternative Solutions (if Rust installation doesn't work)

1. **Use pre-compiled wheels:**
   ```bash
   pip install --only-binary=all -r requirements.txt
   ```

2. **Install Visual Studio Build Tools (Windows) - Alternative approach:**
   - Download Visual Studio Build Tools from Microsoft
   - Install "C++ build tools" workload
   - Include "Windows 10/11 SDK" and "CMake tools for Visual Studio"
   - This provides the MSVC compiler needed for building packages

3. **Use Conda instead of pip:**
   ```bash
   conda create -n todo-backend python=3.11
   conda activate todo-backend
   conda install fastapi uvicorn sqlmodel python-jose passlib pydantic asyncpg python-dotenv
   conda install -c conda-forge pydantic-settings pytest pytest-asyncio httpx python-multipart alembic sqlalchemy
   ```

4. **Try installing packages individually:**
   ```bash
   pip install fastapi==0.104.1
   pip install uvicorn[standard]==0.24.0
   pip install sqlmodel==0.0.16
   pip install python-jose[cryptography]==3.3.0
   pip install passlib[bcrypt]==1.7.4
   pip install pydantic==1.10.13  # Using Pydantic v1 to avoid compatibility issues
   pip install pydantic-settings==1.4.0
   pip install pytest==7.4.3
   pip install pytest-asyncio==0.21.1
   pip install httpx==0.25.2
   pip install python-multipart==0.0.6
   pip install alembic==1.13.1
   pip install sqlalchemy==1.4.54
   pip install asyncpg==0.29.0
   pip install python-dotenv==1.0.0
   ```

5. **Use Windows Subsystem for Linux (WSL) - Advanced option:**
   - Install WSL2 from Microsoft Store
   - Install Ubuntu or another Linux distribution
   - Install Python and dependencies in the Linux environment
   - This often avoids Windows-specific compilation issues

## Environment Configuration

Create a `.env` file in the backend directory:

```bash
# Backend (.env)
DATABASE_URL=postgresql://username:password@localhost:5432/todo_db
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### How to Get API Keys and Secrets

1. **Database URL:**
   - For PostgreSQL: Install PostgreSQL locally or use a cloud service like Neon
   - Local: `postgresql://username:password@localhost:5432/todo_db`
   - Neon: Create a free account at https://neon.tech/ and get your connection string

2. **SECRET_KEY:**
   - Generate a random secret key using Python:
   ```python
   import secrets
   print(secrets.token_urlsafe(32))
   ```

3. **JWT Algorithm:**
   - Use HS256 for development (default)
   - For production, consider RS256 with public/private key pairs

## Running the Application

### Method 1: Direct Python Execution
```bash
cd backend
python src/main.py
```

### Method 2: Using Uvicorn (Recommended for development)
```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

### Method 3: Using Uvicorn with environment variables
```bash
cd backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once the application is running, you can access:

- **API Documentation (Swagger UI):** http://localhost:8000/docs
- **API Documentation (ReDoc):** http://localhost:8000/redoc
- **API Base:** http://localhost:8000

### Key Endpoints
- Authentication: `/api/v1/auth/register`, `/api/v1/auth/login`
- Tasks: `/api/v1/tasks/` (GET, POST, PUT, DELETE)

## Troubleshooting

### Common Issues and Solutions

1. **Permission Errors on Windows:**
   ```bash
   # Run Command Prompt or PowerShell as Administrator
   ```

2. **Virtual Environment Not Activating:**
   ```bash
   # On Windows
   .\venv\Scripts\Activate.ps1
   # If the above doesn't work, enable script execution:
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

3. **Port Already in Use:**
   ```bash
   # Change port number
   uvicorn src.main:app --reload --port 8001
   ```

4. **SSL Certificate Errors:**
   ```bash
   pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
   ```

5. **Missing MSVC Build Tools (Windows):**
   - Download and install Microsoft C++ Build Tools
   - Or install Visual Studio Community with C++ development tools

6. **Pydantic Compatibility Error ("unable to infer type for attribute 'name'"):**
   This error occurs when using Pydantic v2 with code written for Pydantic v1. The solution is to use Pydantic v1:
   ```bash
   # Uninstall current pydantic
   pip uninstall pydantic pydantic-core

   # Install Pydantic v1
   pip install pydantic==1.10.18
   ```

   Or use the updated requirements.txt file that includes compatible versions:
   ```bash
   pip install -r requirements.txt
   ```

7. **Python 3.14.1 Specific Issues:**
   Some packages may have compatibility issues with Python 3.14.1. The updated requirements.txt includes versions that are tested with newer Python versions:
   - Use the updated requirements.txt file provided in this guide
   - If you encounter specific package issues, upgrade to the latest compatible versions:
   ```bash
   pip install --upgrade fastapi uvicorn sqlmodel pydantic
   ```

### Debugging Steps

1. **Check Python Version:**
   ```bash
   python --version
   # Should be Python 3.11+
   ```

2. **Verify Virtual Environment:**
   ```bash
   where python
   # Should show path to venv
   ```

3. **Check Installed Packages:**
   ```bash
   pip list
   ```

4. **View Environment Variables:**
   ```bash
   # Windows
   set
   # macOS/Linux
   env
   ```

## Additional Notes

- Always activate the virtual environment before running the application
- For production deployment, never use the default SECRET_KEY
- Keep your dependencies updated by occasionally running `pip list --outdated`
- Use a proper database (PostgreSQL) instead of SQLite for production
- Consider using Docker for consistent deployment across environments

## Next Steps

1. Complete the frontend setup (see frontend/README.md)
2. Set up your database (PostgreSQL recommended)
3. Configure authentication with your chosen method
4. Run tests to ensure everything works: `pytest`
5. Deploy to your preferred hosting platform

## Getting Help

If you encounter issues not covered in this guide:

1. Check the GitHub repository for open issues
2. Review the FastAPI documentation: https://fastapi.tiangolo.com/
3. Look at the project's GitHub issues or create a new one
4. Join the community forums or Discord channels related to FastAPI