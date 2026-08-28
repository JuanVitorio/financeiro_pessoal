"""
Configurações do projeto Meu Financeiro.
Gerado para hospedagem simples no PythonAnywhere (sem sistema de login).
"""

from pathlib import Path
from django.contrib.messages import constants as messages

BASE_DIR = Path(__file__).resolve().parent.parent

# ATENÇÃO: troque esta chave por uma nova e mantenha em segredo em produção.
# Você pode gerar uma nova em: https://djecrety.ir/
SECRET_KEY = 'django-insecure-troque-esta-chave-antes-de-publicar-em-producao'

# Em produção no PythonAnywhere, defina DEBUG = False
DEBUG = True

# Troque '*' pelo seu domínio, ex: ['seuusuario.pythonanywhere.com']
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'transacoes',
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

ROOT_URLCONF = 'financeiro.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'financeiro.wsgi.application'

# Banco de dados SQLite - simples e já pronto para o PythonAnywhere
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Não há sistema de login neste projeto, então a validação de senha
# do Django não é utilizada, mas mantemos o app 'auth' pois o admin depende dele.
AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Faz o Bootstrap exibir mensagens de erro com a classe 'alert-danger'
MESSAGE_TAGS = {
    messages.ERROR: 'danger',
}
