from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Reply, Newsletter


@receiver(post_save, sender=Reply)
def send_reply_notification(sender, instance, created, **kwargs):
    if created:
        subject = f'Новый отклик на ваше объявление: {instance.post.title}'
        message = f'''
        Пользователь {instance.author.username} оставил отклик на ваше объявление "{instance.post.title}":

        {instance.text}

        Перейдите в личный кабинет для управления откликами: {settings.SITE_URL}/private-office/
        '''

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [instance.post.author.email],
            fail_silently=False,
        )


@receiver(post_save, sender=Reply)
def send_accept_notification(sender, instance, **kwargs):
    if instance.accepted:
        subject = f'Ваш отклик принят: {instance.post.title}'
        message = f'''
        Автор объявления "{instance.post.title}" принял ваш отклик.

        Текст вашего отклика:
        {instance.text}

        Свяжитесь с автором для дальнейшего общения.
        '''

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [instance.author.email],
            fail_silently=False,
        )


@receiver(post_save, sender=Newsletter)
def send_newsletter(sender, instance, created, **kwargs):
    if created:
        from django.contrib.auth.models import User
        users = User.objects.filter(is_active=True)
        emails = [user.email for user in users]

        send_mail(
            instance.title,
            instance.content,
            settings.DEFAULT_FROM_EMAIL,
            emails,
            fail_silently=False,
        )