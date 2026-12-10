
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings

from .models import (
    Service,
    Project,
    PricingPlan,
    BlogPost,
    CustomerReview
)

from .forms import RegisterForm, LoginForm, ContactForm


# HOME PAGE
def index(request):
    services = Service.objects.all().order_by('-created_at')

    search_query = request.GET.get('q', '')

    projects = Project.objects.all().order_by('-created_at')

    if search_query:
        projects = projects.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(technologies__icontains=search_query)
        )

    pricing_plans = PricingPlan.objects.all().order_by('price')

    blog_posts = BlogPost.objects.filter(
        is_published=True
    )[:3]

    reviews = CustomerReview.objects.filter(
        is_approved=True
    )

    return render(request, 'home/index.html', {
        'services': services,
        'projects': projects,
        'pricing_plans': pricing_plans,
        'blog_posts': blog_posts,
        'reviews': reviews,
        'search_query': search_query,
    })


# USER REGISTRATION
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'home/register.html', {'form': form})


# USER LOGIN
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:
                login(request, user)
                return redirect('home')

            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'home/login.html', {'form': form})


# USER LOGOUT
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Logged out successfully.')

    return redirect('home')


# USER DASHBOARD
@login_required
def dashboard_view(request):
    return render(request, 'home/dashboard.html')


# PROJECT DETAILS
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    return render(request, 'home/project_detail.html', {
        'project': project
    })


# BLOG LIST
def blog_list(request):
    posts = BlogPost.objects.filter(is_published=True)

    return render(request, 'home/blog_list.html', {
        'posts': posts
    })


# BLOG DETAILS
def blog_detail(request, pk):
    post = get_object_or_404(
        BlogPost,
        pk=pk,
        is_published=True
    )

    return render(request, 'home/blog_detail.html', {
        'post': post
    })


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)

        if form.is_valid():
            contact = form.save()

            try:
                send_mail(
                    subject=f"New Website Enquiry: {contact.subject}",
                    message=(
                        f"Name: {contact.name}\n"
                        f"Email: {contact.email}\n"
                        f"Subject: {contact.subject}\n\n"
                        f"Message:\n{contact.message}"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.CONTACT_EMAIL],
                    fail_silently=False,
                )

                messages.success(
                    request,
                    'Your message was sent successfully!'
                )

            except Exception:
                messages.warning(
                    request,
                    'Your message was saved, but email notification could not be sent.'
                )

            return redirect('home')

    else:
        form = ContactForm()

    return render(request, 'home/contact.html', {'form': form})


# GitHub update practice

# Practising Git branch and merge