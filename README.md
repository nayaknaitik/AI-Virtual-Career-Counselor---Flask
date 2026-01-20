# Virtual Career Counselor

AI-Powered Career Guidance Platform built with Flask, Groq API, and AWS DynamoDB.

## Overview

Virtual Career Counselor provides:
- **AI-Powered Career Paths**: Generate personalized career roadmaps with skills, timeline, and progression
- **Course Recommendations**: Get tailored course suggestions based on your goals and learning style
- **Job Market Insights**: Real-time analysis of salary trends, in-demand skills, and hiring companies

## Tech Stack

- **Backend**: Flask 3.0.0 (Python)
- **AI Service**: Groq API (Mixtral 8x7b model)
- **Database**: AWS DynamoDB
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Deployment**: Gunicorn WSGI Server

## Prerequisites

- Python 3.8 or higher
- AWS Account with DynamoDB access
- Groq API Key ([Get one here](https://console.groq.com))
- AWS CLI configured (optional, for production deployment)

## Project Structure

```
capstoneProject/
├── app/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── counsel.py
│   │   ├── recommendations.py
│   │   ├── market.py
│   │   └── health.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── dynamodb_service.py
│   │   ├── groq_service.py
│   │   └── validation.py
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       ├── api.js
│   │       └── app.js
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── register.html
│       ├── login.html
│       ├── dashboard.html
│       └── counsel.html
├── logs/
├── app.py
├── config.py
├── wsgi.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone the Repository

```bash
cd /home/naitiknayak/Desktop/capstoneProject
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Flask Configuration
FLASK_SECRET_KEY=your-secret-key-here-change-this
FLASK_DEBUG=True

# AWS Configuration
AWS_REGION=ap-south-1

# Groq API Configuration
GROQ_API_KEY=your-groq-api-key-here

# DynamoDB Tables
DYNAMODB_USER_TABLE=usertable
DYNAMODB_RECOMMENDATIONS_TABLE=recommendations
```

**Important**: 
- Replace `your-secret-key-here-change-this` with a secure random string
- Replace `your-groq-api-key-here` with your actual Groq API key

### 5. AWS DynamoDB Setup

#### Option A: Local Development (Using AWS Account)

If you have an AWS account, create the required DynamoDB tables:

**Table 1: usertable**

```bash
aws dynamodb create-table \
    --table-name usertable \
    --attribute-definitions \
        AttributeName=user_id,AttributeType=S \
        AttributeName=email,AttributeType=S \
    --key-schema \
        AttributeName=user_id,KeyType=HASH \
    --global-secondary-indexes \
        "[{\"IndexName\": \"email-index\",\"KeySchema\":[{\"AttributeName\":\"email\",\"KeyType\":\"HASH\"}], \
        \"Projection\":{\"ProjectionType\":\"ALL\"}, \
        \"ProvisionedThroughput\": {\"ReadCapacityUnits\": 5, \"WriteCapacityUnits\": 5}}]" \
    --billing-mode PAY_PER_REQUEST \
    --region ap-south-1
```

**Table 2: recommendations**

```bash
aws dynamodb create-table \
    --table-name recommendations \
    --attribute-definitions \
        AttributeName=user_id,AttributeType=S \
        AttributeName=recommendation_id,AttributeType=S \
        AttributeName=recommendation_type,AttributeType=S \
        AttributeName=created_at,AttributeType=N \
    --key-schema \
        AttributeName=user_id,KeyType=HASH \
        AttributeName=recommendation_id,KeyType=RANGE \
    --global-secondary-indexes \
        "[{\"IndexName\": \"type-created-index\",\"KeySchema\":[{\"AttributeName\":\"recommendation_type\",\"KeyType\":\"HASH\"}, \
        {\"AttributeName\":\"created_at\",\"KeyType\":\"RANGE\"}], \
        \"Projection\":{\"ProjectionType\":\"KEYS_ONLY\"}, \
        \"ProvisionedThroughput\": {\"ReadCapacityUnits\": 5, \"WriteCapacityUnits\": 5}}]" \
    --billing-mode PAY_PER_REQUEST \
    --region ap-south-1
```

#### Option B: Testing Without AWS

For local testing without AWS, you can use DynamoDB Local or mock the DynamoDB service. However, full functionality requires actual AWS DynamoDB.

### 6. Configure AWS Credentials

Ensure your AWS credentials are configured:

```bash
aws configure
```

Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region: `ap-south-1`
- Default output format: `json`

Alternatively, set environment variables:

```bash
export AWS_ACCESS_KEY_ID=your-access-key
export AWS_SECRET_ACCESS_KEY=your-secret-key
export AWS_DEFAULT_REGION=ap-south-1
```

## Running the Application

### Development Mode

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run the Flask development server
python app.py
```

The application will be available at: **http://localhost:5000**

### Production Mode

```bash
# Using Gunicorn (recommended)
gunicorn --workers 4 --bind 0.0.0.0:5000 wsgi:app
```

## Testing the Application

### 1. Health Check

```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2026-01-20T...",
  "version": "1.0.0",
  "services": {
    "flask_app": "running",
    "dynamodb": "connected",
    "groq_api": "available"
  }
}
```

### 2. User Registration

Navigate to: http://localhost:5000/register

Or test via API:

```bash
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "password": "Test@123",
    "confirm_password": "Test@123"
  }'
```

### 3. User Login

Navigate to: http://localhost:5000/login

Or test via API:

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test@123"
  }'
```

### 4. Generate Career Path

After logging in, navigate to: http://localhost:5000/counsel

Fill in the form:
- Career Name: "Data Scientist"
- Experience Level: "Intermediate"
- Time Horizon: "6 months"

Click "Generate Career Path"

## API Routes

| Route | Method | Auth | Description |
|-------|--------|------|-------------|
| `/` | GET | No | Landing page |
| `/register` | GET/POST | No | User registration |
| `/login` | GET/POST | No | User login |
| `/logout` | GET | Yes | User logout |
| `/dashboard` | GET | Yes | Main dashboard |
| `/counsel` | GET | Yes | Career counseling page |
| `/generate_career_path` | POST | Yes | Generate AI career path |
| `/generate_recommendations` | POST | Yes | Generate course recommendations |
| `/job_market_trends` | POST | Yes | Get job market insights |
| `/save_recommendation` | POST | Yes | Save recommendation |
| `/get_saved_items` | GET | Yes | Get saved recommendations |
| `/api/health` | GET | No | Health check |

## Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `FLASK_SECRET_KEY` | Flask session secret key | dev-secret-key | Yes |
| `FLASK_DEBUG` | Enable debug mode | False | No |
| `AWS_REGION` | AWS region for DynamoDB | ap-south-1 | Yes |
| `GROQ_API_KEY` | Groq API key for AI | - | Yes |
| `DYNAMODB_USER_TABLE` | DynamoDB user table name | usertable | Yes |
| `DYNAMODB_RECOMMENDATIONS_TABLE` | DynamoDB recommendations table | recommendations | Yes |

## AWS IAM Permissions Required

Your AWS credentials need the following DynamoDB permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:Query",
        "dynamodb:Scan"
      ],
      "Resource": [
        "arn:aws:dynamodb:ap-south-1:*:table/usertable",
        "arn:aws:dynamodb:ap-south-1:*:table/usertable/index/*",
        "arn:aws:dynamodb:ap-south-1:*:table/recommendations",
        "arn:aws:dynamodb:ap-south-1:*:table/recommendations/index/*"
      ]
    }
  ]
}
```

## Troubleshooting

### Issue: "ModuleNotFoundError"

**Solution**: Make sure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: "DynamoDB Table Not Found"

**Solution**: Verify tables exist in your AWS account:
```bash
aws dynamodb list-tables --region ap-south-1
```

Create tables if missing (see AWS DynamoDB Setup section).

### Issue: "Groq API Error"

**Solution**: 
- Verify your Groq API key is valid
- Check your API quota hasn't been exceeded
- Ensure the key is correctly set in `.env`

### Issue: "Session Cookie Errors"

**Solution**: Ensure `FLASK_SECRET_KEY` is set in `.env` and is a strong random string.

### Issue: "AWS Credentials Not Found"

**Solution**: Configure AWS CLI or set environment variables:
```bash
export AWS_ACCESS_KEY_ID=your-key
export AWS_SECRET_ACCESS_KEY=your-secret
```

## Security Best Practices

1. **Never commit `.env` file** - Already in `.gitignore`
2. **Use strong SECRET_KEY** - Generate with `python -c "import secrets; print(secrets.token_hex(32))"`
3. **Enable HTTPS in production** - Set `SESSION_COOKIE_SECURE=True` in config
4. **Use IAM roles on EC2** - Instead of hardcoded credentials
5. **Rotate API keys regularly** - Groq and AWS keys
6. **Enable DynamoDB encryption** - At rest and in transit

## Deployment to AWS EC2

### Quick Deploy Steps

1. **Launch EC2 Instance** (Ubuntu 22.04, t2.small)
2. **Install Dependencies**:
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip python3-venv git -y
```

3. **Clone & Setup**:
```bash
git clone <your-repo-url> /opt/vcc
cd /opt/vcc
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. **Configure Environment** (create `.env` file)

5. **Run with Gunicorn**:
```bash
gunicorn --workers 4 --bind 0.0.0.0:80 wsgi:app
```

6. **Create Systemd Service** (for auto-start):
See PRD Section 8.3 for detailed systemd configuration.

## Features Walkthrough

### 1. User Registration & Login
- Secure password hashing with Werkzeug
- Email validation
- Session-based authentication
- 30-minute session timeout

### 2. Career Path Generation
- AI-powered roadmap generation
- Skills breakdown by timeline
- Course recommendations
- Career progression insights

### 3. Course Recommendations
- Personalized based on learning style
- Budget-aware suggestions
- Time-to-complete estimates
- Platform and rating information

### 4. Job Market Trends
- Salary analysis by experience level
- In-demand skills identification
- Top hiring companies
- Regional market insights

## Future Enhancements

- Resume upload and analysis
- LinkedIn profile integration
- Email notifications
- Multi-language support
- Mobile application
- Interview preparation module

## Support & Contact

For issues, questions, or contributions:
- Create an issue in the repository
- Email: naitiknayak@example.com (replace with actual email)

## License

This project is for educational and demonstration purposes.

## Acknowledgments

- **Groq** for providing the AI API
- **AWS** for cloud infrastructure
- **Flask** community for the excellent framework

---

**Last Updated**: January 2026  
**Version**: 1.0.0  
**Status**: Production Ready

