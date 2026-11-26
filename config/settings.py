import os
from pathlib import Path

from django.core.management.utils import get_random_secret_key
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

# SECURITY WARNING: keep the secret key used in production secret!
# a chave vem da variável de ambiente SECRET_KEY (no Render ou no arquivo .env); sem ela, o Django sorteia uma chave nova a cada início (só serve para testes no computador)
SECRET_KEY = os.environ.get('SECRET_KEY') or get_random_secret_key()

# SECURITY WARNING: don't run with debug turned on in production!
# no Render o DEBUG fica desligado (a variável RENDER existe só lá); no computador continua ligado
DEBUG = not os.environ.get('RENDER')

ALLOWED_HOSTS = []
CSRF_TRUSTED_ORIGINS = []
# endereço que o Render dá ao site (ex.: gestao-eventos.onrender.com)
_host_render = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if _host_render:
    ALLOWED_HOSTS.append(_host_render)
    CSRF_TRUSTED_ORIGINS.append(f'https://{_host_render}')


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'eventos',
    'web',  # app da interface
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'web.contexto.google',  # mostra o botão do Google quando estiver configurado
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'gest_eventos',    
        'USER': 'evento',          
        'PASSWORD': 'Eventos@2026',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}

# no Render o banco é o PostgreSQL gratuito: a variável DATABASE_URL substitui o MySQL acima
if os.environ.get('DATABASE_URL'):
    import dj_database_url
    DATABASES['default'] = dj_database_url.parse(os.environ['DATABASE_URL'], conn_max_age=600)


# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = 'America/Sao_Paulo'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = 'static/'

# no Render o WhiteNoise entrega o CSS do admin (collectstatic junta tudo em staticfiles/)
if os.environ.get('RENDER'):
    STATIC_ROOT = BASE_DIR / 'staticfiles'
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
    STORAGES = {
        'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
        'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
    }
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')  # o Render fala https com o usuário; o Django precisa saber
    ACCOUNT_DEFAULT_HTTP_PROTOCOL = 'https'
    SESSION_COOKIE_SECURE = True  # o cookie de login só viaja por https
    CSRF_COOKIE_SECURE = True  # o cookie de proteção dos formulários só viaja por https


# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}


# ===== Login com Google (só liga se a variável GOOGLE_CLIENT_ID existir; sem ela o site funciona como antes) =====
if os.environ.get('GOOGLE_CLIENT_ID'):
    INSTALLED_APPS += [
        'allauth',
        'allauth.account',
        'allauth.socialaccount',
        'allauth.socialaccount.providers.google',
    ]
    MIDDLEWARE += ['allauth.account.middleware.AccountMiddleware']  # exigido pelo allauth
    AUTHENTICATION_BACKENDS = [
        'django.contrib.auth.backends.ModelBackend',  # usuário e senha (mantido)
        'allauth.account.auth_backends.AuthenticationBackend',  # Google
    ]
    SOCIALACCOUNT_PROVIDERS = {
        'google': {
            'APP': {
                'client_id': os.environ['GOOGLE_CLIENT_ID'],
                'secret': os.environ.get('GOOGLE_CLIENT_SECRET', ''),
                'key': '',
            },
            'SCOPE': ['profile', 'email'],
        }
    }
    ACCOUNT_ADAPTER = 'web.adaptadores.AdaptadorConta'
    SOCIALACCOUNT_ADAPTER = 'web.adaptadores.AdaptadorSocial'
    ACCOUNT_EMAIL_VERIFICATION = 'none'  # o Google já confirma o e-mail
    SOCIALACCOUNT_EMAIL_AUTHENTICATION = True  # quem já tem conta com o mesmo e-mail do Google é reconhecido
    SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
    LOGIN_URL = 'home'
    LOGIN_REDIRECT_URL = '/organizador/'
    ACCOUNT_LOGOUT_REDIRECT_URL = 'home'
