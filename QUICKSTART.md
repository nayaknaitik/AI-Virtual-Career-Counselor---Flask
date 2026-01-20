# Quick Start Guide - Virtual Career Counselor

This guide will get you up and running in 5 minutes.

## Prerequisites

- Python 3.8+
- Groq API Key
- AWS Account (or skip step 6 for local testing)

## 5-Minute Setup

### 1. Install Dependencies

```bash
cd /home/naitiknayak/Desktop/capstoneProject
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Generate Secret Key

```bash
python generate_secret_key.py
```

Copy the generated key.

### 3. Create .env File

```bash
cp ENV_TEMPLATE.txt .env
```

Edit `.env` and replace:
- `FLASK_SECRET_KEY`: Paste the generated secret key
- `GROQ_API_KEY`: Your Groq API key from https://console.groq.com

### 4. Configure AWS

```bash
aws configure
```

Enter your AWS credentials when prompted.

### 5. Create DynamoDB Tables

```bash
# Create usertable
aws dynamodb create-table \
    --table-name usertable \
    --attribute-definitions AttributeName=user_id,AttributeType=S AttributeName=email,AttributeType=S \
    --key-schema AttributeName=user_id,KeyType=HASH \
    --global-secondary-indexes \
        "[{\"IndexName\": \"email-index\",\"KeySchema\":[{\"AttributeName\":\"email\",\"KeyType\":\"HASH\"}], \
        \"Projection\":{\"ProjectionType\":\"ALL\"}}]" \
    --billing-mode PAY_PER_REQUEST \
    --region ap-south-1

# Create recommendations table
aws dynamodb create-table \
    --table-name recommendations \
    --attribute-definitions AttributeName=user_id,AttributeType=S AttributeName=recommendation_id,AttributeType=S \
    --key-schema AttributeName=user_id,KeyType=HASH AttributeName=recommendation_id,KeyType=RANGE \
    --billing-mode PAY_PER_REQUEST \
    --region ap-south-1
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

Navigate to: **http://localhost:5000**

## First Steps

1. Click **"Get Started"** to register
2. Create an account with email/password
3. Login with your credentials
4. Click **"Explore Career Paths"**
5. Enter "Data Scientist" and generate your first career path!

## Stopping the Server

Press `Ctrl+C` in the terminal.

## Troubleshooting

**Error: "No module named 'flask'"**
- Make sure virtual environment is activated: `source venv/bin/activate`

**Error: "Table not found"**
- Run the DynamoDB table creation commands (step 5)

**Error: "Groq API error"**
- Verify your Groq API key is valid and set in `.env`

**Error: "AWS credentials not found"**
- Run `aws configure` and enter your credentials

## What's Next?

- Read the full [README.md](README.md) for detailed documentation
- Explore all features: career paths, course recommendations, job market trends
- Deploy to AWS EC2 for production use

---

**Need Help?** Check the [README.md](README.md) for comprehensive documentation.

