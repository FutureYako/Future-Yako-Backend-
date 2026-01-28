# User Registration Backend - Setup Guide

## Overview
This backend implements a multi-step user registration system with phone verification for students and employees in Tanzania.

## Features Implemented

### Step 1: Registration
- Phone number validation (format: 255XXXXXXXXX)
- Email validation (unique)
- Password validation:
  - Minimum 8 characters
  - At least 1 number
  - At least 1 symbol
  - Backend hashing
- Password confirmation
- User type selection (Student/Employee)
- Conditional fields based on user type:
  - **Student**: registration_number, university, region
  - **Employee**: company_name, region
- Country fixed to "Tanzania"
- Terms and conditions acceptance

### Step 2: Phone Verification
- 6-digit verification code sent via SMS
- Code expiration (15 minutes)
- Maximum 5 verification attempts
- Resend code functionality

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

3. Create a superuser:
```bash
python manage.py createsuperuser
```

4. Populate initial data (regions and universities):
```bash
python manage.py populate_initial_data
```

## API Endpoints

### Registration
**POST** `/api/register/`
```json
{
  "phone_number": "255622330425",
  "email": "user@example.com",
  "password": "Password123!",
  "confirm_password": "Password123!",
  "user_type": "student",  // or "employee"
  "terms_accepted": true,
  
  // Student fields (required if user_type is "student")
  "registration_number": "REG123456",
  "university": "University of Dar es Salaam",
  "region": "Dar es Salaam",
  
  // Employee fields (required if user_type is "employee")
  "company_name": "ABC Company",
  "region": "Dar es Salaam"
}
```

### Verify Phone
**POST** `/api/verify-phone/`
```json
{
  "phone_number": "255622330425",
  "verification_code": "123456"
}
```

### Resend Verification Code
**POST** `/api/resend-verification-code/`
```json
{
  "phone_number": "255622330425"
}
```

### List Regions
**GET** `/api/regions/`

### List Universities
**GET** `/api/universities/`
**GET** `/api/universities/?region=Dar es Salaam` (filter by region)

### JWT Authentication
**POST** `/api/token/` - Obtain JWT tokens
**POST** `/api/token/refresh/` - Refresh access token

## SMS Configuration

### Development Mode (Default)
SMS codes are logged to console. Check terminal/logs for verification codes.

### Production Mode
1. Set `USE_REAL_SMS = True` in `settings.py`
2. Install Twilio: `pip install twilio`
3. Set environment variables:
   - `TWILIO_ACCOUNT_SID`
   - `TWILIO_AUTH_TOKEN`
   - `TWILIO_PHONE_NUMBER`

## Testing

### Using curl:

1. Register a student:
```bash
curl -X POST http://localhost:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "255622330425",
    "email": "student@example.com",
    "password": "Password123!",
    "confirm_password": "Password123!",
    "user_type": "student",
    "terms_accepted": true,
    "registration_number": "REG123456",
    "university": "University of Dar es Salaam",
    "region": "Dar es Salaam"
  }'
```

2. Verify phone (use code from console/logs in dev mode):
```bash
curl -X POST http://localhost:8000/api/verify-phone/ \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "255622330425",
    "verification_code": "123456"
  }'
```

## Admin Interface
Access Django admin at `/admin/` to manage:
- Users
- Phone Verifications
- Regions
- Universities

## Notes
- Verification codes expire after 15 minutes
- Maximum 5 verification attempts per code
- In development mode, verification codes are returned in API responses and logged to console
- Password is hashed using Django's default password hasher
