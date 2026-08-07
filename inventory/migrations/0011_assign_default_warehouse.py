from django.db import migrations


def assign_default_warehouse(apps, schema_editor):
    StockTransaction = apps.get_model('inventory', 'StockTransaction')
    Warehouse = apps.get_model('inventory', 'Warehouse')
    Branch = apps.get_model('inventory', 'Branch')

    unassigned = StockTransaction.objects.filter(warehouse__isnull=True)
    if not unassigned.exists():
        return

    default_warehouse = Warehouse.objects.first()
    if default_warehouse is None:
        default_branch, _ = Branch.objects.get_or_create(
            name='Main Branch', defaults={'location': 'Unknown'}
        )
        default_warehouse = Warehouse.objects.create(
            name='Main Warehouse', branch=default_branch
        )

    unassigned.update(warehouse=default_warehouse)


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0010_stocktransaction_warehouse'),
    ]

    operations = [
        migrations.RunPython(assign_default_warehouse, noop),
    ]
