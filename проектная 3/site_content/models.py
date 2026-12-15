from django.db import models


class Notice(models.Model):
    TYPE_CHOICES = [
        ('board', 'Объявление'),
        ('event', 'Событие'),
        ('sale', 'Акция'),
    ]

    type = models.CharField('Раздел', max_length=10, choices=TYPE_CHOICES, default='board')
    title = models.CharField('Заголовок', max_length=150)
    body = models.TextField('Текст')
    starts = models.DateField('Начало', null=True, blank=True)
    ends = models.DateField('Окончание', null=True, blank=True)
    picture = models.ImageField('Картинка', upload_to='notices/', blank=True)
    published = models.BooleanField('Опубликовано', default=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Публикация'
        verbose_name_plural = 'Объявления, события, акции'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class GalleryPhoto(models.Model):
    caption = models.CharField('Подпись', max_length=120)
    file = models.ImageField('Фото', upload_to='gallery/')
    position = models.PositiveSmallIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Фото'
        verbose_name_plural = 'Альбом клиники'
        ordering = ['position', 'id']

    def __str__(self):
        return self.caption
