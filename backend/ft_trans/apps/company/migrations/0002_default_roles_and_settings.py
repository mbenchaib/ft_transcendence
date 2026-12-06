from django.db import migrations

from apps.company.roles import DEFAULT_ROLES


def create_defaults(apps, schema_editor):
    Role = apps.get_model('company', 'Role')
    CompanySettings = apps.get_model('company', 'CompanySettings')
    for key, (name, permissions) in DEFAULT_ROLES.items():
        Role.objects.get_or_create(key=key, defaults={'name': name, 'permissions': permissions})
    CompanySettings.objects.get_or_create(pk=1)


def remove_defaults(apps, schema_editor):
    apps.get_model('company', 'Role').objects.filter(key__in=DEFAULT_ROLES).delete()
    apps.get_model('company', 'CompanySettings').objects.all().delete()


# creates the default roles and the company settings row, from DEFAULT_ROLES as it is now.
# changing the default roles later needs a new data migration, this one won't run again
class Migration(migrations.Migration):

    dependencies = [
        ('company', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_defaults, remove_defaults),
    ]
