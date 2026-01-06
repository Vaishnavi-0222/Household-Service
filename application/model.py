from sqlalchemy import ForeignKey,DECIMAL
#from application.database import db
from datetime import datetime
#   db.session.add(user)
#from application.database import db
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
class User(db.Model):
    __tablename__='users'
    name=db.Column(db.String(100),nullable=True)
    user_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    role_id=db.Column(db.Integer,ForeignKey('roles.role_id'),nullable=False)
    username=db.Column(db.String(50),unique=True,nullable=False)
    password_hash=db.Column(db.String(260),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False)
    is_admin=db.Column(db.Boolean,nullable=False,default=False)
    is_blocked = db.Column(db.Boolean, default=False)
    # Relationships
    role = db.relationship("Role", back_populates="users")
    customer = db.relationship("Customer", back_populates="user", uselist=False)
    professional = db.relationship("Professional", back_populates="user", uselist=False,foreign_keys="Professional.user_id")

class Role(db.Model):
    __tablename__='roles'
    role_id=db.Column(db.Integer,primary_key=True,nullable=False)
    role_name=db.Column(db.String(25),nullable=False)
    # Relationships
    users = db.relationship("User", back_populates="role")
class Customer(db.Model):
    __tablename__='customers'
    customer_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    user_id=db.Column(db.Integer,ForeignKey('users.user_id'),nullable=False)
    full_name=db.Column(db.String(120))
    address=db.Column(db.Text)
    email=db.Column(db.String(150),unique=True,nullable=False)
    password=db.Column(db.String(50),nullable=False)
    pincode=db.Column(db.Integer,nullable=True)
    contact_number=db.Column(db.String(20),unique=True)
    # Relationships
    user = db.relationship("User", back_populates="customer")
    bookings = db.relationship("Booking", back_populates="customer",foreign_keys="Booking.customer_id")
class Professional(db.Model):
    __tablename__='professionals'
    professional_id=db.Column(db.Integer,primary_key=True,nullable=False)
    user_id=db.Column(db.Integer,ForeignKey('users.user_id'),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False)
    name=db.Column(db.String(100),nullable=True)
    password=db.Column(db.String(260),nullable=False)
    pincode=db.Column(db.Integer,nullable=True)
    #service_id=db.Column(db.Integer,ForeignKey('services.service_id'),autoincrement=True)
    bio=db.Column(db.Text)
    is_blocked = db.Column(db.Boolean, default=False)
    experience_years=db.Column(db.Integer)
    average_rating=db.Column(db.Float)
    address=db.Column(db.String(120),nullable=False)
    available=db.Column(db.Boolean,nullable=False)
    
    # Relationships
    user = db.relationship("User", back_populates="professional")
    services = db.relationship("Service", back_populates="professional",foreign_keys="Service.professional_id")
    bookings = db.relationship("Booking", back_populates="professional",foreign_keys="Booking.professional_id")

class Service(db.Model):
    __tablename__='services'
    service_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    professional_id=db.Column(db.Integer,ForeignKey('professionals.professional_id'),nullable=False)
    category_id=db.Column(db.Integer,ForeignKey('categories.category_id'))
    category_name=db.Column(db.String(70))
    customer_name=db.Column(db.String(150))
    contact_phone=db.Column(db.Integer)
    location=db.Column(db.Text)
    pincode=db.Column(db.Integer)
    rating=db.Column(db.Integer)
    available=db.Column(db.Boolean,default=False,nullable=False)
    title=db.Column(db.String(120))
    date=db.Column(db.Date)
    description=db.Column(db.Text)
    price=db.Column(db.DECIMAL(10,2))
    created_at=db.Column(db.TIMESTAMP,default=datetime.utcnow)
    # Relationships
    professional = db.relationship("Professional", back_populates="services")
    category = db.relationship("Category", back_populates="services")
    bookings = db.relationship("Booking", back_populates="service",foreign_keys='Booking.service_id')
    reviews = db.relationship("Review", back_populates="service",foreign_keys="Review.service_id")

class Category(db.Model):
    __tablename__='categories'
    category_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    category_name=db.Column(db.String(60))
    services = db.relationship("Service", back_populates="category")
class Booking(db.Model):
    __tablename__='bookings'
    booking_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    customer_id=db.Column(db.Integer,ForeignKey('customers.customer_id'),nullable=False)
    service_id=db.Column(db.Integer,ForeignKey('services.service_id'),nullable=False)
    professional_id=db.Column(db.Integer,ForeignKey('professionals.professional_id'),nullable=False)
    accepted_date=db.Column(db.Date)
    rejection_reason = db.Column(db.Text, nullable=True)
    #booking_time=db.Column(db.time)
    customer_name=db.Column(db.String(150))
    contact_number=db.Column(db.String(150))
    service_date=db.Column(db.Date)
    location=db.Column(db.Text)
    status=db.Column(db.String(25))
    created_at=db.Column(db.TIMESTAMP,default=datetime.utcnow)
    professional_name=db.Column(db.String(150))
    # Relationships
    customer = db.relationship("Customer", back_populates="bookings")
    service = db.relationship("Service", back_populates="bookings")
    professional = db.relationship("Professional", back_populates="bookings")
    payment = db.relationship("Payment", back_populates="booking", uselist=False)
class Payment(db.Model):
    __tablename__='payments'
    payment_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    booking_id=db.Column(db.Integer,ForeignKey('bookings.booking_id'))
    amount=db.Column(db.DECIMAL(10,2),nullable=False)
    payment_date=db.Column(db.TIMESTAMP,default=datetime.utcnow)
    payment_status=db.Column(db.String(25))
    transaction_id=db.Column(db.String(55))
    # Relationships
    booking = db.relationship("Booking", back_populates="payment")

class Review(db.Model):
    __tablename__='reviews'
    review_id=db.Column(db.Integer,primary_key=True,autoincrement=True)
    customer_id=db.Column(db.Integer,ForeignKey('customers.customer_id'))
    professional_id=db.Column(db.Integer,ForeignKey('professionals.professional_id'))
    service_id=db.Column(db.Integer,ForeignKey('services.service_id'),nullable=False)
    rating=db.Column(db.Integer)
    comment=db.Column(db.Text)
    review_date=db.Column(db.TIMESTAMP,default=datetime.utcnow)
    # Relationships
    service = db.relationship("Service", back_populates="reviews")




    





