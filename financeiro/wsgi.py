"""
Configuração WSGI do projeto 'financeiro'.
No PythonAnywhere, o conteúdo deste arquivo é usado como referência
para configurar o arquivo WSGI gerado automaticamente pela aba "Web".
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'financeiro.settings')

application = get_wsgi_application()
