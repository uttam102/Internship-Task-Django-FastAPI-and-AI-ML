"""
====================================================================
TASK 7 (Config) — Django WSGI Entry Point (frontend/config/wsgi.py)
====================================================================
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
