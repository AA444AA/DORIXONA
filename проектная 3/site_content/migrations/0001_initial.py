from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='GalleryPhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('caption', models.CharField(max_length=120, verbose_name='Подпись')),
                ('file', models.ImageField(upload_to='gallery/', verbose_name='Фото')),
                ('position', models.PositiveSmallIntegerField(default=0, verbose_name='Порядок')),
            ],
            options={
                'verbose_name': 'Фото',
                'verbose_name_plural': 'Альбом клиники',
                'ordering': ['position', 'id'],
            },
        ),
        migrations.CreateModel(
            name='Notice',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type', models.CharField(choices=[('board', 'Объявление'), ('event', 'Событие'), ('sale', 'Акция')], default='board', max_length=10, verbose_name='Раздел')),
                ('title', models.CharField(max_length=150, verbose_name='Заголовок')),
                ('body', models.TextField(verbose_name='Текст')),
                ('starts', models.DateField(blank=True, null=True, verbose_name='Начало')),
                ('ends', models.DateField(blank=True, null=True, verbose_name='Окончание')),
                ('picture', models.ImageField(blank=True, upload_to='notices/', verbose_name='Картинка')),
                ('published', models.BooleanField(default=True, verbose_name='Опубликовано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
            ],
            options={
                'verbose_name': 'Публикация',
                'verbose_name_plural': 'Объявления, события, акции',
                'ordering': ['-created_at'],
            },
        ),
    ]
