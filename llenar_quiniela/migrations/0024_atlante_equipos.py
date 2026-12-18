from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('llenar_quiniela', '0023_participante'),
    ]

    operations = [
        migrations.RenameField(
            model_name='equipos_tiempo',
            old_name='mazatlan',
            new_name='atlante',
        ),
        migrations.RemoveField(
            model_name='equipos_fotos',
            name='mazatlan',
        ),
    ]