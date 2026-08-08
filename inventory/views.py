from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    ProductForm,
    PurchaseOrderForm,
    PurchaseOrderItemFormSet,
    ReceivePurchaseOrderForm,
    StockMovementForm,
    StockTransferForm,
    SupplierForm,
)
from .models import Alert, Product, PurchaseOrder, StockTransaction, StockTransfer, Supplier, UserProfile


def check_reorder_alert(product, warehouse):
    # get_or_create (rather than create) means calling this repeatedly for the same
    # product/warehouse pair won't spawn duplicate alerts while one is still OPEN.
    if product.stock_at(warehouse) <= product.reorder_level:
        Alert.objects.get_or_create(product=product, warehouse=warehouse, status=Alert.OPEN)


def _user_role(user):
    # Accounts without a UserProfile (e.g. a superuser made with createsuperuser) default
    # to STAFF rather than erroring, so they can still use the app - just without manager rights.
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return UserProfile.STAFF


def _can_manage(user):
    return _user_role(user) in (UserProfile.ADMIN, UserProfile.BRANCH_MANAGER)


def _require_manager(request):
    # Raises a 403 rather than redirecting: this guards actions (Approve/Reject/Receive/
    # Resolve), not pages, so there's no login-style "next" flow to send the user through.
    if not _can_manage(request.user):
        raise PermissionDenied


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


@login_required
def product_list(request):
    return _render_product_list(request)


@login_required
@require_POST
def add_product(request):
    form = ProductForm(request.POST)
    if form.is_valid():
        form.save()
        return redirect('product_list')
    return _render_product_list(request, product_form=form)


def _render_supplier_list(request, supplier_form=None):
    return render(request, 'inventory/supplier_list.html', {
        'suppliers': Supplier.objects.all(),
        'supplier_form': supplier_form or SupplierForm(),
    })


@login_required
def supplier_list(request):
    return _render_supplier_list(request)


@login_required
@require_POST
def add_supplier(request):
    form = SupplierForm(request.POST)
    if form.is_valid():
        form.save()
        return redirect('supplier_list')
    return _render_supplier_list(request, supplier_form=form)


@login_required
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


@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})


@login_required
@require_POST
def log_stock_movement(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = StockMovementForm(request.POST)
    if form.is_valid():
        txn = form.save(commit=False)
        txn.product = product
        txn.save()
        check_reorder_alert(product, txn.warehouse)
        return redirect('product_list')
    return _render_product_list(request, stock_forms={product.id: form})


@login_required
def purchase_order_list(request):
    orders = PurchaseOrder.objects.select_related('supplier').prefetch_related('items__product').all()
    return render(request, 'inventory/purchase_order_list.html', {
        'orders': orders,
        'can_manage': _can_manage(request.user),
    })


@login_required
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


@login_required
@transaction.atomic  # one StockTransaction per line item plus the status flip must all succeed together
def receive_purchase_order(request, pk):
    _require_manager(request)
    po = get_object_or_404(PurchaseOrder, pk=pk)
    if request.method == 'POST':
        form = ReceivePurchaseOrderForm(request.POST)
        # Re-checking PENDING here (not just relying on the UI hiding the button) stops a PO
        # from being received twice, e.g. from a double form submit.
        if form.is_valid() and po.status == PurchaseOrder.PENDING:
            warehouse = form.cleaned_data['warehouse']
            for item in po.items.all():
                StockTransaction.objects.create(
                    product=item.product, warehouse=warehouse, quantity=item.quantity, type=StockTransaction.IN
                )
                check_reorder_alert(item.product, warehouse)
            po.status = PurchaseOrder.COMPLETED
            po.save()
            return redirect('purchase_order_list')
    else:
        form = ReceivePurchaseOrderForm()
    return render(request, 'inventory/purchase_order_receive.html', {'form': form, 'po': po})


@login_required
def stock_transfer_list(request):
    transfers = StockTransfer.objects.filter(status=StockTransfer.REQUESTED).select_related(
        'product', 'from_warehouse', 'to_warehouse'
    )
    return render(request, 'inventory/stock_transfer_list.html', {
        'transfers': transfers,
        'can_manage': _can_manage(request.user),
    })


@login_required
def create_stock_transfer(request):
    if request.method == 'POST':
        form = StockTransferForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('stock_transfer_list')
    else:
        form = StockTransferForm()
    return render(request, 'inventory/stock_transfer_form.html', {'form': form})


@login_required
@require_POST
@transaction.atomic  # the OUT leg, the IN leg, and the status flip must all succeed together
def approve_stock_transfer(request, pk):
    _require_manager(request)
    transfer = get_object_or_404(StockTransfer, pk=pk)
    if transfer.status == StockTransfer.REQUESTED:
        StockTransaction.objects.create(
            product=transfer.product, warehouse=transfer.from_warehouse,
            quantity=transfer.quantity, type=StockTransaction.OUT
        )
        StockTransaction.objects.create(
            product=transfer.product, warehouse=transfer.to_warehouse,
            quantity=transfer.quantity, type=StockTransaction.IN
        )
        transfer.status = StockTransfer.APPROVED
        transfer.save()
        # Check both sides: the source warehouse may now be low, and (less commonly, if
        # reorder_level is high enough) the destination could still be at or under it too.
        check_reorder_alert(transfer.product, transfer.from_warehouse)
        check_reorder_alert(transfer.product, transfer.to_warehouse)
    return redirect('stock_transfer_list')


@login_required
@require_POST
def reject_stock_transfer(request, pk):
    _require_manager(request)
    transfer = get_object_or_404(StockTransfer, pk=pk)
    if transfer.status == StockTransfer.REQUESTED:
        transfer.status = StockTransfer.REJECTED
        transfer.save()
    return redirect('stock_transfer_list')


@login_required
def alert_list(request):
    alerts = Alert.objects.filter(status=Alert.OPEN).select_related('product', 'warehouse')
    return render(request, 'inventory/alert_list.html', {
        'alerts': alerts,
        'can_manage': _can_manage(request.user),
    })


@login_required
@require_POST
def resolve_alert(request, pk):
    _require_manager(request)
    alert = get_object_or_404(Alert, pk=pk)
    if alert.status == Alert.OPEN:
        alert.status = Alert.RESOLVED
        alert.save()
    return redirect('alert_list')


@login_required
def reports(request):
    products = Product.objects.select_related('category').prefetch_related('transactions__warehouse').all()
    stock_rows = []
    for product in products:
        for warehouse, qty in product.stock_by_warehouse().items():
            stock_rows.append((product, warehouse, qty))

    transfers = StockTransfer.objects.select_related('product', 'from_warehouse', 'to_warehouse').all()
    purchase_orders = PurchaseOrder.objects.select_related('supplier').all()

    return render(request, 'inventory/reports.html', {
        'stock_rows': stock_rows,
        'transfers': transfers,
        'purchase_orders': purchase_orders,
    })


@login_required
def dashboard(request):
    return render(request, 'inventory/dashboard.html', {
        'total_products': Product.objects.count(),
        'open_alerts': Alert.objects.filter(status=Alert.OPEN).count(),
        'pending_transfers': StockTransfer.objects.filter(status=StockTransfer.REQUESTED).count(),
        'pending_purchase_orders': PurchaseOrder.objects.filter(status=PurchaseOrder.PENDING).count(),
    })
