

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .forms import CustomSignupForm
from django.contrib import messages
from .forms import TaskForm
from .models import Task
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy
from .forms import ProfileForm
from .models import Profile
from .forms import CustomPasswordChangeForm

# ---------------- HOME / TASKS ---------------- #

@login_required
def home(request):
    tasks = Task.objects.filter(user=request.user).order_by('-created_at')

    if request.method == "POST":
        form = TaskForm(request.POST, request.FILES)
        if form.is_valid():
            new_task = form.save(commit=False)
            new_task.user = request.user
            new_task.save()
            return redirect('home')
    else:
        form = TaskForm()

    return render(request, 'todoapp/home.html', {'tasks': tasks, 'form': form})

@login_required
def add_task(request):
    if request.method == 'POST':

        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('dashboard')
    else:
        form = TaskForm()
    return render(request, 'todoapp/add_task.html', {'form': form})

@login_required
def delete_task(request, task_id):
    task = Task.objects.get(id=task_id, user=request.user)
    task.delete()
    return redirect('home')


@login_required
def toggle_task(request, task_id):
    task = Task.objects.get(id=task_id, user=request.user)
    task.completed = not task.completed
    task.save()
    return redirect('home')

@login_required
def dashboard(request):
    user = request.user

    # ✅ Handle Avatar Upload
    if request.method == 'POST' and 'avatar' in request.FILES:
        profile = request.user.profile
        profile.avatar = request.FILES['avatar']
        profile.save()
        messages.success(request, "Profile picture updated successfully!")
        return redirect('dashboard')

    # ✅ Handle Task Form Submission
    if request.method == 'POST' and 'avatar' not in request.FILES:
        form = TaskForm(request.POST, request.FILES)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = user
            task.save()
            messages.success(request, "Task added successfully!")
            return redirect('dashboard')
    else:
        form = TaskForm()

    # ✅ Fetch Tasks
    tasks = Task.objects.filter(user=user)
    completed_tasks = tasks.filter(completed=True)
    pending_tasks = tasks.filter(completed=False)

    # ✅ Task Stats
    total_tasks = tasks.count()
    completed_count = completed_tasks.count()
    pending_count = pending_tasks.count()

    context = {
        'user': user,
        'form': form,
        'tasks': tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks.count,
        'pending_tasks': pending_tasks.count,
    }
    return render(request, 'todoapp/dashboard.html', context)

@login_required
def completed_tasks(request):
    filter_type = request.GET.get('filter', 'completed')

    if filter_type == 'pending':
        tasks = Task.objects.filter(user=request.user, completed=False)
        title = "Pending Tasks"
    else:
        tasks = Task.objects.filter(user=request.user, completed=True)
        title = "Completed Tasks"

    return render(request, 'todoapp/completed_tasks.html', {
        'tasks': tasks,
        'title': title,
    })

@login_required
def attend_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    
    if request.method == 'POST':
        task.completed = True
        task.save()
        return redirect('dashboard')  # Redirect back after marking complete

    return render(request, 'todoapp/attend_task.html', {'task': task}) 

@login_required
def settings_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')

        user = request.user
        user.username = username
        user.email = email
        user.save()

        messages.success(request, 'Your profile has been updated successfully!')
        return redirect('settings_page')

    return render(request, 'todoapp/settings.html')


class CustomPasswordChangeView(PasswordChangeView):
    form_class = CustomPasswordChangeForm
    template_name = 'todoapp/change_password.html'
    success_url = reverse_lazy('change_password')  # stay on same page
    def form_valid(self, form):
        messages.success(self.request, '✅ Your password has been updated successfully!')
        return super().form_valid(form)
    def form_invalid(self, form):
        messages.error(self.request, '⚠️ Please correct the errors below.')
        return super().form_invalid(form)



# ---------------- AUTHENTICATION ---------------- #

def signup_view(request):
    if request.method == 'POST':
        form = CustomSignupForm(request.POST)
        for field in form.fields.values():
            field.help_text = None

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
        else:
            # Collect form errors and show them using messages
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.capitalize()}: {error}")

    else:
        form = UserCreationForm()
        for field in form.fields.values():
            field.help_text = None

    return render(request, 'todoapp/signup.html', {'form': form})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            # Ensure profile exists
            Profile.objects.get_or_create(user=user)

            login(request, user)
            messages.success(request, f"Welcome {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'todoapp/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


def upload_avatar(request):
    # Ensure user has a profile
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Avatar updated successfully!")
            return redirect('upload_avatar')
        else:
            messages.error(request, "⚠️ Please correct the error below.")
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'todoapp/upload_avatar.html', {'form': form})
