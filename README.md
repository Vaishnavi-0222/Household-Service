# Household Services Application 🏠
### Service Management & Booking Platform

## 🧠 Overview
The **Household Services Application** is a multi-role platform designed to streamline the process of booking and managing household services such as plumbing, electrical work, and maintenance.

The system mirrors real-world service platforms and focuses on **workflow management**, **role separation**, and **data integrity**.

---

## 👥 User Roles

### 🔑 Admin
- Login with root access
- Create, update, and delete services
- Approve or block service professionals
- Monitor customers and professionals
- Handle fraudulent activity and poor reviews

### 🛠️ Service Professional
- Register and log in
- Accept or reject service requests
- Complete and close assigned services
- Build credibility through customer reviews

### 👤 Customer
- Register and log in
- Search services by name or location
- Create, update, and close service requests
- Post reviews after service completion

---

## ⚙️ Core Features
- 🔐 Role-based authentication
- 🧾 Service creation and pricing management
- 🔄 Complete service request lifecycle:
  - Requested → Assigned → Completed → Closed
- 🔍 Search and filter services
- ⭐ Review and feedback system
- 🛡️ Fraud detection and user blocking
- 📊 Structured relational database
- ✅ Frontend and backend validation

---

## 🛠️ Tech Stack

### Backend
- Flask
- SQLite
- SQLAlchemy

### Frontend
- Jinja2 Templates
- HTML, CSS
- Bootstrap

---

## 🗃️ Database Design (High-Level)
- Admin
- Customer
- Service Professional
- Service
- Service Request
- Review

---

## 🧩 Architecture Highlights
- MVC-based Flask application
- Clear separation of roles and workflows
- Scalable and normalized data models
- Secure request handling

---

## 🚀 Future Enhancements
- REST APIs for mobile integration
- Payment gateway simulation
- Advanced analytics dashboard
- Cloud deployment
- Improved search with location intelligence

---

## 👩‍💻 Author
**Vaishnavi Mishra**  
BS in Data Science & Applications, IIT Madras  
GitHub: https://github.com/Vaishnavi-0222
