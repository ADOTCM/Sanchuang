web: cd backend && python manage.py migrate && python init_admin.py && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
