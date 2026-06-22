"""
WSGI config for leez_erp project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'leez_erp.settings')

application = get_wsgi_application()
