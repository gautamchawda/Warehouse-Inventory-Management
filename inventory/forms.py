from django import forms
from django.forms import inlineformset_factory

from .models import Product, PurchaseOrder, PurchaseOrderItem, StockTransaction, StockTransfer, Supplier, Warehouse


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'barcode', 'category', 'unit_price', 'reorder_level']


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'contact_info', 'address']


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockTransaction
        fields = ['warehouse', 'quantity', 'type']


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = ['supplier']


# extra=3 gives the create-PO page 3 blank line-item rows to start with; can_delete=False
# because at creation time there's nothing saved yet to delete.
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


# A plain Form, not a ModelForm: it isn't saving a PurchaseOrder itself, just collecting
# the one extra piece of info (which warehouse) the receive view needs to do its job.
class ReceivePurchaseOrderForm(forms.Form):
    warehouse = forms.ModelChoiceField(queryset=Warehouse.objects.all())
