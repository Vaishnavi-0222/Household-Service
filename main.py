from flask import Flask, render_template, session, jsonify, request, redirect, url_for, flash
from application.model import db
from application.config import Config
from application.model import *  
from flask_sqlalchemy import SQLAlchemy
#from routes import routes
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.config.from_object(Config)

#db = SQLAlchemy(app)
db.init_app(app)
#app.register_blueprint(routes)
with app.app_context():
    db.create_all()# Create tables if they do not exist
    role_exist=Role.query.filter_by(role_name='customer').all()
    if len(role_exist)==0:
        role=Role(role_name='customer')
        db.session.add(role)
        db.session.commit()
    role_exist=Role.query.filter_by(role_name='professional').all()
    if len(role_exist)==0:
        role=Role(role_name='professional')
        db.session.add(role)
        db.session.commit()
    role_exist=Role.query.filter_by(role_name='admin').all()
    if len(role_exist)==0:
        role=Role(role_name='admin')
        db.session.add(role)
        db.session.commit()
    admin=User.query.filter_by(username='admin').first()
    if not admin:
        admin=User(email='admin@gmail.com',username='admin',password_hash='admin',name='admin',is_admin=True,role_id=3)
        db.session.add(admin)
        db.session.commit()
def auth_required(func):
    @wraps(func)
    def inner(*args,**kwargs):
        if 'user_id' not in session:
            flash('You need to login first!')
            return redirect(url_for('login'))
        return func(*args,**kwargs)
    return inner
def admin_required(func):
    @wraps(func)
    def inner(*args,**kwargs):
        if 'user_id' not in session:
            flash('You need to login first!')
            return redirect(url_for('login'))
        user=User.query.get(session['user_id'])
        if not user.is_admin:
            flash('You are not authorised to view this page.')
            return redirect(url_for('home'))
        return func(*args,**kwargs)
    return inner

@app.route('/')
def home():
    if 'user_id' in session:
        role_name = session.get('role_name')

        if role_name == 'admin':
            # Redirect Admin to their dashboard
            return redirect(url_for('dashboard'))

        elif role_name in ['customer', 'professional']:
            # Redirect Customer or Professional to their respective dashboards
            return redirect(url_for('dashboard'))
    
    # Render the home page for unauthenticated users
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    else:
        email = request.form.get('email', None)
        password = request.form.get('password', None)
        

        # Data Validation
        if not email:
            flash('Email is required')
            return redirect(url_for('login'))
        if not password:
            flash('Password is required')
            return redirect(url_for('login'))
        
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('Invalid email')
            return redirect(url_for('login'))
        if user.password_hash == password:
            if user.role_id==2:
                approved=Professional.query.filter_by(user_id=user.user_id).first().available
                if approved==False:
                    flash('professional not approved by admin!')
                    return redirect(url_for('login'))

            session['username'] = user.username
            session['role'] = user.role_id
            session['user_id']=user.user_id
            
            flash('Login Successfully')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid password')
            return redirect(url_for('login'))
    

@app.route('/register', methods=['GET', 'POST'])
def register_customer():
    if request.method == 'GET':
        return render_template('register.html')
    if request.method == 'POST':
        username=request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user=User(role_id=1,email=email,password_hash=password,username=username)
        db.session.add(user)
        db.session.commit()
        customer = Customer(
            user_id=user.user_id,
            full_name=request.form.get('full_name'),
            email=email,
            password=password,
            address=request.form.get('address'),
            pincode=request.form.get('pincode')
            )

        db.session.add(customer)
        db.session.commit()
        flash('Customer registration successful!Please login now.')
        return redirect(url_for('login'))  
    
    return render_template('register.html')
@app.route('/register_as_professional', methods=['GET', 'POST'])
def register_professional():
    if request.method == 'GET':
        return render_template('Register_as_professional.html')
    if request.method == 'POST':
        role = request.form.get('role')
        email = request.form.get('email')
        password = request.form.get('password')
        username=request.form.get('username')
        user=User(role_id=2,email=email,password_hash=password,username=username)
        db.session.add(user)
        db.session.commit()
        
        professional = Professional(user_id=user.user_id,
            pincode=request.form.get('pincode'),
            email=email,
            password=password,
            name=request.form.get('name'),
            experience_years=request.form.get('experience_years'),
            address=request.form.get('address'),
            available=False)
        db.session.add(professional)
        db.session.commit()
        flash('Professional registration successful!Please login now.')
        return redirect(url_for('login'))  
    
    return render_template('Register_as_professional.html')
@app.route('/home')
@auth_required
def dashboard():
    # Check if user is logged in
    user_id = session.get('user_id')
    if not user_id:
        # Redirect to login if no active session
        return redirect(url_for('login'))

    # Locate current user in database
    current_user = User.query.get(user_id)
    if not current_user:
        # If user is missing in the database, redirect to login
        return redirect(url_for('login'))

    # Obtain user role
    role = Role.query.get(current_user.role_id)
    if not role:
        return "User role not found"

    # Display appropriate dashboard based on role
    if role.role_name == 'admin':
        # Gather data for admin dashboard
        services = Service.query.all()
        professionals = Professional.query.all()
        service_requests = Booking.query.all()
        roles= Role.query.all()
    
        users = User.query.all()
        categories=Category.query.all()
        
        # Load admin dashboard template
        return render_template('admin_dashboard.html', services=services, professionals=professionals, service_requests=service_requests, users=users,categories=categories,roles=roles)

    if role.role_name == 'professional':
        # Gather data for the professional dashboard
        professional = Professional.query.filter_by(user_id=user_id).first()
        if not professional:
            return "Professional profile not found"

        # Filter bookings based on the professional's ID
        pending_requests = Booking.query.filter_by(professional_id=professional.professional_id, status="Pending").all()
        active_services = Booking.query.filter_by(professional_id=professional.professional_id, status="Active").all()
        closed_services = Booking.query.filter_by(professional_id=professional.professional_id, status="Closed").all()
        print(f"Closed services for professional {professional.professional_id}: {closed_services}")

        #closed_services = Booking.query.filter_by(professional_id=professional.professional_id, status="Closed").all()
        categories=Category.query.all()
        

        # Render the professional dashboard template
        return render_template(
            'professional_dashboard.html',
            professional=professional,
            pending_requests=pending_requests,
            active_services=active_services,
            closed_services=closed_services,
            categories=categories
        )
    approved_services = Service.query.filter_by(available=True).all()

    professionals = Professional.query.all()
    service_requests = Booking.query.all()
    users = User.query.all()
    customers = Customer.query.all()
    bookings=Booking.query.all()
    category=Category.query.all()
    # Render customer dashboard if no specific role
    return render_template('customer_dashboard.html',customer=current_user,services=approved_services, professionals=professionals, service_requests=service_requests, users=users, customers=customers,category=category,bookings=bookings)


@app.route('/search')
@auth_required
def search():
    # Check if user is logged in
    user_id = session.get('user_id')
    if not user_id:
        # Redirect to login if no active session
        return redirect(url_for('login'))

    # Locate current user in database
    current_user = User.query.get(user_id)
    if not current_user:
        # If user is missing in the database, redirect to login
        return redirect(url_for('login'))

    # Obtain user role
    role = Role.query.get(current_user.role_id)
    if not role:
        return "User role not found"

    # Display appropriate dashboard based on role
    if role.role_name == 'admin':
        # Gather data for admin dashboard
        search_text = request.args.get('search_text', '').strip()
        search_type = request.args.get('search_type', '')

        if search_type == 'professional':
            results = Professional.query.filter(
                Professional.name.ilike(f'%{search_text}%')
            ).all()
        else:
            results = []

        return render_template(
            'search_admin_dashboard.html',
            search_text=search_text,
            search_type=search_type,
            results=results,
        )
    elif role.role_name == 'professional':
        user_id=session.get('user_id')
        current_user=User.query.get(user_id)
        status = request.args.get('status', '').strip()
        query = request.args.get('query', '').strip()
        professional_id = current_user.user_id
        professional = Professional.query.filter_by(user_id=user_id).first()

        # Base query: Filter services assigned to the current professional
        services_query = Service.query.filter_by(professional_id=professional_id)

        # Filter by status if provided
        if status:
            services_query = services_query.filter(Booking.status.ilike(status))

        # Search by title or description if query is provided
        if query:
            services_query = services_query.filter(
                Service.title.ilike(f'%{query}%') | Service.description.ilike(f'%{query}%')
            )

        # Fetch results
        services = services_query.all()

        return render_template('professional_search.html', services=services, professional=professional)
    

@app.route('/block_professional/<int:professional_id>', methods=['POST'])
@admin_required
def block_professional(professional_id):
    professional = Professional.query.get_or_404(professional_id)
    professional.is_blocked = True  
    db.session.commit()
    flash(f'Professional "{professional.name}" has been blocked.', 'danger')
    return redirect(url_for('admin_dashboard'))


@app.route('/unblock_professional/<int:professional_id>', methods=['POST'])
@admin_required
def unblock_professional(professional_id):
    professional = Professional.query.get_or_404(professional_id)
    professional.is_blocked = False  
    db.session.commit()
    flash(f'Professional "{professional.name}" has been unblocked.', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/review_professional/<int:professional_id>', methods=['GET'])
@admin_required
def review_professional(professional_id):
    professional = Professional.query.get_or_404(professional_id)
    return render_template('review_professional.html', professional=professional)
  
    
@app.route('/summary')
def summary():
    return 'You are on summary page'
@app.route('/logout')
@auth_required
def logout():
    session.pop('username', None)
    session.pop('role', None)
    session.pop('user_id',None)
    flash('Logged out successfully!')
    return redirect(url_for('login'))
@app.route('/add_service/<category_name>', methods=['GET', 'POST'])
@auth_required
def add_service(category_name):
    user_id = session.get('user_id')
    current_user = User.query.get(user_id)
    if request.method == 'GET':
        
        return render_template('add_service.html', category_name=category_name, professional_id=current_user.professional.professional_id)
    if request.method == 'POST':
        service_name = request.form.get('service_name')
        description = request.form.get('description')
        price = request.form.get('price')
        category_name = request.form.get('category_name')
        professional_id = request.form.get('professional_id')

        # Ensure the category exists or create it
        category = Category.query.filter_by(category_name=category_name).first()
        if not category:
            category = Category(category_name=category_name)
            db.session.add(category)
            db.session.commit()

        # Create the new service with `available` set to False
        service = Service(
            title=service_name,
            category_name=category_name,
            description=description,
            price=price,
            category_id=category.category_id,
            professional_id=professional_id,
            available=False  # Explicitly set this to False
        )

        db.session.add(service)
        db.session.commit()

        flash('Service addition request submitted successfully! Awaiting admin approval.', 'success')
        return redirect(url_for('admin_dashboard'))

@app.route('/add_category', methods=['GET', 'POST'])
@admin_required
def add_category():
    if request.method == 'GET':
        return render_template('add_category.html')
    if request.method == 'POST':
        category_name=request.form.get('category_name')
        
        
        category=Category(category_name=category_name)
        db.session.add(category)
        db.session.commit()
        flash('New category added successful!')
        return redirect(url_for('admin_dashboard'))  
@app.route('/professional_dashboard')
@auth_required
def professional_dashboard():
    return render_template('professional_dashboard.html')
@app.route('/professional_search')
@auth_required
def professional_search():
    return render_template('professional_search.html')

@app.route('/search_admin_dashboard')
@admin_required
def search_admin_dashboard():
    return render_template('search_admin_dashboard.html')
@app.route('/admin_dashboard')
@admin_required
def admin_dashboard():
    return render_template('admin_dashboard.html')



@app.route('/profile', methods=['GET', 'POST'])
@auth_required
def profile():
    # Retrieve the user's ID from the session
    current_user_id = session.get('user_id')
    
    # Find the user in the database using the ID
    current_user = User.query.get(current_user_id)
    if request.method == 'POST':
        # Update user details from the form inputs
        current_user.name = request.form.get('name')
        current_user.email = request.form.get('email')
        current_user.address = request.form.get('address')
        current_user.pincode = request.form.get('pincode')
        
        # If a new password is provided, update it
        entered_password = request.form.get('password')
        if entered_password:
            current_user.password_hash = entered_password  # Make sure to hash before saving
        
        # Commit changes to the database
        db.session.commit()
        flash('Your profile has been successfully updated!')
        return redirect(url_for('dashboard'))
    
    # Pass the user object to the template for display
    return render_template('profile.html', user=current_user)
@app.route('/service/edit/<int:service_id>', methods=['GET'])
@admin_required
def show_edit_service_form(service_id):
    service_to_edit = Service.query.get(service_id)
    return render_template('edit_service.html', service=service_to_edit)
@app.route('/service/update/<int:service_id>', methods=['POST'])
@admin_required
def handle_service_update(service_id):
    service_to_update = Service.query.get_or_404(service_id)
    service_to_update.title = request.form.get('title')
    service_to_update.description = request.form.get('description')
    service_to_update.category = request.form.get('category')
    service_to_update.price = request.form.get('price')
    service_to_update.availability = request.form.get('availability')
    db.session.commit()
    flash('Your service has been successfully updated!', 'success')
    return redirect(url_for('dashboard'))
# Blocking the users based on fraudulent actions
@app.route('/block_user/<int:user_id>', methods=['POST'])
@admin_required
def block_user(user_id):
    user = User.query.get(user_id)
    user.is_blocked = True  
    db.session.commit()
    flash(f'User "{user.name}" has been blocked.', 'danger')
    return redirect(url_for('admin_dashboard'))


@app.route('/unblock_user/<int:user_id>', methods=['POST'])
@admin_required
def unblock_user(user_id):
    user = User.query.get(user_id)
    user.is_blocked = False  
    db.session.commit()
    flash(f'User "{user.name}" has been unblocked.', 'success')
    return redirect(url_for('admin_dashboard'))

#Removing the service
@app.route('/remove_service/<int:service_id>', methods=['GET', 'POST'])
@admin_required
def remove_service(service_id):
    service=Service.query.get(service_id)
    return render_template('delete_service.html', service=service)

@app.route('/finalize_service_removal/<int:service_id>', methods=['POST'])
@admin_required
def finalize_service_removal(service_id):
    service = Service.query.get(service_id)
    db.session.delete(service)
    db.session.commit()
    flash('The service has been successfully removed!', 'success')
    return redirect(url_for('dashboard'))
@app.route('/remove_category/<int:category_id>', methods=['GET', 'POST'])
@admin_required
def remove_category(category_id):
    category=Category.query.get(category_id)
    return render_template('delete_category.html', category=category)

@app.route('/finalize_category_removal/<int:category_id>', methods=['POST'])
@admin_required
def finalize_category_removal(category_id):
    category = Category.query.get(category_id)
    db.session.delete(category)
    db.session.commit()
    flash('The category has been successfully removed!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/approve_professional/<int:professional_id>', methods=['GET'])
@admin_required
def show_professional_approval(professional_id):
    professional = Professional.query.get(professional_id)
    return render_template('approve_professional.html', professional=professional)
@app.route('/approve_professional/<int:professional_id>', methods=['POST'])
@admin_required
def handle_professional_approval(professional_id):
    professional = Professional.query.get_or_404(professional_id)
    status = request.form.get('approval_status')
    admin_feedback = request.form.get('comments')
    if status == 'approved':
        professional.available = True  
    else:
        professional.available = False  
    professional.bio = admin_feedback  
    db.session.commit()
    flash(f'The professional has been {status}!', 'success')
    return redirect(url_for('dashboard'))




@app.route('/reject_professional/<int:professional_id>', methods=['GET'])
@admin_required
def show_professional_rejection(professional_id):
    professional = Professional.query.get(professional_id)
    return render_template('reject_professional.html', professional=professional)
@app.route('/reject_professional/<int:professional_id>', methods=['POST'])
@admin_required
def handle_professional_rejection(professional_id):
    professional = Professional.query.get(professional_id)
    status = request.form.get('rejection_status')
    admin_feedback = request.form.get('comments')
    if status == 'rejected':
        professional.available = False  
    else:
        professional.available = True 
    professional.bio = admin_feedback  
    db.session.commit()
    flash(f'The professional has been {status}!', 'success')
    return redirect(url_for('dashboard'))
#TO REJECT THE ADD SERVICE REQUEST BY PROFESSIONAL
@app.route('/reject_add_service/<int:service_id>', methods=['GET'])
@admin_required
def reject_service_form(service_id):
    """
    Display the rejection form for a service addition request submitted by a professional.
    """
    service = Service.query.get_or_404(service_id)
    return render_template('reject_service_request.html', service=service)


@app.route('/reject_add_service/<int:service_id>', methods=['POST'])
@admin_required
def handle_service_rejection(service_id):
    """
    Handle the rejection of a service addition request submitted by a professional.
    """
    service = Service.query.get_or_404(service_id)
    
    service.available = False  
    
    
    db.session.commit()  # Save changes to the database

    flash(f'The service "{service.title}" has been successfully rejected.', 'danger')
    return redirect(url_for('dashboard'))
#TO ACCEPT THE ADD SERVICE REQUEST BY PROFESSIONAL
@app.route('/accept_add_service/<int:service_id>', methods=['GET'])
@admin_required
def accept_service_form(service_id):
    """
    Display the rejection form for a service addition request submitted by a professional.
    """
    service = Service.query.get_or_404(service_id)
    return render_template('approve_service_request.html', service=service)


@app.route('/accept_add_service/<int:service_id>', methods=['POST'])
@admin_required
def handle_service_approval(service_id):
    """
    Handle the rejection of a service addition request submitted by a professional.
    """
    service = Service.query.get_or_404(service_id)
    
    service.available = True 
    
    db.session.commit()  # Save changes to the database

    flash(f'The service "{service.title}" has been successfully approved.', 'success')
    return redirect(url_for('dashboard'))
#delete the professional and all services related to them
@app.route('/remove_professional/<int:professional_id>', methods=['GET', 'POST'])
@admin_required
def remove_professional(professional_id):
    professional = Professional.query.get(professional_id)
    return render_template('delete_professional.html', professional=professional)
@app.route('/finalize_professional_removal/<int:professional_id>', methods=['POST'])
@admin_required
def finalize_professional_removal(professional_id):
    professional = Professional.query.get_or_404(professional_id)
    unassigned_user = User.query.filter_by(name='Unassigned').first()
    if not unassigned_user:
        unassigned_user = User(name='Unassigned', email='unassigned@example.com', password='placeholder')
        db.session.add(unassigned_user)
        db.session.commit()


    # Find or create an "unassigned" professional
    unassigned_professional = Professional(
    name='Unassigned',
    user_id=unassigned_user.user_id,
)
    db.session.add(unassigned_professional)
    db.session.commit()


    # Reassign services to the "unassigned" professional
    for service in professional.services:
        service.professional_id = unassigned_professional.professional_id

    # Delete the professional
    db.session.delete(professional)
    db.session.commit()

    flash('The professional has been successfully removed, and their services have been reassigned.', 'success')
    return redirect(url_for('dashboard'))


#TO ACCEPT AND REJECT SERVICE REQUESTS BY CUSTOMERS
@app.route('/accept_booking/<int:request_id>', methods=['POST'])
def accept_booking(request_id):
    """
    Accept a booking request by updating its status and moving it to active services.
    """
    user_id = session.get('user_id')
    professional=Professional.query.filter_by(user_id=user_id).first()
    booking = Booking.query.get_or_404(request_id)

    # Ensure the booking is in a pending state
    if booking.status != 'Pending':
        flash('Only pending bookings can be accepted.', 'warning')
        return render_template(
            'professional_dashboard.html',
            professional=professional)
    # Update booking status to 'active' and set the accepted date
    booking.status = 'Active'
    booking.accepted_date = datetime.utcnow()

    db.session.commit()
    flash(f'Booking for service "{booking.service.title}" has been accepted.', 'success')
    return render_template(
            'professional_dashboard.html',
            professional=professional)
@app.route('/reject_booking/<int:request_id>', methods=['POST'])
def reject_booking(request_id):
    """
    Reject a booking request by updating its status and optionally providing a reason.
    """
    user_id = session.get('user_id')
    professional=Professional.query.filter_by(user_id=user_id).first()
    booking = Booking.query.get_or_404(request_id)

    # Ensure the booking is in a pending state
    if booking.status != 'Pending':
        flash('Only pending bookings can be rejected.', 'warning')
        return render_template(
            'professional_dashboard.html',
            professional=professional)
    # Update booking status to 'rejected'
    booking.status = 'Rejected'

    # Optionally, you can collect a reason from the form
    reason = request.form.get('reason')
    if reason:
        booking.rejection_reason = reason

    db.session.commit()
    flash(f'Booking for service "{booking.service.title}" has been rejected.', 'danger')
    return render_template(
            'professional_dashboard.html',
            professional=professional)

#SEARCH FUNCTIONALITIES

@app.route('/execute_search', methods=['POST'])
@admin_required
def execute_search():
    search_text = request.form.get('search_text', '').strip()
    search_type = request.form.get('search_type')

    results = []
    if search_type == 'professional':
        results = Professional.query.filter(Professional.name.ilike(f'%{search_text}%')).all()
    elif search_type == 'service_request':
        results = Booking.query.filter(Booking.status.ilike(f'%{search_text}%')).all()
    # Add handling for other search types...

    return render_template(
        'search_admin_dashboard.html',
        search_text=search_text,
        search_type=search_type,
        results=results
    )

@app.route('/cancel_service_booking/<int:service_id>', methods=['GET'])
def cancel_service_booking(service_id):
    booked_service = Booking.query.get(service_id)
    if not booked_service:
        flash("Booking not found or has already been canceled.", "warning")
        return redirect(url_for('dashboard'))
    return render_template('cancel_service_booking.html', booking=booked_service)

@app.route('/cancel_booking/<int:service_id>', methods=['POST'])
def cancel_booking(service_id):
    try:
        booking = Booking.query.get(service_id)
        if not booking:
            flash("Unable to cancel: Booking not found or already canceled.", "warning")
            return redirect(url_for('dashboard'))

        # Debug logs
        print(f"Service ID: {service_id}")
        print(f"Found Booking: ID={booking.booking_id}, Status={booking.status}")

        # Update the status to "Closed"
        if booking.status == "Closed":
            flash("The booking is already canceled.", "info")
        else:
            booking.status = "Closed"
            booking.updated_at = datetime.utcnow()
            db.session.commit()
            flash("The booking has been successfully canceled and marked as 'Closed'.", "info")
    except Exception as e:
        flash(f"An error occurred while canceling the booking: {str(e)}", "danger")
        print(f"Error: {e}")
        db.session.rollback()
    return redirect(url_for('dashboard'))





#booking a service(service_request by customer)
@app.route('/service_booking/<int:service_id>', methods=['GET'])
def service_booking(service_id):
    selected_service = Service.query.get(service_id)
    return render_template('book_service.html', service=selected_service)

@app.route('/submit_booking/<int:service_id>', methods=['POST'])
def submit_booking(service_id):
    # Extract customer-provided booking details from the form
    client_name = request.form.get('customer_name')
    phone_number = request.form.get('contact_phone')
    service_location = request.form.get('location')
    customer_id=session['user_id']
    professional_id = Service.query.get(service_id).professional_id
    preferred_date = request.form.get('service_date')

#professional id comes from the services table, filerby(service_id)
    # Initialize a new booking object with the provided details
    booking_entry = Booking(
        customer_id=customer_id,
        professional_id=professional_id,

        customer_name=client_name,
        contact_number=phone_number,
        location=service_location,
        service_date=datetime.strptime(preferred_date, '%Y-%m-%d'),
        service_id=service_id,
        status='Pending',  # Set initial booking status
        created_at=datetime.utcnow()
    )
    db.session.add(booking_entry)
    db.session.commit()
    flash("Your booking has been successfully submitted!", "info")

    return redirect(url_for('dashboard', service_id=service_id))
from datetime import datetime

@app.route('/edit_booking/<int:service_id>', methods=['GET'])
def edit_booking(service_id):
    selected_service = Service.query.get_or_404(service_id)
    # Retrieve the existing booking for this service and customer
    existing_booking = Booking.query.filter_by(service_id=service_id, customer_id=session['user_id']).first()
    return render_template('edit_service_request.html', service=selected_service, booking=existing_booking)

@app.route('/edit_booking/<int:service_id>', methods=['POST'])
def update_booking(service_id):
    # Retrieve the existing booking for the given service and customer
    booking_entry = Booking.query.filter_by(service_id=service_id, customer_id=session['user_id']).first()

    if not booking_entry:
        flash("No existing booking found to update.", "danger")
        return redirect(url_for('dashboard'))

    # Update the booking with customer-provided details from the form
    booking_entry.customer_name = request.form.get('customer_name')
    booking_entry.contact_number = request.form.get('contact_phone')
    booking_entry.location = request.form.get('location')
    booking_entry.service_date = datetime.strptime(request.form.get('service_date'), '%Y-%m-%d')
    booking_entry.updated_at = datetime.utcnow()  # Track update time (optional)

    # Commit the changes to the database
    db.session.commit()

    flash("Your booking has been successfully updated!", "info")
    return redirect(url_for('dashboard'))

@app.route('/search_services', methods=['GET'])
@auth_required
def search_services():
    """
    Search available services based on category and/or service name.
    """
    user_id=session.get('user_id')
    current_user = User.query.get(user_id)

    category_id = request.args.get('category')
    service_name = request.args.get('service', '').strip()

    
    query = Service.query.filter_by(available=True)

    
    if category_id:
        query = query.filter(Service.category_id == category_id)

    
    if service_name:
        query = query.filter(Service.title.ilike(f'%{service_name}%'))

    
    services = query.all()

    customer=Customer.query.all()
    categories = Category.query.all()

    return render_template(
        'customer_dashboard.html',
        services=services,
        categories=categories,
        customer=customer,
        bookings=Booking.query.filter_by(customer_id=current_user.user_id).all()
    )
@app.route('/professional_search_services', methods=['GET'])
@auth_required
def professional_search_services():
    user_id=session.get('user_id')
    current_user=User.query.get(user_id)
    status = request.args.get('status', '').strip()
    query = request.args.get('query', '').strip()
    professional_id = current_user.user_id
    professional = Professional.query.filter_by(user_id=user_id).first()

    # Base query: Filter services assigned to the current professional
    services_query = Service.query.filter_by(professional_id=professional_id)

    # Filter by status if provided
    if status:
        services_query = services_query.filter(Booking.status.ilike(status))

    # Search by title or description if query is provided
    if query:
        services_query = services_query.filter(
            Service.title.ilike(f'%{query}%') | Service.description.ilike(f'%{query}%')
        )

    # Fetch results
    services = services_query.all()
    
    return render_template('professional_search.html', services=services, professional=professional)
@app.route('/close_service/<int:booking_id>', methods=['POST'])
@auth_required
def close_service(booking_id):
    booking = Booking.query.get_or_404(booking_id)

    # Debugging
    print(f"Session User ID: {session.get('user_id')}")
    print(f"Booking Professional ID: {booking.professional_id}")

    # Ensure types match
    if int(session['user_id']) != booking.professional.user_id:
        flash("You are not authorized to close this service.", "danger")
        return redirect(url_for('dashboard'))

    booking.status = "Closed"
    booking.updated_at = datetime.utcnow()

    db.session.commit()

    flash("The service has been successfully closed.", "success")
    return redirect(url_for('dashboard'))


if __name__ == '__main__':
   app.run(debug=True)