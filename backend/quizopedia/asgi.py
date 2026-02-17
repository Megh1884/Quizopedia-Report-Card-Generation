"""
ASGI config for Quizopedia project.
"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quizopedia.settings')
application = get_asgi_application()
