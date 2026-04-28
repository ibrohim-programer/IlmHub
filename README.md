# 📚 Learning Management System (LMS) API

A powerful and scalable Learning Management System (LMS) built with **Django Rest Framework**.
This project provides APIs for managing users, courses, enrollments, assessments, and analytics.

---

## 🚀 Features

* 🔐 JWT Authentication (Login / Register)
* 👨‍🎓 User roles (Student, Teacher, Admin)
* 📚 Course management system
* 📝 Assessments & quizzes
* 📊 Analytics system
* 📦 Enrollment management
* 📧 Email integration (SMTP)

---

## 🛠️ Tech Stack

* **Backend:** Django, Django REST Framework
* **Auth:** JWT (SimpleJWT)
* **Database:** SQLite (default) / PostgreSQL (optional)
* **Docs:** drf-spectacular (Swagger & Redoc)

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup environment variables

Create `.env` file in root directory:

```
SECRET_KEY=your_secret_key
DEBUG=True
DB_NAME=db.sqlite3

EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_email_password
```

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Run server

```bash
python manage.py runserver
```

---

## 📄 API Documentation

* Swagger UI: `http://127.0.0.1:8000/api/schema/swagger-ui/`
* Redoc: `http://127.0.0.1:8000/api/schema/redoc/`

---

## 📁 Project Structure

```
config/          # Main project settings
users/           # Custom user model
courses/         # Course management
assessments/     # Exams and tests
enrollments/     # Enrollment logic
analytics/       # Analytics system
```

---

## 🔐 Security

* Sensitive data stored in `.env`
* `.env` is excluded from Git using `.gitignore`
* Uses JWT authentication for secure API access

---

## 📌 Future Improvements

* ✅ PostgreSQL integration
* ✅ Docker support
* ⏳ Frontend (React / Next.js)
* ⏳ Real-time notifications (WebSocket)

---

## 👨‍💻 Author

**Ibrohim Abduraximov**

* GitHub: https://github.com/your-username
* Email: [your_email@gmail.com](mailto:your_email@gmail.com)

---

## ⭐ Contributing

Contributions are welcome! Feel free to fork this repo and submit a pull request.

---

## 📜 License

This project is licensed under the MIT License.
