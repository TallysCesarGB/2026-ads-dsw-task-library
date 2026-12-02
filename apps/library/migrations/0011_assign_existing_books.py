from django.conf import settings
from django.db import migrations


def assign_existing_books(apps, schema_editor):
    """Give the books created before ``registered_by`` existed an owner.

    They go to the first superuser or, if there is none, to the oldest user.
    On an empty database (no users yet) nothing happens.
    """
    Book = apps.get_model('library', 'Book')
    User = apps.get_model(*settings.AUTH_USER_MODEL.split('.'))

    owner = (
        User.objects.filter(is_superuser=True).order_by('pk').first()
        or User.objects.order_by('pk').first()
    )
    if owner is not None:
        Book.objects.filter(registered_by__isnull=True).update(registered_by=owner)


class Migration(migrations.Migration):

    dependencies = [
        ('library', '0010_book_registered_by'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # Reversing only drops the column (previous migration), so nothing to undo here.
        migrations.RunPython(assign_existing_books, migrations.RunPython.noop),
    ]
