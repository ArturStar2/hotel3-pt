from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Service, Guess, Room, Category, Booking, ServiceProvision
from django.utils import timezone


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.role in ['manager']:
                return redirect('manager_clients')
            else:
                return redirect('guest_services')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home_view(request):
    if request.user.role in ['manager']:
        return redirect('manager_clients')
    else:
        return redirect('guest_services')


def guest_services_view(request):
    services = Service.objects.all()
    return render(request, 'guest_services.html', {'services': services})


# Функционал менеджера
@login_required
def manager_clients_view(request):
    clients = Guess.objects.all()
    return render(request, 'manager_clients.html', {'clients': clients})


@login_required
def manager_services_view(request):
    services = Service.objects.all()
    search_query = request.GET.get('search', '')

    if search_query:
        services = services.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    return render(request, 'manager_services.html', {
        'services': services,
        'search_query': search_query
    })


@login_required
def manager_rooms_view(request):
    rooms = Room.objects.all()
    categories = Category.objects.all()

    bed_count = request.GET.get('bed_count')
    category_id = request.GET.get('category')

    if bed_count:
        rooms = rooms.filter(bed_count=bed_count)
    if category_id:
        rooms = rooms.filter(category_id=category_id)

    return render(request, 'manager_rooms.html', {
        'rooms': rooms,
        'categories': categories,
        'current_bed_count': bed_count,
        'current_category': category_id
    })


@login_required
def set_service_view(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking')
        service_id = request.POST.get('service')
        count = request.POST.get('count', 1)

        booking = Booking.objects.get(id=booking_id)
        service = Service.objects.get(id=service_id)

        service_provision = ServiceProvision(
            booking=booking,
            service=service,
            count=count,
            date=timezone.now().date()
        )
        service_provision.save()

        return redirect('manager_services')

    bookings = Booking.objects.all()
    services = Service.objects.all()

    return render(request, 'set_service.html', {
        'bookings': bookings,
        'services': services
    })