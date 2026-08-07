from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProductForm, PurchaseOrderForm, PurchaseOrderItemFormSet, StockMovementForm
from .models import Product, PurchaseOrder, StockTransaction, Warehouse


def _render_product_list(request, product_form=None, stock_forms=None):
    stock_forms = stock_forms or {}
    products = Product.objects.select_related('category').prefetch_related('transactions').all()
    products_with_forms = [
        (product, stock_forms.get(product.id, StockMovementForm()))
        for product in products
    ]
    return render(request, 'inventory/product_list.html', {
        'products_with_forms': products_with_forms,
        'product_form': product_form or ProductForm(),
    })


def product_list(request):
    return _render_product_list(request)


@require_POST
def add_product(request):
    form = ProductForm(request.POST)
    if form.is_valid():
        form.save()
        return redirect('product_list')
    return _render_product_list(request, product_form=form)


def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'inventory/product_edit.html', {'form': form, 'product': product})


def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})


@require_POST
def log_stock_movement(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = StockMovementForm(request.POST)
    if form.is_valid():
        txn = form.save(commit=False)
        txn.product = product
        txn.save()
        return redirect('product_list')
    return _render_product_list(request, stock_forms={product.id: form})


def purchase_order_list(request):
    orders = PurchaseOrder.objects.select_related('supplier').prefetch_related('items__product').all()
    return render(request, 'inventory/purchase_order_list.html', {'orders': orders})


def create_purchase_order(request):
    if request.method == 'POST':
        form = PurchaseOrderForm(request.POST)
        formset = PurchaseOrderItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            po = form.save()
            formset.instance = po
            formset.save()
            return redirect('purchase_order_list')
    else:
        form = PurchaseOrderForm()
        formset = PurchaseOrderItemFormSet()
    return render(request, 'inventory/purchase_order_form.html', {'form': form, 'formset': formset})


@require_POST
@transaction.atomic
def receive_purchase_order(request, pk):
    po = get_object_or_404(PurchaseOrder, pk=pk)
    if po.status == PurchaseOrder.PENDING:
        warehouse = Warehouse.objects.first()
        for item in po.items.all():
            StockTransaction.objects.create(
                product=item.product, warehouse=warehouse, quantity=item.quantity, type=StockTransaction.IN
            )
        po.status = PurchaseOrder.COMPLETED
        po.save()
    return redirect('purchase_order_list')
