from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count,Q,Max
from django.contrib.auth.models import User
from .models import Profile, Doctor, Appointment, Medicine, Order,  Message
from django.db import IntegrityError
from django.http import JsonResponse



def home(request):
    return render(request, 'home.html')



def register(request):
    if request.method == 'POST':
        print("📥 POST received")
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role', '').strip().lower()
        print(f"📄 Data received — Username: {username} | Role raw: {role}")

        if role not in ['doctor', 'patient']:
            return render(request, 'register.html', {'error': 'Invalid role selected.'})

        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already taken.'})

        try:
            user = User.objects.create_user(username=username, password=password)          
            user.profile.role = role
            user.profile.save()
            if role == 'doctor':
                return redirect('doctorform')
                print(f"✅ Doctor model created for: {user.username}")

            print("✅ Registered:", user.username, "| Role:", user.profile.role)

            login(request, user)
            return redirect('doctor_dashboard' if role == 'doctor' else 'user_dashboard')

        except IntegrityError as e:
            print("❗ Registration failed:", str(e))
            return render(request, 'register.html', {'error': 'Something went wrong.'})

    return render(request, 'register.html')



def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            try:
                role = user.profile.role.lower()
                print(f"✅ Logged in as: {user.username}, role: {role}")

                if role == 'doctor':
                    print("➡ Redirecting to: doctor_dashboard")
                    return redirect('doctor_dashboard')
                elif role == 'patient':
                    print("➡ Redirecting to: user_dashboard")
                    return redirect('user_dashboard')
                else:
                    print("🚨 Unknown role")
                    return redirect('home')

            except Exception as e:
                print("❌ Error fetching profile or redirecting:", e)
                return redirect('home')
        else:
            print("❌ Invalid login")
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')



def logout_view(request):
    logout(request)
    return redirect('home')




@login_required
def dashboard(request):
    role = None
    try:
        role = request.user.profile.role
    except Profile.DoesNotExist:
        return redirect('home')
        #print("No profile found for user:", request.user.username)
    if role == 'doctor':
        return redirect('doctor_dashboard')
    elif role == 'patient':
        return redirect('user_dashboard')
    else:
        return redirect('home')  # fallback



@login_required
def user_dashboard(request):
    appointments = Appointment.objects.filter(patient=request.user)
    return render(request, 'user_dashboard.html', {'appointments': appointments})

@login_required
def doctor_dashboard(request):


    print("👨‍⚕ Entered doctor_dashboard view")
    try:
        doctor = Doctor.objects.get(user=request.user)
        print("✅ Doctor found:", doctor.user.username)
        appointments = Appointment.objects.filter(doctor=doctor)
        return render(request, 'doctor_dashboard.html', {'appointments': appointments})
    except Doctor.DoesNotExist:
        print("❌ Doctor profile missing for:", request.user.username)
        return redirect('home')

@login_required
def book_appointment(request):
    doctors = Doctor.objects.all()
    if request.method == "POST":
        doctor_id = request.POST['doctor']
        date = request.POST['date']
        time = request.POST['time']
        symptoms = request.POST['symptoms']
        doctor = Doctor.objects.get(id=doctor_id)
        Appointment.objects.create(
            patient=request.user,
            doctor=doctor,
            date=date,
            time=time,
            symptoms=symptoms
        )
        return redirect('user_dashboard')
    return render(request, 'book_appointment.html', {'doctors': doctors})




@login_required
def chat(request):

    receiver_id = request.GET.get("receiver")
    receiver_user = None
    messages = []

    # ✅ ADD THIS HERE
    if hasattr(request.user, 'doctor'):
    # doctor sees patients
        users = User.objects.filter(
        doctor__isnull=True
    ).exclude(id=request.user.id)

    else:
    # patient sees doctors
        users = User.objects.filter(
        doctor__isnull=False
    )

# unread message counts
    unread_counts = {}

    for user in users:
        unread_counts[user.id] = Message.objects.filter(
        sender=user,
        receiver=request.user,
        read=False
    ).count()

# latest message ordering
    users = users.annotate(
    last_message=Max(
        'sent_messages__timestamp',
        filter=Q(sent_messages__receiver=request.user)
    )
    ).order_by('-last_message')


    if receiver_id:
        try:
            receiver_user = User.objects.get(id=receiver_id)

            if request.method == "POST":
                message = request.POST.get("message")

                if message:
                    Message.objects.create(
                        sender=request.user,
                        receiver=receiver_user,
                        content=message
                    )

                return redirect(f"/chat/?receiver={receiver_id}")

            messages = Message.objects.filter(
                sender__in=[request.user, receiver_user],
                receiver__in=[request.user, receiver_user]
            ).order_by("timestamp")

            Message.objects.filter(
    sender=receiver_user,
    receiver=request.user,
    read=False
).update(read=True)

        except User.DoesNotExist:
            return render(request, "error.html", {
                "error": "User not found."
            })

    return render(request, "chat.html", {
        "users": users,
        "receiver": receiver_user,
        "messages": messages,
        "unread_counts": unread_counts,
    })


@login_required
def store(request):
    medicines = Medicine.objects.all()
    return render(request, 'store.html', {'medicines': medicines})

@login_required
def cart(request):
    if request.method == "POST":
        med_id = request.POST['medicine_id']
        quantity = int(request.POST['quantity'])
        medicine = Medicine.objects.get(id=med_id)
        Order.objects.create(user=request.user, medicine=medicine, quantity=quantity)
    orders = Order.objects.filter(user=request.user)
    return render(request, 'cart.html', {'orders': orders})

@login_required
def add_to_cart(request, med_id):
    medicine = Medicine.objects.get(id=med_id)
    Order.objects.create(user=request.user, medicine=medicine, quantity=1)
    return redirect('cart')


def chat_view(request, username):
    try:
        other_user=User.objects.get(username=username)
        room_name=f"{request.user.username}__{other_user.username}"
        return render(request,'chat.html',{
            'room_name':room_name,
            'other_user':other_user
        })
    except User.DoesNotExist:
        return redirect('home')



def test_template(request):
    return render(request,'core/chat.html')



def doctor_list(request):
    users=User.objects.exclude(id=request.user.id)
    return render(request,'doctor_list.html',{'users':users})

def user_list(request):
    users=User.objects.exclude(id=request.user.id)
    return render(request,"user_list.html",{"users":users})

def unread_counts(request):
    users=User.object.exclude(id=request.user.id)
    data={
        user.id:
        Message.objects.filter(sender=user,receiver=request.user,read=False).count()
        for user in users

    }
    return JsonResponse(data)


def medicine_store(request):
    query = request.GET.get('q', '')
    if query:
        medicines = Medicine.objects.filter(name__icontains=query)
    else:
        medicines = Medicine.objects.all()
    return render(request, 'store.html', {'medicines': medicines})


def medicine_list(request):

    query = request.GET.get('q')

    medicines = Medicine.objects.all()

    # SEARCH FILTER
    if query:
        medicines = medicines.filter(
            name__icontains=query
        )

    return render(request, 'core/store.html', {
        'medicines': medicines
    })

