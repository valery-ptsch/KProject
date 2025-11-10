from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from .models import Post, Reply, Category, OneTimeCode, Newsletter
from .forms import PostForm, ReplyForm, NewsletterForm
import secrets


def register(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Пользователь с таким email уже существует'})

        user = User.objects.create_user(username=email, email=email, password=password)
        user.is_active = False
        user.save()

        # Генерация и отправка кода
        code = secrets.token_hex(3).upper()
        OneTimeCode.objects.create(user=user, code=code)

        send_mail(
            'Код подтверждения регистрации',
            f'Ваш код подтверждения: {code}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        return redirect('confirm_registration')

    return render(request, 'register.html')


def confirm_registration(request):
    if request.method == 'POST':
        email = request.POST['email']
        code = request.POST['code']

        try:
            user = User.objects.get(email=email)
            if OneTimeCode.objects.filter(user=user, code=code).exists():
                user.is_active = True
                user.save()
                OneTimeCode.objects.filter(user=user).delete()
                login(request, user)
                return redirect('home')
            else:
                return render(request, 'confirm_registration.html', {'error': 'Неверный код'})
        except User.DoesNotExist:
            return render(request, 'confirm_registration.html', {'error': 'Пользователь не найден'})

    return render(request, 'confirm_registration.html')


def custom_login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        user = authenticate(request, username=email, password=password)
        if user is not None:
            # Генерация и отправка кода
            code = secrets.token_hex(3).upper()
            OneTimeCode.objects.create(user=user, code=code)

            send_mail(
                'Код для входа',
                f'Ваш код для входа: {code}',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )

            return redirect('login_with_code')
        else:
            return render(request, 'login.html', {'error': 'Неверные email или пароль'})

    return render(request, 'login.html')


def login_with_code(request):
    if request.method == 'POST':
        email = request.POST['email']
        code = request.POST['code']

        try:
            user = User.objects.get(email=email)
            if OneTimeCode.objects.filter(user=user, code=code).exists():
                login(request, user)
                OneTimeCode.objects.filter(user=user).delete()
                return redirect('home')
            else:
                return render(request, 'login_with_code.html', {'error': 'Неверный код'})
        except User.DoesNotExist:
            return render(request, 'login_with_code.html', {'error': 'Пользователь не найден'})

    return render(request, 'login_with_code.html')


def custom_logout(request):
    logout(request)
    return redirect('home')


def home(request):
    posts = Post.objects.all()
    categories = Category.objects.all()

    # Фильтрация по категории
    category_id = request.GET.get('category')
    if category_id:
        posts = posts.filter(category_id=category_id)

    # Поиск
    search_query = request.GET.get('search')
    if search_query:
        posts = posts.filter(Q(title__icontains=search_query) | Q(content__icontains=search_query))

    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_id,
        'search_query': search_query or '',
    }
    return render(request, 'home.html', context)


@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm()

    return render(request, 'post_form.html', {'form': form})


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(request, 'post_form.html', {'form': form})


def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    replies = post.reply_set.all()

    if request.method == 'POST' and request.user.is_authenticated:
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.post = post
            reply.author = request.user
            reply.save()
            return redirect('post_detail', pk=post.pk)
    else:
        form = ReplyForm()

    context = {
        'post': post,
        'replies': replies,
        'form': form,
    }
    return render(request, 'post_detail.html', context)


@login_required
def private_office(request):
    user_posts = Post.objects.filter(author=request.user)
    replies = Reply.objects.filter(post__in=user_posts)

    # Фильтрация по объявлению
    post_id = request.GET.get('post')
    if post_id:
        replies = replies.filter(post_id=post_id)

    context = {
        'replies': replies,
        'user_posts': user_posts,
        'selected_post': post_id,
    }
    return render(request, 'private_office.html', context)


@login_required
def reply_accept(request, pk):
    reply = get_object_or_404(Reply, pk=pk, post__author=request.user)
    reply.accepted = True
    reply.save()
    return redirect('private_office')


@login_required
def reply_delete(request, pk):
    reply = get_object_or_404(Reply, pk=pk, post__author=request.user)
    reply.delete()
    return redirect('private_office')


@login_required
def newsletter_create(request):
    if not request.user.is_staff:
        return redirect('home')

    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            newsletter = form.save(commit=False)
            newsletter.author = request.user
            newsletter.save()
            return redirect('home')
    else:
        form = NewsletterForm()

    return render(request, 'newsletter_form.html', {'form': form})