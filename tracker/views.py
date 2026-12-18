from datetime import date
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .models import Transaction, Category, Budget
from .forms import TransactionForm, BudgetForm

DEFAULT_CATEGORIES = ['Food', 'Transport', 'Books', 'Salary', 'Pocket Money', 'Freelance']

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            for name in DEFAULT_CATEGORIES:
                Category.objects.create(user=user, name=name)
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'tracker/register.html', {'form': form})


@login_required
def dashboard(request):
    return render(request, 'tracker/dashboard.html')
@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'tracker/transaction_list.html', {'transactions': transactions})


@login_required
def transaction_add(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            return redirect('transaction_list')
    else:
        form = TransactionForm(user=request.user)
    return render(request, 'tracker/transaction_form.html', {'form': form})
@login_required
def transaction_edit(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('transaction_list')
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    return render(request, 'tracker/transaction_form.html', {'form': form})


@login_required
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        return redirect('transaction_list')
    return render(request, 'tracker/transaction_confirm_delete.html', {'transaction': transaction})
@login_required
def budget_list(request):
    today = date.today()
    try:
        month = int(request.GET.get('month', today.month))
        year = int(request.GET.get('year', today.year))
    except ValueError:
        month, year = today.month, today.year

    budgets = Budget.objects.filter(user=request.user, month=month, year=year)
    rows = []
    for b in budgets:
        spent = Transaction.objects.filter(
            user=request.user, category=b.category, transaction_type='expense',
            date__month=month, date__year=year
        ).aggregate(total=Sum('amount'))['total'] or 0
        percent = round(spent / b.monthly_limit * 100)
        if percent >= 100:
            status = 'over'
        elif percent >= 80:
            status = 'warning'
        else:
            status = 'ok'
        rows.append({'budget': b, 'spent': spent, 'remaining': b.monthly_limit - spent,
                     'percent': percent, 'bar': min(percent, 100), 'status': status})
    return render(request, 'tracker/budget_list.html',
                  {'rows': rows, 'month': month, 'year': year})


@login_required
def budget_add(request):
    today = date.today()
    if request.method == 'POST':
        form = BudgetForm(request.POST, user=request.user)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            return redirect('budget_list')
    else:
        form = BudgetForm(user=request.user,
                          initial={'month': today.month, 'year': today.year})
    return render(request, 'tracker/budget_form.html', {'form': form})


@login_required
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        budget.delete()
        return redirect('budget_list')
    return render(request, 'tracker/budget_confirm_delete.html', {'budget': budget})