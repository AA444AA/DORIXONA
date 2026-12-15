import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Physician',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('last_name', models.CharField(max_length=60, verbose_name='Фамилия')),
                ('first_name', models.CharField(max_length=60, verbose_name='Имя')),
                ('speciality', models.CharField(max_length=80, verbose_name='Специальность')),
                ('category', models.CharField(choices=[('first', 'Первая категория'), ('second', 'Вторая категория'), ('highest', 'Высшая категория')], default='first', max_length=10, verbose_name='Категория')),
                ('room', models.PositiveSmallIntegerField(default=1, verbose_name='Кабинет')),
                ('about', models.TextField(blank=True, verbose_name='О враче')),
                ('photo', models.ImageField(blank=True, upload_to='physicians/', verbose_name='Фото')),
                ('is_working', models.BooleanField(default=True, verbose_name='Ведёт приём')),
            ],
            options={
                'verbose_name': 'Врач',
                'verbose_name_plural': 'Врачи',
                'ordering': ['last_name'],
            },
        ),
        migrations.CreateModel(
            name='Visit',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('day', models.DateField(verbose_name='День приёма')),
                ('hour', models.CharField(choices=[('08:00', '08:00'), ('08:30', '08:30'), ('09:00', '09:00'), ('09:30', '09:30'), ('10:00', '10:00'), ('10:30', '10:30'), ('11:00', '11:00'), ('11:30', '11:30'), ('12:00', '12:00'), ('12:30', '12:30'), ('13:00', '13:00'), ('13:30', '13:30'), ('14:00', '14:00'), ('14:30', '14:30')], max_length=5, verbose_name='Время')),
                ('complaint', models.TextField(verbose_name='Причина обращения')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата записи')),
                ('patient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='visits', to=settings.AUTH_USER_MODEL, verbose_name='Пациент')),
                ('physician', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='visits', to='medical.physician', verbose_name='Врач')),
            ],
            options={
                'verbose_name': 'Приём',
                'verbose_name_plural': 'Приёмы',
                'ordering': ['-day', '-hour'],
            },
        ),
        migrations.CreateModel(
            name='Review',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('score', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)], verbose_name='Оценка')),
                ('text', models.TextField(blank=True, verbose_name='Отзыв')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата')),
                ('visit', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='review', to='medical.visit', verbose_name='Приём')),
            ],
            options={
                'verbose_name': 'Оценка приёма',
                'verbose_name_plural': 'Оценки приёмов',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='visit',
            constraint=models.UniqueConstraint(fields=('physician', 'day', 'hour'), name='physician_busy_time'),
        ),
    ]
