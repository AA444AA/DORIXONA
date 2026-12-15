from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

VISIT_TIMES = [(f'{h:02d}:{m:02d}', f'{h:02d}:{m:02d}') for h in range(8, 15) for m in (0, 30)]


class Physician(models.Model):
    CATEGORY_CHOICES = [
        ('first', 'Первая категория'),
        ('second', 'Вторая категория'),
        ('highest', 'Высшая категория'),
    ]

    last_name = models.CharField('Фамилия', max_length=60)
    first_name = models.CharField('Имя', max_length=60)
    speciality = models.CharField('Специальность', max_length=80)
    category = models.CharField('Категория', max_length=10, choices=CATEGORY_CHOICES, default='first')
    room = models.PositiveSmallIntegerField('Кабинет', default=1)
    about = models.TextField('О враче', blank=True)
    photo = models.ImageField('Фото', upload_to='physicians/', blank=True)
    is_working = models.BooleanField('Ведёт приём', default=True)

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'
        ordering = ['last_name']

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.speciality})'


class Visit(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='visits',
                                verbose_name='Пациент')
    physician = models.ForeignKey(Physician, on_delete=models.CASCADE, related_name='visits',
                                  verbose_name='Врач')
    day = models.DateField('День приёма')
    hour = models.CharField('Время', max_length=5, choices=VISIT_TIMES)
    complaint = models.TextField('Причина обращения')
    created_at = models.DateTimeField('Дата записи', auto_now_add=True)

    class Meta:
        verbose_name = 'Приём'
        verbose_name_plural = 'Приёмы'
        ordering = ['-day', '-hour']
        constraints = [
            models.UniqueConstraint(fields=['physician', 'day', 'hour'], name='physician_busy_time'),
        ]

    def __str__(self):
        return f'{self.day} {self.hour} — {self.patient.username} у {self.physician.last_name}'


class Review(models.Model):
    visit = models.OneToOneField(Visit, on_delete=models.CASCADE, related_name='review',
                                 verbose_name='Приём')
    score = models.PositiveSmallIntegerField(
        'Оценка', validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField('Отзыв', blank=True)
    created_at = models.DateTimeField('Дата', auto_now_add=True)

    class Meta:
        verbose_name = 'Оценка приёма'
        verbose_name_plural = 'Оценки приёмов'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.score}★ — {self.visit.physician.last_name}'
