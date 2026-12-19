import csv
from datetime import date
from django.db.models import Sum, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse, HttpResponse
from django.utils.dateparse import parse_date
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


MONTH_LABELS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def _month_year(request):
    today = date.today()
    try:
        month = int(request.GET.get('month', today.month))
        year = int(request.GET.get('year', today.year))
    except ValueError:
        return today.month, today.year
    if not 1 <= month <= 12:
        month = today.month
    return month, year


def build_dashboard_data(user, month, year):
    month_qs = Transaction.objects.filter(user=user, date__month=month, date__year=year)
    income = month_qs.filter(transaction_type='income').aggregate(t=Sum('amount'))['t'] or 0
    expenses = month_qs.filter(transaction_type='expense').aggregate(t=Sum('amount'))['t'] or 0

    by_category = (month_qs.filter(transaction_type='expense')
                   .values('category__name')
                   .annotate(total=Sum('amount'))
                   .order_by('-total'))

    rows = (Transaction.objects.filter(user=user, date__year=year)
            .values('date__month', 'transaction_type')
            .annotate(total=Sum('amount')))
    trend = {m: {'income': 0.0, 'expense': 0.0} for m in range(1, 13)}
    for r in rows:
        trend[r['date__month']][r['transaction_type']] = float(r['total'])

    alerts = []
    for b in Budget.objects.filter(user=user, month=month, year=year):
        spent = month_qs.filter(transaction_type='expense', category=b.category) \
                        .aggregate(t=Sum('amount'))['t'] or 0
        percent = round(spent / b.monthly_limit * 100)
        if percent >= 80:
            alerts.append({
                'category': b.category.name,
                'percent': percent,
                'status': 'over' if percent >= 100 else 'warning',
            })

    return {
        'income': float(income),
        'expenses': float(expenses),
        'balance': float(income - expenses),
        'category_labels': [c['category__name'] for c in by_category],
        'category_totals': [float(c['total']) for c in by_category],
        'trend_labels': MONTH_LABELS,
        'trend_income': [trend[m]['income'] for m in range(1, 13)],
        'trend_expense': [trend[m]['expense'] for m in range(1, 13)],
        'alerts': alerts,
    }


@login_required
def dashboard(request):
    month, year = _month_year(request)
    data = build_dashboard_data(request.user, month, year)
    return render(request, 'tracker/dashboard.html', {
        'data': data, 'month': month, 'year': year,
        'income': data['income'], 'expenses': data['expenses'],
        'balance': data['balance'], 'alerts': data['alerts'],
    })


@login_required
def dashboard_api(request):
    month, year = _month_year(request)
    return JsonResponse(build_dashboard_data(request.user, month, year))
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
def _safe_date(value):
    try:
        return parse_date(value) if value else None
    except ValueError:
        return None


def _filtered_transactions(request):
    qs = (Transaction.objects.filter(user=request.user)
          .select_related('category').order_by('-date'))
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    ttype = request.GET.get('type', '')
    start = _safe_date(request.GET.get('start'))
    end = _safe_date(request.GET.get('end'))

    if q:
        qs = qs.filter(Q(description__icontains=q) | Q(category__name__icontains=q))
    if category.isdigit():
        qs = qs.filter(category_id=int(category))
    if ttype in ('income', 'expense'):
        qs = qs.filter(transaction_type=ttype)
    if start:
        qs = qs.filter(date__gte=start)
    if end:
        qs = qs.filter(date__lte=end)
    return qs


@login_required
def transaction_list(request):
    return render(request, 'tracker/transaction_list.html', {
        'transactions': _filtered_transactions(request),
        'categories': Category.objects.filter(user=request.user),
    })


@login_required
def transactions_export(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transactions.csv"'
    writer = csv.writer(response)
    writer.writerow(['Date', 'Type', 'Category', 'Amount', 'Description'])
    for t in _filtered_transactions(request):
        writer.writerow([t.date, t.transaction_type, t.category.name, t.amount, t.description])
    return response
@login_required
def monthly_report(request):
    month, year = _month_year(request)
    data = build_dashboard_data(request.user, month, year)
    transactions = (Transaction.objects
                    .filter(user=request.user, date__month=month, date__year=year)
                    .select_related('category').order_by('date'))
    categories = list(zip(data['category_labels'], data['category_totals']))
    return render(request, 'tracker/report.html', {
        'data': data, 'month': month, 'year': year,
        'transactions': transactions, 'categories': categories,
    })
@login_required
def budget_edit(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('budget_list')
    else:
        form = BudgetForm(instance=budget, user=request.user)
    return render(request, 'tracker/budget_form.html', {'form': form})