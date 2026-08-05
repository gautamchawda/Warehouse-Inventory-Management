from django.db import migrations


def forwards(apps, schema_editor):
    Product = apps.get_model('inventory', 'Product')
    Category = apps.get_model('inventory', 'Category')
    for product in Product.objects.all():
        name = (product.category or '').strip() or 'Uncategorized'
        category, _ = Category.objects.get_or_create(name=name)
        product.category_fk_id = category.id
        product.save(update_fields=['category_fk'])


def backwards(apps, schema_editor):
    Product = apps.get_model('inventory', 'Product')
    for product in Product.objects.all():
        if product.category_fk_id:
            product.category = product.category_fk.name
            product.save(update_fields=['category'])


class Migration(migrations.Migration):

    dependencies = [
        ('inventory', '0004_product_category_fk'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
