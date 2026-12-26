from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path(
        'delete/<int:activity_id>/',
        views.delete_activity,
        name='delete_activity'
    ),

    path(
        'edit/<int:activity_id>/',
        views.edit_activity,
        name='edit_activity'
    ),

    path(
        'delete-expense/<int:expense_id>/',
        views.delete_expense,
        name='delete_expense'
    ),

    path(
        'edit-expense/<int:expense_id>/',
        views.edit_expense,
        name='edit_expense'
    ),
]