# 🏠 Local Setup Guide for Beginners

*Step-by-step instructions to run this AWS project on your computer*

---

## 📋 Table of Contents

1. [Before You Start](#before-you-start)
2. [Installing Required Tools](#installing-required-tools)
3. [Setting Up Your Computer](#setting-up-your-computer)
4. [Starting Local Services](#starting-local-services)
5. [Running the Application](#running-the-application)
6. [Testing Everything Works](#testing-everything-works)
7. [Common Problems & Solutions](#common-problems--solutions)
8. [What to Try Next](#what-to-try-next)

---

## 🎯 Before You Start

### What You'll Need:
- **Computer** with Windows, Mac, or Linux
- **Internet connection** for downloading tools
- **4GB+ RAM** (8GB recommended)
- **10GB+ free disk space**
- **Basic command line knowledge** (don't worry, I'll guide you!)

### What This Guide Covers:
- ✅ Setting up Python environment
- ✅ Installing Docker for database services
- ✅ Starting MongoDB and Redis
- ✅ Running the Django application
- ✅ Testing API endpoints
- ✅ Understanding what's happening

---

## 🛠️ Installing Required Tools

### 1. Python (The Programming Language)

**Why we need it:** Our application is written in Python!

**How to install:**

#### On Windows:
```powershell
# Go to https://www.python.org/downloads/
# Download Python 3.9 or newer
# Run the installer and check "Add Python to PATH"
```

#### On Mac:
```bash
# Install Homebrew first (if you don't have it)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Then install Python
brew install python@3.9
```

#### On Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3.9 python3.9-pip python3.9-venv
```

**Verify installation:**
```bash
python3 --version
pip3 --version
```

### 2. Docker (Database Container Platform)

**Why we need it:** To run MongoDB and Redis without complex installations!

**How to install:**

#### On Windows:
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop/
2. Run the installer
3. Restart your computer when prompted

#### On Mac:
1. Download Docker Desktop from https://www.docker.com/products/docker-desktop/
2. Drag Docker to Applications folder
3. Start Docker from Applications

#### On Linux (Ubuntu/Debian):
```bash
# Update your system
sudo apt update

# Install Docker
sudo apt install docker.io docker-compose

# Add your user to docker group
sudo usermod -aG docker $USER

# Log out and log back in (or restart)
```

**Verify installation:**
```bash
docker --version
docker-compose --version
```

---

## 💻 Setting Up Your Computer

### Step 1: Open Your Terminal/Command Prompt

#### Windows:
- Press `Win + R`, type `cmd`, press Enter
- Or search for "Command Prompt" in Start menu

#### Mac:
- Open "Terminal" app (Applications → Utilities → Terminal)
- Or press `Cmd + Space`, type "terminal", press Enter

#### Linux:
- Press `Ctrl + Alt + T`
- Or open Terminal from your applications menu

### Step 2: Navigate to Project Directory

```bash
# If you're not already in the project folder
cd path/to/your/project

# Example on Windows:
cd C:\Users\YourName\Documents\aws-fullstack-django

# Example on Mac/Linux:
cd ~/Documents/aws-fullstack-django

# Check you're in the right place (you should see README.md, etc.)
ls
```

### Step 3: Create Python Virtual Environment

A virtual environment is like a **separate room** for your project where you can install packages without affecting your computer's main Python installation.

```bash
# Create the virtual environment
python3 -m venv venv

# Activate it (VERY IMPORTANT!)

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

**How to know it worked:** You should see `(venv)` at the beginning of your command prompt!

```
# Before activation:
C:\Users\YourName\project>

# After activation:
(venv) C:\Users\YourName\project>
```

### Step 4: Install Python Packages

```bash
# Upgrade pip first
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt
```

This will install Django, MongoDB drivers, Redis clients, and other tools we need.

---

## 🐳 Starting Local Services

We need to start MongoDB and Redis using Docker. Think of these as **mini-computers** running inside your computer.

### Step 1: Start MongoDB (Our Database)

```bash
# Pull the MongoDB image (download the database software)
docker pull mongo:latest

# Run MongoDB as a container
docker run -d \
  --name mongodb \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=password \
  mongo:latest
```

**What this command does:**
- `docker run`: Start a container
- `-d`: Run in background (detached)
- `--name mongodb`: Give it a friendly name
- `-p 27017:27017`: Connect port 27017 on your computer to port 27017 in the container
- `-e MONGO...`: Set default username and password

### Step 2: Start Redis (Our Cache)

```bash
# Pull the Redis image
docker pull redis:latest

# Run Redis as a container
docker run -d \
  --name redis \
  -p 6379:6379 \
  redis:latest
```

**What this command does:**
- Starts Redis on port 6379
- No password needed for local development

### Step 3: Verify Services Are Running

```bash
# Check running containers
docker ps

# You should see something like:
# CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS         PORTS                      NAMES
# abc123def456   mongo:latest   "docker-entrypoint.s…"   5 seconds ago   Up 4 seconds   0.0.0.0:27017->27017/tcp   mongodb
# xyz789uvw012   redis:latest   "docker-entrypoint.s…"   3 seconds ago   Up 2 seconds   0.0.0.0:6379->6379/tcp    redis
```

If you see both containers running, great! If not, check the troubleshooting section below.

---

## 🚀 Running the Application

### Step 1: Create Environment Configuration

Create a file called `.env` in your project root directory:

```bash
# On Windows (Command Prompt):
echo. > .env

# On Mac/Linux:
touch .env
```

Now add this content to the `.env` file:

```env
# Environment Configuration
ENVIRONMENT=testing
DEBUG=true
DJANGO_SETTINGS_MODULE=config.settings.testing

# Database Configuration
MONGODB_URI=mongodb://admin:password@localhost:27017/aws_fullstack_test?authSource=admin
MONGODB_NAME=aws_fullstack_test

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440

# Email Configuration (for development - prints to console)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@localhost

# API Configuration
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# AWS Configuration (for local testing, these are mocked)
AWS_ACCESS_KEY_ID=testing
AWS_SECRET_ACCESS_KEY=testing
AWS_DEFAULT_REGION=us-east-1
SQS_QUEUE_URL=http://localhost:9324/queue/default
SECRET_NAME=aws-fullstack-secrets
```

### Step 2: Prepare Django Database

```bash
# Create any necessary database tables (if using Django models)
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate
```

### Step 3: Start the Development Server

```bash
# Start the Django development server
python manage.py runserver
```

You should see something like:

```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
December 28, 2023 - 15:30:00
Django version 4.2.7, using settings 'config.settings.testing'
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

**🎉 Congratulations! Your application is now running!**

---

## 🧪 Testing Everything Works

Let's test our application to make sure everything is connected properly.

### Test 1: Health Check

Open a new terminal window (keep the server running in the first one) and run:

```bash
# Test the health endpoint
curl http://localhost:8000/health/
```

**Expected Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "testing",
  "services": {
    "cache": "healthy",
    "mongodb": "healthy"
  },
  "timestamp": "2023-12-28T15:30:00.000Z"
}
```

### Test 2: System Information

```bash
# Test the system info endpoint
curl http://localhost:8000/api/v1/system/info/
```

**Expected Response:**
```json
{
  "name": "AWS Full Stack Django API",
  "version": "1.0.0",
  "environment": "testing",
  "features": [
    "MongoDB Atlas",
    "AWS Lambda",
    "API Gateway",
    "ElastiCache (Redis)",
    "AWS Secrets Manager",
    "SQS Message Queuing"
  ],
  "endpoints": {
    "auth": "/api/v1/auth/",
    "users": "/api/v1/users/",
    "products": "/api/v1/products/",
    "tasks": "/api/v1/tasks/",
    "health": "/health/"
  }
}
```

### Test 3: User Registration

```bash
# Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!",
    "confirm_password": "SecurePass123!",
    "profile": {
      "first_name": "Test",
      "last_name": "User"
    }
  }'
```

**Expected Response:**
```json
{
  "user": {
    "user_id": "12345678-1234-1234-1234-123456789012",
    "email": "test@example.com",
    "profile": {
      "first_name": "Test",
      "last_name": "User",
      "full_name": "Test User"
    },
    "is_active": true,
    "is_verified": false,
    "role": "user",
    "created_at": "2023-12-28T15:30:00.000Z"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "message": "User registered successfully"
}
```

### Test 4: User Login

```bash
# Login with the user we just created
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!"
  }'
```

### Test 5: Create a Product

```bash
# Create a product (using the access token from login)
curl -X POST http://localhost:8000/api/v1/products/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -d '{
    "sku": "TEST-001",
    "name": "Test Product",
    "price": 29.99,
    "description": "This is a test product",
    "category": "Test Category"
  }'
```

Replace `YOUR_ACCESS_TOKEN_HERE` with the actual token from the login response.

---

## 🔧 Common Problems & Solutions

### Problem 1: Docker commands don't work

**Error:** `docker: command not found`

**Solution:**
1. Make sure Docker is installed and running
2. On Windows/Mac, start Docker Desktop application
3. On Linux, make sure Docker service is running: `sudo systemctl start docker`

### Problem 2: MongoDB connection failed

**Error:** `MongoDB connection failed`

**Solutions:**
1. Check if MongoDB container is running: `docker ps`
2. Check MongoDB logs: `docker logs mongodb`
3. Make sure port 27017 is not being used by another application

### Problem 3: Redis connection failed

**Error:** `Redis connection error`

**Solutions:**
1. Check if Redis container is running: `docker ps`
2. Check Redis logs: `docker logs redis`
3. Make sure port 6379 is not being used by another application

### Problem 4: Python virtual environment issues

**Error:** `(venv)` not showing, or `python not found`

**Solutions:**
1. Make sure you activated the virtual environment
2. Use `python3` instead of `python` if needed
3. Recreate the virtual environment:
   ```bash
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

### Problem 5: Port already in use

**Error:** `Port 8000 is already in use`

**Solutions:**
1. Stop any other Django servers running: `Ctrl+C`
2. Use a different port: `python manage.py runserver 8001`
3. Find what's using the port:
   - Windows: `netstat -ano | findstr :8000`
   - Mac/Linux: `lsof -i :8000`

### Problem 6: Permission errors

**Error:** `Permission denied` or `Access denied`

**Solutions:**
1. On Linux/Mac: Use `sudo` for Docker commands if needed
2. Make sure your user is in the docker group
3. On Windows: Run Command Prompt as Administrator

### Problem 7: Django server won't start

**Error:** Various Django startup errors

**Solutions:**
1. Make sure you're in the correct directory
2. Check your `.env` file has correct values
3. Try: `python manage.py check` to see configuration issues
4. Make sure virtual environment is activated

---

## 🎯 What to Try Next

Now that everything is working, here are some fun things to try:

### 1. Explore the API
Open your web browser and go to `http://localhost:8000/api/v1/system/info/` to see the API information.

### 2. Use a GUI Tool
Install a tool like **Postman** or **Insomnia** to make API requests with a nice interface instead of curl.

### 3. Check the Database
Use **MongoDB Compass** (free GUI tool) to connect to your local MongoDB and see the data:
- Connection string: `mongodb://admin:password@localhost:27017/`
- Database: `aws_fullstack_test`

### 4. Look at the Code
Explore these files to understand how everything works:
- `apps/core/models.py` - Database models
- `apps/core/views.py` - API endpoints
- `apps/core/serializers.py` - Data validation
- `apps/core/aws_utils.py` - AWS service integrations

### 5. Experiment!
Try modifying the code:
- Add new fields to user profiles
- Create new API endpoints
- Add more background tasks
- Experiment with different caching strategies

### 6. Read the Code
Start with `TECHNOLOGY_GUIDE.md` to understand how each AWS service works, then look at the actual implementation in the code.

---

## 💡 Pro Tips

1. **Keep Docker running** - No need to stop/start containers frequently
2. **Use Git** - Track your changes as you experiment
3. **Check logs** - Use `docker logs container_name` to see what's happening
4. **Start small** - Don't try to understand everything at once
5. **Break things** - It's the best way to learn how they work!

---

## 🆘 Need Help?

If you get stuck:
1. Check the error messages carefully
2. Look at the "Common Problems" section above
3. Search Google with the specific error message
4. Ask in forums like Stack Overflow
5. Remember: Every developer was a beginner once!

**Happy coding! 🎉**

---

*Next step: Read DEPLOYMENT_GUIDE.md when you're ready to deploy this to AWS!*