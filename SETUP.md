# Blood Test Management System - Setup Guide

This guide will help you set up the Blood Test Management System on your local development environment.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.9+** (for Django backend)
- **Node.js 18+** (for Next.js frontend)
- **PostgreSQL 12+** (recommended) or SQLite (for development)
- **Redis** (optional, for production features)
- **Git** (for version control)

## Backend Setup (Django)

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env file with your configuration
# Update the following variables:
# - SECRET_KEY (generate a new one)
# - DATABASE_URL (if using PostgreSQL)
# - EMAIL_* settings (for email notifications)
# - REDIS_URL (if using Redis)
```

### 5. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data (optional)
python manage.py setup_sample_data
```

### 6. Start Development Server

```bash
python manage.py runserver
```

The Django backend will be available at `http://localhost:8000`

## Frontend Setup (Next.js)

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
# or
yarn install
```

### 3. Environment Configuration

```bash
# Create environment file
cp .env.example .env.local

# Update the following variables:
# - NEXT_PUBLIC_API_URL=http://localhost:8000/api
# - NEXT_PUBLIC_APP_URL=http://localhost:3000
```

### 4. Start Development Server

```bash
npm run dev
# or
yarn dev
```

The Next.js frontend will be available at `http://localhost:3000`

## Database Configuration

### SQLite (Development)

SQLite is configured by default and requires no additional setup.

### PostgreSQL (Recommended for Production)

1. Install PostgreSQL
2. Create a database:
   ```sql
   CREATE DATABASE blood_test_db;
   CREATE USER blood_test_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE blood_test_db TO blood_test_user;
   ```
3. Update `DATABASE_URL` in `.env`:
   ```
   DATABASE_URL=postgresql://blood_test_user:your_password@localhost:5432/blood_test_db
   ```

## Email Configuration

For email notifications to work, configure your email settings in `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@bloodtest.com
```

## Redis Configuration (Optional)

For background tasks and caching:

1. Install Redis
2. Update `REDIS_URL` in `.env`:
   ```
   REDIS_URL=redis://localhost:6379/0
   ```

## Sample Data

To populate the system with sample data for testing:

```bash
cd backend
python manage.py setup_sample_data
```

This will create:
- Sample users (admin, lab staff, patients)
- Test categories and blood tests
- Test packages
- Lab locations
- Payment methods
- Discount codes
- Notification templates

## Demo Accounts

After running the sample data command, you can use these demo accounts:

### Admin Account
- **Email**: `admin@bloodtest.com`
- **Password**: `admin123`
- **Role**: Administrator

### Lab Staff Account
- **Email**: `labtech1@bloodtest.com`
- **Password**: `staff123`
- **Role**: Lab Technician

### Patient Accounts
- **Email**: `patient1@example.com`
- **Password**: `patient123`
- **Role**: Patient

## API Documentation

Once the backend is running, you can access the API documentation at:
- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`

## Development Workflow

### Backend Development

1. **Create new Django apps**:
   ```bash
   python manage.py startapp app_name
   ```

2. **Run migrations after model changes**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Run tests**:
   ```bash
   python manage.py test
   ```

### Frontend Development

1. **Add new dependencies**:
   ```bash
   npm install package-name
   ```

2. **Run type checking**:
   ```bash
   npm run type-check
   ```

3. **Run linting**:
   ```bash
   npm run lint
   ```

## Production Deployment

### Backend (Django)

1. **Environment Variables**:
   ```env
   DEBUG=False
   ALLOWED_HOSTS=your-domain.com
   SECRET_KEY=your-production-secret-key
   DATABASE_URL=your-production-database-url
   ```

2. **Static Files**:
   ```bash
   python manage.py collectstatic
   ```

3. **Use a production WSGI server**:
   ```bash
   gunicorn blood_test_system.wsgi:application
   ```

### Frontend (Next.js)

1. **Build the application**:
   ```bash
   npm run build
   ```

2. **Start production server**:
   ```bash
   npm start
   ```

## Troubleshooting

### Common Issues

1. **Port already in use**:
   - Change the port in the run commands
   - Kill existing processes using the ports

2. **Database connection errors**:
   - Verify database credentials
   - Ensure database server is running
   - Check firewall settings

3. **Module not found errors**:
   - Ensure virtual environment is activated
   - Reinstall dependencies

4. **CORS errors**:
   - Verify `CORS_ALLOWED_ORIGINS` in Django settings
   - Check `NEXT_PUBLIC_API_URL` in frontend environment

### Getting Help

1. Check the logs for detailed error messages
2. Verify all environment variables are set correctly
3. Ensure all services (database, Redis) are running
4. Check the GitHub repository for known issues

## Next Steps

After successful setup:

1. Explore the admin panel at `http://localhost:8000/admin/`
2. Test the API endpoints using the documentation
3. Navigate through the frontend application
4. Create test bookings and explore the workflow
5. Customize the system according to your needs

## Development Tips

1. **Use the Django Debug Toolbar** for backend debugging
2. **Use React Developer Tools** for frontend debugging
3. **Keep the sample data** for testing different scenarios
4. **Use the API documentation** to understand available endpoints
5. **Check the console logs** for any JavaScript errors

## Security Considerations

1. **Change default passwords** in production
2. **Use environment variables** for sensitive data
3. **Enable HTTPS** in production
4. **Regularly update dependencies**
5. **Implement proper backup strategies**

For more detailed information, refer to the main README.md file and the documentation in the `/docs` directory.
