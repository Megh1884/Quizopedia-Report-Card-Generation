"""
WSGI config for Quizopedia project.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quizopedia.settings')
application = get_wsgi_application()
