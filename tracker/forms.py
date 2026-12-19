from django import forms
from .models import Transaction, Category, Budget


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['transaction_type', 'category', 'amount', 'date', 'description']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.user = user
        self.fields['category'].queryset = Category.objects.filter(user=user)
        
class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ['category', 'month', 'year', 'monthly_limit']

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.user = user
        self.fields['category'].queryset = Category.objects.filter(user=user)

    def clean(self):
        cleaned = super().clean()
        category = cleaned.get('category')
        month = cleaned.get('month')
        year = cleaned.get('year')
        if category and month and year:
            if (Budget.objects
                    .filter(user=self.instance.user, category=category, month=month, year=year)
                    .exclude(pk=self.instance.pk).exists()):
                raise forms.ValidationError(
                    'A budget for this category and month already exists.')
        return cleaned