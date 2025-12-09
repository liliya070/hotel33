from functools import wraps
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q
from .models import Guest, Service, Room, RoomCategory, Booking
from .forms import AssignServiceForm



# ДЕКОРАТОР ДОСТУПА


def manager_required(view_func):
    @wraps(view_func)
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if hasattr(request.user, 'profile') and request.user.profile.role in ['manager', 'admin']:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Доступ запрещён. Требуется роль менеджера или администратора.")
        return redirect('services_list')
    return _wrapped_view



# ПУБЛИЧНЫЕ СТРАНИЦЫ


def services_list(request):
    query = request.GET.get('q')
    services = Service.objects.all()
    if query:
        services = services.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    show_search = (
        request.user.is_authenticated
        and hasattr(request.user, 'profile')
        and request.user.profile.role in ['manager', 'admin']
    )

    return render(request, 'hotel/services_list.html', {
        'services': services,
        'query': query,
        'show_search': show_search,
    })


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
            return redirect('services_list')
        else:
            messages.error(request, "Неверное имя пользователя или пароль.")
    return render(request, 'hotel/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, "Вы вышли из системы.")
    return redirect('login')



# СТРАНИЦЫ МЕНЕДЖЕРА


@manager_required
def client_list(request):
    guests = Guest.objects.select_related('document').all()
    return render(request, 'hotel/client_list.html', {'guests': guests})


@manager_required
def room_list(request):
    rooms = Room.objects.select_related('category').all()
    categories = RoomCategory.objects.all()

    bed_count = request.GET.get('bed_count')
    category_id = request.GET.get('category')

    if bed_count:
        rooms = rooms.filter(bed_count=bed_count)
    if category_id:
        rooms = rooms.filter(category_id=category_id)

    return render(request, 'hotel/room_list.html', {
        'rooms': rooms,
        'categories': categories,
        'selected_bed_count': bed_count,
        'selected_category': category_id,
    })


@manager_required
def assign_service(request):
    if request.method == 'POST':
        form = AssignServiceForm(request.POST)
        if form.is_valid():
            guest = form.cleaned_data['guest']
            service = form.cleaned_data['service']
            quantity = form.cleaned_data['quantity']
            service_date = form.cleaned_data['service_date']

            booking = guest.bookings.first()
            if not booking:
                messages.error(request, f"У клиента {guest.full_name} нет бронирований.")
            else:
                Booking.objects.create(
                    booking=booking,
                    service=service,
                    quantity=quantity,
                    service_date=service_date
                )
                messages.success(request, f"Услуга '{service.name}' назначена клиенту {guest.full_name}.")
                return redirect('assign_service')
    else:
        form = AssignServiceForm()

    return render(request, 'hotel/assign_service.html', {'form': form})