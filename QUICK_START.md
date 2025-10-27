# 🚀 Quick Start Guide

*Get the project running in 5 minutes*

---

## ⚡ Super Quick Start (For Experienced Developers)

```bash
# 1. Clone and setup
git clone <repository-url>
cd aws-fullstack-django
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Start services
docker run -d --name mongodb -p 27017:27017 mongo:latest
docker run -d --name redis -p 6379:6379 redis:latest

# 3. Configure environment
echo "MONGODB_URI=mongodb://localhost:27017/aws_fullstack_test" > .env
echo "REDIS_URL=redis://localhost:6379/0" >> .env
echo "DEBUG=true" >> .env
echo "DJANGO_SETTINGS_MODULE=config.settings.testing" >> .env

# 4. Run the app
python manage.py runserver

# 5. Test it
curl http://localhost:8000/health/
```

🎉 **Done! Your app is running on http://localhost:8000**

---

## 📚 Detailed Documentation

- **[TECHNOLOGY_GUIDE.md](./TECHNOLOGY_GUIDE.md)** - Learn how each AWS service works
- **[LOCAL_SETUP_GUIDE.md](./LOCAL_SETUP_GUIDE.md)** - Step-by-step setup instructions
- **[DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md)** - Deploy to AWS
- **[README.md](./README.md)** - Project overview and API endpoints

---

## 🧪 Testing the API

```bash
# Health check
curl http://localhost:8000/health/

# Register user
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "Pass123!", "confirm_password": "Pass123!"}'

# Create product
curl -X POST http://localhost:8000/api/v1/products/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"sku": "TEST-001", "name": "Test Product", "price": 29.99}'
```

---

## 🏗️ Project Structure

```
├── apps/core/           # Main application logic
├── config/             # Django configuration
├── scripts/deploy.sh   # AWS deployment script
├── template.yaml      # AWS SAM infrastructure
└── requirements.txt    # Python dependencies
```

---

## 🔧 Troubleshooting

**Issues?** Check the [LOCAL_SETUP_GUIDE.md](./LOCAL_SETUP_GUIDE.md#common-problems--solutions) for detailed solutions.

**Common fixes:**
```bash
# Docker not running? Start Docker Desktop
# Ports in use? Use different ports: 8001, 27018, 6380
# Python issues? Use python3 instead of python
# Permission errors? Use sudo on Linux/macOS
```

---

**Need help?** Start with [LOCAL_SETUP_GUIDE.md](./LOCAL_SETUP_GUIDE.md) for beginner-friendly instructions!