from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.auth.decorators import login_required
from .serializers import (
    CompanyRegistrationSerializer,
    CompanySerializer
)
from .models import Company, CompanyUser


@ensure_csrf_cookie
def company_register(request):
    """View for company registration"""
    if request.user.is_authenticated:
        return redirect('/organization/dashboard/')
    
    if request.method == 'POST':
        serializer = CompanyRegistrationSerializer(data=request.POST)
        
        if serializer.is_valid():
            result = serializer.save()
            user = result['user']
            
            # Login user with Django session
            login(request, user)
            messages.success(request, 'Company registered successfully!')
            return redirect('/organization/dashboard/')
        else:
            # Pass errors to template
            for field, errors in serializer.errors.items():
                for error in errors if isinstance(errors, list) else [errors]:
                    messages.error(request, f"{field}: {error}")
    
    return render(request, 'organization/register.html')


@ensure_csrf_cookie
def company_login(request):
    """View for company login"""
    if request.user.is_authenticated:
        return redirect('/organization/dashboard/')
    
    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        
        if not phone or not password:
            messages.error(request, 'Please fill in all required fields.')
        else:
            # Authenticate user
            user = authenticate(request, username=phone, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    messages.success(request, 'Login successful!')
                    next_url = request.GET.get('next', '/organization/dashboard/')
                    return redirect(next_url)
                else:
                    messages.error(request, 'User account is disabled.')
            else:
                messages.error(request, 'Invalid phone number or password.')
    
    return render(request, 'organization/login.html')


@login_required
def company_dashboard(request):
    """Dashboard for logged in company users"""
    # Get user's company
    company = None
    if hasattr(request.user, 'owned_company'):
        company = request.user.owned_company.company
    else:
        company_user = CompanyUser.objects.filter(user=request.user, is_active=True).first()
        if company_user:
            company = company_user.company
    
    context = {
        'user': request.user,
        'company': company
    }
    
    return render(request, 'organization/dashboard.html', context)


def company_logout(request):
    """Logout view for company users"""
    logout(request)
    return redirect('/organization/login/')
