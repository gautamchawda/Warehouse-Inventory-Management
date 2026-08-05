from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import ProductForm, StockTransactionForm
from .models import Product


def _render_product_list(request, product_form=None, stock_form=None):
    products = Product.objects.prefetch_related('transactions').all()
    return render(request, 'inventory/product_list.html', {
        'products': products,
        'product_form': product_form or ProductForm(),
        'stock_form': stock_form or StockTransactionForm(),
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


@require_POST
def add_stock_transaction(request):
    form = StockTransactionForm(request.POST)
    if form.is_valid():
        form.save()
        return redirect('product_list')
    return _render_product_list(request, stock_form=form)
