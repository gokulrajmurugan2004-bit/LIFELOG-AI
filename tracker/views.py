
import os
from decimal import Decimal, InvalidOperation

from google import genai

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.db.models.functions import TruncMonth

from .models import Activity, Expense


# AI Expense Insights
def generate_ai_insights(expenses):

    if not expenses.exists():
        return "No expenses available. Add some expenses first!"

    expense_data = list(
        expenses.values('title', 'amount', 'category', 'date')
    )

    prompt = f"""
    You are a personal finance assistant.

    Analyze these expenses:
    {expense_data}

    Give the user:
    1. Highest spending category.
    2. Spending habits.
    3. Three money-saving suggestions.

    Keep the explanation simple and friendly.
    """

    try:
        client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or "AI could not generate insights."

    except Exception as e:
        return f"AI Error: {str(e)}"


# Home Dashboard
def home(request):

    activities = Activity.objects.all().order_by('-created_at')
    expenses = Expense.objects.all().order_by('-date')

    # Total Expense
    total_expense = expenses.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Category-wise Expense Summary
    category_summary = expenses.values('category').annotate(
        total=Sum('amount')
    )

    # Monthly Expense Report
    monthly_summary = expenses.annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('-month')

    # Category Chart Data
    category_chart = list(
        category_summary.values('category', 'total')
    )

    # Monthly Chart Data
    monthly_chart = list(
        monthly_summary.order_by('month').values('month', 'total')
    )

    for item in monthly_chart:
        item['month'] = item['month'].strftime('%b %Y')

    # AI Insights
    ai_insights = None

    if request.method == 'POST':

        # Add Activity
        if 'add_activity' in request.POST:

            title = request.POST.get('title', '').strip()
            description = request.POST.get('description', '').strip()

            if title and description:
                Activity.objects.create(
                    title=title,
                    description=description
                )

            return redirect('home')

        # Add Expense
        elif 'add_expense' in request.POST:

            title = request.POST.get(
                'expense_title', ''
            ).strip()

            amount = request.POST.get('amount', '').strip()

            category = request.POST.get('category', '')

            valid_categories = [
                'Food',
                'Travel',
                'Shopping',
                'Education',
                'Bills',
                'Other'
            ]

            if title and amount and category in valid_categories:

                try:
                    amount = Decimal(amount)

                    if amount.is_finite() and amount > 0:
                        Expense.objects.create(
                            title=title,
                            amount=amount,
                            category=category
                        )

                except InvalidOperation:
                    pass

            return redirect('home')

        # Generate AI Insights
        elif 'generate_insights' in request.POST:

            ai_insights = generate_ai_insights(expenses)

    return render(request, 'tracker/home.html', {
        'activities': activities,
        'expenses': expenses,
        'total_expense': total_expense,
        'category_summary': category_summary,
        'monthly_summary': monthly_summary,
        'category_chart': category_chart,
        'monthly_chart': monthly_chart,
        'ai_insights': ai_insights,
    })


# Delete Activity
def delete_activity(request, activity_id):

    activity = get_object_or_404(
        Activity,
        id=activity_id
    )

    if request.method == 'POST':
        activity.delete()

    return redirect('home')


# Edit Activity
def edit_activity(request, activity_id):

    activity = get_object_or_404(
        Activity,
        id=activity_id
    )

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()

        if title and description:
            activity.title = title
            activity.description = description
            activity.save()

            return redirect('home')

    return render(request, 'tracker/edit.html', {
        'activity': activity
    })


# Delete Expense
def delete_expense(request, expense_id):

    expense = get_object_or_404(
        Expense,
        id=expense_id
    )

    if request.method == 'POST':
        expense.delete()

    return redirect('home')


# Edit Expense
def edit_expense(request, expense_id):

    expense = get_object_or_404(
        Expense,
        id=expense_id
    )

    if request.method == 'POST':

        title = request.POST.get(
            'expense_title', ''
        ).strip()

        amount = request.POST.get('amount', '').strip()

        category = request.POST.get('category', '')

        valid_categories = [
            'Food',
            'Travel',
            'Shopping',
            'Education',
            'Bills',
            'Other'
        ]

        if title and amount and category in valid_categories:

            try:
                amount = Decimal(amount)

                if amount.is_finite() and amount > 0:
                    expense.title = title
                    expense.amount = amount
                    expense.category = category
                    expense.save()

                    return redirect('home')

            except InvalidOperation:
                pass

    return render(request, 'tracker/edit_expense.html', {
        'expense': expense
    })
