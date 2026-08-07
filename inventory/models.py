from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class Supplier(models.Model):
    name = models.CharField(max_length=255)
    contact_info = models.CharField(max_length=255)
    address = models.TextField()

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=255)
    barcode = models.CharField(max_length=64, unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    reorder_level = models.IntegerField(default=10)

    def __str__(self):
        return self.name

    @property
    def current_stock(self):
        total = 0
        for txn in self.transactions.all():
            if txn.type == StockTransaction.IN:
                total += txn.quantity
            else:
                total -= txn.quantity
        return total

    def stock_by_warehouse(self):
        totals = {}
        for txn in self.transactions.select_related('warehouse').all():
            totals.setdefault(txn.warehouse, 0)
            if txn.type == StockTransaction.IN:
                totals[txn.warehouse] += txn.quantity
            else:
                totals[txn.warehouse] -= txn.quantity
        return totals


class StockTransaction(models.Model):
    IN = 'IN'
    OUT = 'OUT'
    TYPE_CHOICES = [
        (IN, 'In'),
        (OUT, 'Out'),
    ]

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='transactions')
    warehouse = models.ForeignKey('Warehouse', on_delete=models.PROTECT, related_name='transactions')
    quantity = models.PositiveIntegerField()
    type = models.CharField(max_length=3, choices=TYPE_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} {self.type} {self.quantity}"


class PurchaseOrder(models.Model):
    PENDING = 'PENDING'
    COMPLETED = 'COMPLETED'
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (COMPLETED, 'Completed'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchase_orders')
    order_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=9, choices=STATUS_CHOICES, default=PENDING)

    def __str__(self):
        return f"PO #{self.id} - {self.supplier}"


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='purchase_order_items')
    quantity = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"


class Branch(models.Model):
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Warehouse(models.Model):
    name = models.CharField(max_length=255)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='warehouses')
    capacity = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.name
