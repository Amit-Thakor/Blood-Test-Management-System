# 🩸 Blood Test Management System

A comprehensive, modern web application for managing blood test bookings, results, and patient data. Built with **Next.js** frontend and **Django** backend.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Frontend](https://img.shields.io/badge/Frontend-Next.js%2014-black)
![Backend](https://img.shields.io/badge/Backend-Django%204.2-green)
![Database](https://img.shields.io/badge/Database-SQLite-blue)

## ✨ Features

### 🏥 **Patient Portal**
- **Easy Test Booking** - Schedule blood tests online with home collection or lab visit options
- **Digital Reports** - View and download test results with detailed analysis
- **Payment Management** - Secure payment processing with multiple payment methods
- **Health Analytics** - Track health trends over time with interactive charts
- **Notifications** - Real-time updates on test results and appointments

### 👨‍⚕️ **Healthcare Provider Features**
- **Test Management** - Manage available blood tests and categories
- **Result Processing** - Add and verify test results
- **Patient Management** - View patient history and manage bookings
- **Report Generation** - Generate comprehensive reports and analytics

### 🔧 **Admin Dashboard**
- **User Management** - Manage patients, doctors, and lab staff
- **System Analytics** - Monitor system performance and usage
- **Payment Processing** - Handle payments, refunds, and financial reports
- **Notification System** - Send system-wide notifications and updates

## 🚀 Quick Start

### Prerequisites
- **Node.js** (v18 or higher)
- **Python** (v3.8 or higher)
- **Git**

### 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/blood-test-management-system.git
   cd blood-test-management-system
   ```

2. **Setup Backend**
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   
   pip install -r requirements.txt
   python manage.py migrate --settings=blood_test_system.settings_simple
   python manage.py runserver --settings=blood_test_system.settings_simple
   ```

3. **Setup Frontend**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access the Application**
   - **Frontend**: http://localhost:3000
   - **Backend Admin**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/api

## 📁 Project Structure

```
blood-test-management-system/
├── 📂 frontend/                 # Next.js React application
│   ├── 📂 src/
│   │   ├── 📂 app/             # Next.js 14 app router
│   │   ├── 📂 components/      # Reusable UI components
│   │   ├── 📂 hooks/           # Custom React hooks
│   │   ├── 📂 lib/             # Utility functions and API
│   │   └── 📂 types/           # TypeScript type definitions
│   ├── 📄 package.json
│   └── 📄 tailwind.config.js
├── 📂 backend/                  # Django REST API
│   ├── 📂 apps/                # Django applications
│   │   ├── 📂 authentication/ # User authentication
│   │   ├── 📂 tests/          # Blood test management
│   │   ├── 📂 reports/        # Report generation
│   │   ├── 📂 payments/       # Payment processing
│   │   └── 📂 notifications/  # Notification system
│   ├── 📂 blood_test_system/  # Django project settings
│   ├── 📂 templates/          # HTML templates
│   ├── 📄 manage.py
│   └── 📄 requirements.txt
├── 📄 README.md
└── 📄 .gitignore
```

## 🛠️ Technology Stack

### Frontend
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: Custom component library
- **Icons**: Heroicons
- **Animations**: Framer Motion
- **State Management**: React Query + Context API
- **Form Handling**: React Hook Form

### Backend
- **Framework**: Django 4.2
- **API**: Django REST Framework
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT + Session Authentication
- **File Storage**: Django File Storage
- **Task Queue**: Celery (optional)
- **Caching**: Redis (optional)

### DevOps & Tools
- **Version Control**: Git
- **Package Management**: npm (frontend), pip (backend)
- **Code Quality**: ESLint, Prettier, Black
- **Testing**: Jest (frontend), pytest (backend)

## 🔧 Configuration

### Environment Variables

**Frontend (.env.local)**
```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api
NEXT_PUBLIC_APP_URL=http://localhost:3000
NEXT_PUBLIC_APP_NAME=Blood Test Management System
```

**Backend (.env)**
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

## 📚 API Documentation

The API provides comprehensive endpoints for all system functionality:

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/register/` - User registration
- `GET /api/auth/profile/` - Get user profile
- `POST /api/auth/logout/` - User logout

### Tests Management
- `GET /api/tests/` - List available tests
- `POST /api/tests/book/` - Book a new test
- `GET /api/tests/bookings/` - Get user bookings

### Reports
- `GET /api/reports/` - Get user reports
- `GET /api/reports/{id}/` - Get specific report
- `GET /api/reports/{id}/download/` - Download report PDF

### Payments
- `GET /api/payments/` - Payment history
- `POST /api/payments/process/` - Process payment
- `POST /api/payments/refund/` - Request refund

## 🧪 Testing

### Frontend Testing
```bash
cd frontend
npm run test
npm run test:coverage
```

### Backend Testing
```bash
cd backend
python manage.py test
pytest --cov=apps
```

## 🚀 Deployment

### Frontend (Vercel/Netlify)
```bash
npm run build
npm run start
```

### Backend (Heroku/DigitalOcean)
```bash
pip install gunicorn
gunicorn blood_test_system.wsgi:application
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Your Name** - *Initial work* - [YourGitHub](https://github.com/yourusername)

## 🙏 Acknowledgments

- Built with modern web technologies
- Inspired by the need for better healthcare management systems
- Thanks to the open-source community for amazing tools and libraries

## 📞 Support

If you have any questions or need help with setup, please:
1. Check the [Issues](https://github.com/yourusername/blood-test-management-system/issues) page
2. Create a new issue if your problem isn't already addressed
3. Provide detailed information about your environment and the issue

---

**⭐ Star this repository if you find it helpful!**
