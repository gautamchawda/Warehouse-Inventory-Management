from django.contrib import admin

from .models import (
    Alert,
    Branch,
    Category,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    StockTransfer,
    Supplier,
    UserProfile,
    Warehouse,
)

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Supplier)
admin.site.register(PurchaseOrder)
admin.site.register(PurchaseOrderItem)
admin.site.register(Branch)
admin.site.register(Warehouse)
admin.site.register(StockTransfer)
admin.site.register(Alert)
admin.site.register(UserProfile)
