from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
import csv
from datetime import datetime
from collections import defaultdict

from .models import Expense


def home(request):
    if request.user.is_authenticated:
        return redirect('tracker')
    return render(request, 'home.html')


@csrf_exempt
def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not username or not email or not password or not confirm_password:
            messages.error(request, 'All fields are required for signup.')
            return redirect('home')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('home')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists. Choose another.')
            return redirect('home')

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect('tracker')

    return redirect('home')


@csrf_exempt
def signin_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'Username and password are required.')
            return redirect('home')

        try:
            user = authenticate(request, username=username, password=password)
            if user is None:
                messages.error(request, 'Invalid username or password. Please try again.')
                return redirect('home')

            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('tracker')
        except Exception as e:
            messages.error(request, 'An error occurred during login. Please try again.')
            return redirect('home')

    return redirect('home')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required(login_url='home')
def tracker(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date', '-created_at')
    total = sum(e.amount for e in expenses)
    daily = sum(e.amount for e in expenses if e.date == timezone.localdate())
    categories = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + float(e.amount)

    return render(request, 'tracker.html', {
        'expenses': expenses,
        'total': total,
        'daily': daily,
        'categories': categories,
        'now': timezone.now(),
    })


@login_required(login_url='home')
def add_expense(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        amount = request.POST.get('amount')
        category = request.POST.get('category', '').strip() or 'Other'
        date = request.POST.get('date')
        note = request.POST.get('note', '').strip()

        if not title or not amount or not date:
            messages.error(request, 'Title, amount and date are required.')
            return redirect('tracker')

        try:
            exp = Expense.objects.create(
                user=request.user,
                title=title,
                amount=amount,
                category=category,
                date=date,
                note=note,
            )
            messages.success(request, 'Expense added successfully.')
        except Exception as e:
            messages.error(request, f'Could not add expense: {e}')

    return redirect('tracker')


@login_required(login_url='home')
def edit_expense(request, expense_id):
    try:
        exp = Expense.objects.get(pk=expense_id, user=request.user)
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
        return redirect('tracker')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        amount = request.POST.get('amount')
        category = request.POST.get('category', '').strip() or 'Other'
        date = request.POST.get('date')
        note = request.POST.get('note', '').strip()

        if not title or not amount or not date:
            messages.error(request, 'Title, amount and date are required.')
            return redirect('tracker')

        try:
            exp.title = title
            exp.amount = amount
            exp.category = category
            exp.date = date
            exp.note = note
            exp.save()
            messages.success(request, 'Expense updated successfully.')
        except Exception as e:
            messages.error(request, f'Could not update expense: {e}')

    return redirect('tracker')


@login_required(login_url='home')
def delete_expense(request, expense_id):
    try:
        exp = Expense.objects.get(pk=expense_id, user=request.user)
        exp.delete()
        messages.success(request, 'Expense deleted.')
    except Expense.DoesNotExist:
        messages.error(request, 'Expense not found.')
    return redirect('tracker')


@login_required(login_url='home')
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="expenses_{request.user.username}_{datetime.now().strftime("%Y%m%d")}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Title', 'Category', 'Amount (INR)', 'Note'])

    expenses = Expense.objects.filter(user=request.user).order_by('-date')
    for exp in expenses:
        writer.writerow([exp.date, exp.title, exp.category, f'₹{exp.amount}', exp.note])

    return response


@login_required(login_url='home')
def reports(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')

    # Monthly summary
    monthly = defaultdict(lambda: {'total': 0, 'count': 0, 'categories': defaultdict(float)})
    for exp in expenses:
        month_key = exp.date.strftime('%Y-%m')
        monthly[month_key]['total'] += float(exp.amount)
        monthly[month_key]['count'] += 1
        monthly[month_key]['categories'][exp.category] += float(exp.amount)

    # Sort months descending
    monthly_sorted = sorted(monthly.items(), key=lambda x: x[0], reverse=True)

    return render(request, 'reports.html', {
        'monthly': monthly_sorted,
    })

