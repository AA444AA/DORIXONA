import io
from datetime import date, timedelta

from django.contrib.auth.models import Group, Permission, User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from medical.models import Physician, Review, Visit
from patients.models import Profile
from site_content.models import GalleryPhoto, Notice

TONES = ['#a39382', '#8c9a8e', '#9a8f9e', '#8e9aa3', '#a8998a', '#93a091', '#a09486']


def image(color, size=(640, 420)):
    picture = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(picture)
    draw.rectangle([20, 20, size[0] - 20, size[1] - 20], outline='#f5f1ea', width=3)
    buffer = io.BytesIO()
    picture.save(buffer, 'JPEG')
    return ContentFile(buffer.getvalue())


def work_day(start, step):
    day = start + timedelta(days=step)
    while day.weekday() >= 5:
        day += timedelta(days=1 if step >= 0 else -1)
    return day


class Command(BaseCommand):
    help = 'Создаёт демонстрационные данные'

    def handle(self, *args, **kwargs):
        if User.objects.filter(username='director').exists():
            self.stdout.write('Демо-данные уже загружены')
            return

        User.objects.create_superuser('director', 'director@salomati.tj', 'director2026',
                                      first_name='Шариф', last_name='Раҳимов')
        moderator = User.objects.create_user('moderator', 'moderator@salomati.tj', 'moderator2026',
                                             first_name='Нилуфар', last_name='Ҷураева', is_staff=True)
        group, _ = Group.objects.get_or_create(name='Модератор')
        group.permissions.set(Permission.objects.filter(
            content_type__app_label__in=['medical', 'site_content', 'patients'],
        ).exclude(codename='delete_visit'))
        group.permissions.add(*Permission.objects.filter(codename='view_user'))
        moderator.groups.add(group)

        people = [
            ('aziz', 'Азиз', 'Каримов', '+992 92 700 10 20', 'm'),
            ('lola', 'Лола', 'Саидова', '+992 98 300 40 50', 'f'),
            ('timur', 'Тимур', 'Ахмедов', '+992 90 600 70 80', 'm'),
        ]
        patients = []
        for username, first, last, phone, gender in people:
            user = User.objects.create_user(username, f'{username}@mail.tj', 'patient2026',
                                            first_name=first, last_name=last)
            Profile.objects.create(user=user, phone=phone, gender=gender,
                                   birthday=date(1995, 3, 14))
            patients.append(user)

        staff = [
            ('Назаров', 'Бахтиёр', 'Терапевт', 'highest', 12),
            ('Орлова', 'Елена', 'Офтальмолог', 'first', 15),
            ('Холов', 'Дилшод', 'Кардиолог', 'highest', 21),
            ('Мирзоева', 'Санавбар', 'Педиатр', 'second', 8),
            ('Ли', 'Виктор', 'Дерматолог', 'first', 17),
        ]
        physicians = []
        for i, (last, first, spec, category, room) in enumerate(staff):
            physician = Physician(last_name=last, first_name=first, speciality=spec,
                                  category=category, room=room,
                                  about=f'{spec}. Опыт работы более {8 + i * 3} лет.')
            physician.photo.save(f'physician_{i}.jpg', image(TONES[i], (360, 360)))
            physicians.append(physician)

        today = date.today()
        complaints = ['Плановый осмотр', 'Болит голова', 'Проверка зрения',
                      'Давление', 'Сыпь на коже', 'Справка для учёбы']
        for i in range(10):
            visit = Visit.objects.create(
                patient=patients[i % 3], physician=physicians[i % 5],
                day=work_day(today, -(2 + i * 2)), hour=f'{9 + i % 5:02d}:{"30" if i % 2 else "00"}',
                complaint=complaints[i % 6])
            if i % 3 != 2:
                Review.objects.create(visit=visit, score=[5, 4, 5, 3][i % 4],
                                      text=['Очень довольна', 'Хороший врач', '', 'Долго ждали'][i % 4])
        for i in range(3):
            Visit.objects.create(patient=patients[i], physician=physicians[i],
                                 day=work_day(today, 2 + i), hour='10:00',
                                 complaint=complaints[i])

        notices = [
            ('board', 'Изменение графика', 'В пятницу регистратура работает до 13:00.', None, None),
            ('board', 'Вакцинация от гриппа', 'Вакцина поступила, запись в кабинете 4.', None, None),
            ('event', 'Школа здоровья', 'Открытая лекция кардиолога о профилактике инфаркта.',
             today + timedelta(days=6), None),
            ('event', 'Неделя зрения', 'Бесплатная проверка зрения для пенсионеров.',
             today + timedelta(days=12), today + timedelta(days=18)),
            ('sale', 'Скидка 15% на анализы', 'При записи через сайт.', today, today + timedelta(days=30)),
            ('sale', 'Детский осмотр', 'Комплексный осмотр ребёнка по сниженной цене.',
             today, today + timedelta(days=45)),
        ]
        for i, (kind, title, body, starts, ends) in enumerate(notices):
            notice = Notice(type=kind, title=title, body=body, starts=starts, ends=ends)
            if kind != 'board':
                notice.picture.save(f'notice_{i}.jpg', image(TONES[i]), save=False)
            notice.save()

        for i, caption in enumerate(['Фасад здания', 'Регистратура', 'Процедурный кабинет',
                                     'Детское отделение', 'Лаборатория', 'Кабинет УЗИ']):
            photo = GalleryPhoto(caption=caption, position=i)
            photo.file.save(f'gallery_{i}.jpg', image(TONES[i]))

        self.stdout.write(self.style.SUCCESS('Демо-данные созданы'))
