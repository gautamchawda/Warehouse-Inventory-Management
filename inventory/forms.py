from django import forms
from django.forms import inlineformset_factory

from .models import Product, PurchaseOrder, PurchaseOrderItem, StockTransaction


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'barcode', 'category', 'unit_price', 'reorder_level']


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockTransaction
        fields = ['warehouse', 'quantity', 'type']


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = ['supplier']


PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder,
    PurchaseOrderItem,
    fields=['product', 'quantity', 'unit_cost'],
    extra=3,
    can_delete=False,
)
