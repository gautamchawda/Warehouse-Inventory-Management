from django import forms

from .models import Product, StockTransaction


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'barcode', 'category', 'unit_price', 'reorder_level']


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockTransaction
        fields = ['quantity', 'type']
