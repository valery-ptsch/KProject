from django.core.management.base import BaseCommand
from board.models import Category


class Command(BaseCommand):
    help = 'Создает начальные категории для объявлений'

    def handle(self, *args, **options):
        categories = [
            'Танки', 'Хилы', 'ДД', 'Торговцы', 'Гилдмастеры',
            'Квестгиверы', 'Кузнецы', 'Кожевники', 'Зельевары', 'Мастера заклинаний'
        ]

        for category_name in categories:
            Category.objects.get_or_create(name=category_name)
            self.stdout.write(
                self.style.SUCCESS(f'Создана категория: {category_name}')
            )

        self.stdout.write(
            self.style.SUCCESS('Все категории успешно созданы!')
        )