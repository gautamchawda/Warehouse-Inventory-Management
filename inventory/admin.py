from django.contrib import admin

from .models import Branch, Category, Product, PurchaseOrder, PurchaseOrderItem, Supplier, Warehouse

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Supplier)
admin.site.register(PurchaseOrder)
admin.site.register(PurchaseOrderItem)
admin.site.register(Branch)
admin.site.register(Warehouse)
