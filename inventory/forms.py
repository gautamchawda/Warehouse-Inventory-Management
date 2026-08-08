from django import forms
from django.forms import inlineformset_factory

from .models import Product, PurchaseOrder, PurchaseOrderItem, StockTransaction, StockTransfer, Warehouse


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


class StockTransferForm(forms.ModelForm):
    class Meta:
        model = StockTransfer
        fields = ['product', 'from_warehouse', 'to_warehouse', 'quantity']


class ReceivePurchaseOrderForm(forms.Form):
    warehouse = forms.ModelChoiceField(queryset=Warehouse.objects.all())
