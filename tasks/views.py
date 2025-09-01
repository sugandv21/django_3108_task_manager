from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView, DetailView
from .models import Task
from .forms import TaskForm, TaskFilterForm
from django.contrib.auth.forms import UserCreationForm
from django.utils.timezone import now

@login_required
def home(request):
    total_tasks = Task.objects.filter(user=request.user).count()
    completed_tasks = Task.objects.filter(user=request.user, is_completed=True).count()
    pending_tasks = Task.objects.filter(user=request.user, is_completed=False).count()
    upcoming_tasks = Task.objects.filter(user=request.user, due_date__gte=now().date(), is_completed=False).order_by("due_date")[:5]

    context = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "upcoming_tasks": upcoming_tasks,
    }
    return render(request, "tasks/layout/home.html", context)

class TaskListView(ListView):
    model = Task
    template_name = "tasks/layout/task_list.html"
    context_object_name = "tasks"

    def get_queryset(self):
        queryset = Task.objects.filter(user=self.request.user).order_by("is_completed", "due_date")
        form = TaskFilterForm(self.request.GET)
        if form.is_valid() and form.cleaned_data["due_date"]:
            queryset = queryset.filter(due_date=form.cleaned_data["due_date"])
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = TaskFilterForm(self.request.GET)
        return context


class TaskDetailView(DetailView):
    model = Task
    template_name = "tasks/layout/task_detail.html"

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, "Task created successfully!")
            return redirect("task_list")
    else:
        form = TaskForm()
    return render(request, "tasks/layout/task_form.html", {"form": form})

@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated successfully!")
            return redirect("task_detail", pk=task.pk)
    else:
        form = TaskForm(instance=task)
    return render(request, "tasks/layout/task_form.html", {"form": form})

@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted successfully!")
        return redirect("task_list")
    return render(request, "tasks/layout/task_confirm_delete.html", {"task": task})

@login_required
def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_completed = True
    task.save()
    messages.success(request, "Task marked as completed!")
    return redirect("task_list")

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully. Please log in.")
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "tasks/layout/register.html", {"form": form})
