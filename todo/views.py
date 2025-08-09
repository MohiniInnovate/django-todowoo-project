from sqlite3 import IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.contrib.auth import login, logout, authenticate
from .models import todo
from .forms import TodoForm
from django.utils import timezone
from django.contrib.auth.decorators import login_required

def home(request):
    return render(request, 'todo/home.html')

def signupuser(request):
    if request.method == 'GET':
        return render(request, 'todo/signupuser.html', { 'form': UserCreationForm()})
    else:
        #create a new user
        if request.POST['password1'] == request.POST['password2']:
            try:
                user = User.objects.create_user(request.POST['username'], password=request.POST['password1'])
                user.save()
                login(request, user)
                return redirect('currenttodos')
            except IntegrityError:
                return render(request, 'todo/signupuser.html', { 'form': UserCreationForm(), 'error': 'This user name is already taken. Please choose a different one.'})
        else:
            # Tell the user password doesn't match
            return render(request, 'todo/signupuser.html', { 'form': UserCreationForm(), 'error': 'Password did not match'})

def loginuser(request):
    if request.method == 'GET':
        return render(request, 'todo/loginuser.html', { 'form': AuthenticationForm()})
    else:
        user = authenticate(request, username=request.POST['username'],password=request.POST['password'])
        if user == None:
            return render(request, 'todo/loginuser.html', { 'form': AuthenticationForm(), 'error': 'Username and Password did not match'})
        else:
            login(request, user)
            return redirect('currenttodos')
@login_required
def logoutuser(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
@login_required    
def createtodos(request):
    if request.method == 'GET':
        return render(request, 'todo/createtodos.html', { 'form': TodoForm()})
    else:
        try:
            form = TodoForm(request.POST)
            newtodo = form.save(commit=False)
            newtodo.user = request.user
            newtodo.save()
            return redirect('currenttodos')
        except ValueError:
            return render(request, 'todo/createtodos.html', { 'form': TodoForm(), 'error': 'Bad Data, Please try again'})

@login_required
def currenttodos(request):
    Todos = todo.objects.filter(user=request.user, datecompleted__isnull = True)
    return render(request, 'todo/currenttodos.html', { 'todos': Todos })

@login_required
def viewtodo(request,todo_pk):
    Todo = get_object_or_404(todo, pk = todo_pk, user = request.user)
    if request.method == 'GET':
        form = TodoForm(instance=Todo)
        return render(request, 'todo/viewtodo.html', { 'todo': Todo, 'form':form })
    else:
        try:
            form = TodoForm(request.POST, instance=Todo)
            form.save()
            return redirect('currenttodos')
        except ValueError:
            return render(request, 'todo/viewtodo.html', { 'todo': Todo, 'form':form, 'error':'Bad info.' })
        
@login_required        
def completetodo(request,todo_pk):
    Todo = get_object_or_404(todo, pk = todo_pk, user = request.user)
    if request.method == 'POST':
        Todo.datecompleted = timezone.now()
        Todo.save()
        return redirect('currenttodos')
    
@login_required    
def deletetodo(request,todo_pk):
    Todo = get_object_or_404(todo, pk = todo_pk, user = request.user)
    if request.method == 'POST':
        Todo.delete()
        return redirect('currenttodos')

@login_required    
def completedtodos(request):
    Todos = todo.objects.filter(user=request.user, datecompleted__isnull = False).order_by('-datecompleted')
    return render(request, 'todo/completedtodos.html', { 'todos': Todos })


            
    

