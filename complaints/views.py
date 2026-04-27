from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import Complaint


def home(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('dashboard')
    return redirect('login')


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        login_type = request.POST.get('login_type')
        
        user = authenticate(request, username=username, password=password)
        if user:
            if login_type == 'admin':
                if user.is_staff:
                    login(request, user)
                    return redirect('admin_dashboard')
                else:
                    messages.error(request, 'You do not have admin privileges')
            elif login_type == 'user':
                if not user.is_staff:
                    login(request, user)
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Please use the Admin login button')
            else:
                login(request, user)
                if user.is_staff:
                    return redirect('admin_dashboard')
                return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'login.html')


def user_register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm_password')
        register_type = request.POST.get('register_type')
        
        if password != confirm:
            messages.error(request, 'Passwords do not match')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
        else:
            user = User.objects.create_user(username=username, password=password)
            if register_type == 'admin':
                user.is_staff = True
                user.save()
            messages.success(request, 'Account created. Please log in.')
            return redirect('login')
    return render(request, 'register.html')


@login_required
def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    data = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'dashboard.html', {'data': data})


@login_required
@staff_member_required
def admin_dashboard(request):
    complaints = Complaint.objects.all().order_by('-created_at')
    total = complaints.count()
    pending = complaints.filter(status='Pending').count()
    in_progress = complaints.filter(status='In Progress').count()
    resolved = complaints.filter(status='Resolved').count()
    return render(request, 'admin_dashboard.html', {
        'data': complaints,
        'total': total,
        'pending': pending,
        'in_progress': in_progress,
        'resolved': resolved,
    })


@login_required
def add_complaint(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        Complaint.objects.create(user=request.user, title=title, description=description)
        return redirect('dashboard')
    return render(request, 'add_complaint.html')


@login_required
@staff_member_required
def update_status(request, id):
    complaint = get_object_or_404(Complaint, id=id)
    if request.method == 'POST':
        status = request.POST.get('status')
        complaint.status = status
        if status == 'Resolved':
            complaint.resolved_by = request.user
        else:
            complaint.resolved_by = None
        complaint.save()
    return redirect('admin_dashboard')


@login_required
@staff_member_required
def delete_complaint(request, id):
    complaint = get_object_or_404(Complaint, id=id)
    if request.method == 'POST':
        complaint.delete()
    return redirect('admin_dashboard')

