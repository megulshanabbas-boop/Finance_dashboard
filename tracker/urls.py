from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transactions/add/', views.transaction_add, name='transaction_add'),
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('transactions/<int:pk>/edit/', views.transaction_edit, name='transaction_edit'),
    path('transactions/<int:pk>/delete/', views.transaction_delete, name='transaction_delete'),
    path('budgets/', views.budget_list, name='budget_list'),
    path('budgets/add/', views.budget_add, name='budget_add'),
    path('budgets/<int:pk>/delete/', views.budget_delete, name='budget_delete'),
    path('api/dashboard/', views.dashboard_api, name='dashboard_api'),
    path('transactions/export/', views.transactions_export, name='transactions_export'),
    path('report/', views.monthly_report, name='monthly_report'),
    path('budgets/<int:pk>/edit/', views.budget_edit, name='budget_edit'),
]