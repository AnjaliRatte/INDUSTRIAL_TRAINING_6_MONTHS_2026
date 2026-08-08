from django.http import JsonResponse
from django.shortcuts import render, redirect,HttpResponse
from .models import Task
from .forms import TaskForm,SignupForm,LoginForm
from django.contrib.auth import authenticate
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.db.models import Case, When, Value, IntegerField


# Create your views here.

@login_required
def filter_tasks(request):

    filter_type = request.GET.get('filter', '')

    tasks = Task.objects.filter(
        user=request.user
    )

    if filter_type == 'pending':
        tasks = tasks.filter(status='Pending')

    elif filter_type == 'completed':
        tasks = tasks.filter(status='Completed')

    elif filter_type == 'high':
        tasks = tasks.filter(priority='High')

    elif filter_type == 'today':
        from django.utils import timezone

        tasks = tasks.filter(
            due_date=timezone.localdate()
        )

    results = []

    for task in tasks:
        results.append({
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'priority': task.priority,
            'status': task.status,
            'due_date': task.due_date.strftime('%Y-%m-%d'),
            'due_time': task.due_time.strftime('%H:%M'),
        })

    return JsonResponse(results, safe=False)


@login_required
def sort_tasks(request):

    sort = request.GET.get('sort', '')

    tasks = Task.objects.filter(
        user=request.user
    )

    if sort == 'name':
        tasks = tasks.order_by('title')


    elif sort == 'priority':

        priority_order = Case(

            When(priority='High', then=Value(1)),

            When(priority='Medium', then=Value(2)),

            When(priority='Low', then=Value(3)),

        )

        tasks = tasks.annotate(

            priority_order=priority_order

        ).order_by('priority_order')

    elif sort == 'due_date':
        tasks = tasks.order_by('due_date', 'due_time')

    elif sort == 'created_at':
        tasks = tasks.order_by('created_at')

    results = []

    for task in tasks:
        results.append({
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'priority': task.priority,
            'status': task.status,
            'due_date': task.due_date.strftime('%Y-%m-%d'),
            'due_time': task.due_time.strftime('%H:%M'),
        })

    return JsonResponse(results, safe=False)

def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')
    else :
        form = SignupForm()

    return render(request,'signup.html',{'form':form})


def logoutUser(request):
    logout(request)
    return redirect('/login/')

def loginUser(request):
    if request.method == 'POST':
        form = LoginForm(request,data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request,user)
            return redirect('/')
    else:
        form = LoginForm()

    return render(request,'login.html',{'form':form})

@login_required
def index(request):

    # ALL user's tasks
    all_tasks = Task.objects.filter(
        user=request.user
    )

    # Search
    search_query = request.GET.get('search', '')

    tasks = all_tasks.order_by('-created_at')

    if search_query:
        tasks = tasks.filter(
            title__icontains=search_query
        )

    # KPI counts should use ALL tasks
    total_tasks = all_tasks.count()
    pending_tasks = all_tasks.filter(status='Pending').count()
    completed_tasks = all_tasks.filter(status='Completed').count()
    high_priority_tasks = all_tasks.filter(priority='High').count()

    form = TaskForm()

    if request.method == 'POST':

        task_id = request.POST.get('task_id')

        if task_id:
            task = Task.objects.get(
                id=task_id,
                user=request.user
            )

            form = TaskForm(
                request.POST,
                instance=task
            )

        else:
            form = TaskForm(request.POST)

        if form.is_valid():

            task = form.save(commit=False)

            if not task_id:
                task.user = request.user

            task.save()

            return redirect('/')

    context = {
        'form': form,
        'tasks': tasks,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks,
        'high_priority_tasks': high_priority_tasks,
        'search_query': search_query,
    }

    return render(request, 'index.html', context)

@login_required
def search_tasks(request):

    query = request.GET.get('search', '').strip()

    tasks = Task.objects.filter(
        user=request.user
    )

    if query:
        tasks = tasks.filter(
            title__icontains=query
        ).annotate(
            relevance=Case(
                When(title__iexact=query, then=Value(1)),
                When(title__istartswith=query, then=Value(2)),
                default=Value(3),
                output_field=IntegerField()
            )
        ).order_by('relevance', 'title')

    results = []

    for task in tasks:
        results.append({
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'priority': task.priority,
            'status': task.status,
            'due_date': task.due_date.strftime('%Y-%m-%d'),
            'due_time': task.due_time.strftime('%H:%M'),
        })

    return JsonResponse(results, safe=False)


@login_required
def updatePriority(request, pk):

    if request.method == 'POST':

        task = Task.objects.get(
            id=pk,
            user=request.user
        )

        new_priority = request.POST.get('priority')

        if new_priority in ['High', 'Medium', 'Low']:
            task.priority = new_priority
            task.save()

    return redirect('/')


@login_required
def updateStatus(request, pk):

    if request.method == 'POST':

        task = Task.objects.get(
            id=pk,
            user=request.user
        )

        new_status = request.POST.get('status')

        if new_status in ['Pending', 'Completed']:
            task.status = new_status
            task.save()

    return redirect('/')

@login_required
def updateTask(request, pk):
    task = Task.objects.get(id=pk)
    form = TaskForm(instance=task)

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            return redirect('/')

    context = {'form': form}
    return render(request, 'update.html', context)

@login_required
def deleteTask(request, pk):
    task = Task.objects.get(id=pk)

    if request.method == 'POST':
        task.delete()
        return redirect('/')

    context = {'task': task}
    return render(request, 'confirmation.html', context)

def confirmation(request):
    return render(request,'confirmation.html')

