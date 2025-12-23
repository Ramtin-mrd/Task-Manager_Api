"""
Management command to seed the database with demo data.
Usage: python manage.py runscript seed_data
"""
import os
import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from apps.tasks.models import Task


def run():
    """Seed the database with demo users and tasks."""
    # Clear existing data (optional - comment out to preserve data)
    # User.objects.all().delete()
    # Task.objects.all().delete()

    print("Starting seed data...")

    # Create demo users
    demo_user, created = User.objects.get_or_create(
        username='demo',
        defaults={
            'email': 'demo@example.com',
            'first_name': 'Demo',
            'last_name': 'User',
        }
    )
    if created:
        demo_user.set_password('demo123')
        demo_user.save()
        print(f"✓ Created user: {demo_user.username}")
    else:
        print(f"→ User already exists: {demo_user.username}")

    # Create sample tasks
    tasks_data = [
        {
            'title': 'Complete Django project',
            'description': 'Build REST API with authentication',
            'status': 'IN_PROGRESS',
            'priority': 'HIGH',
            'due_date': date.today() + timedelta(days=7),
        },
        {
            'title': 'Write API documentation',
            'description': 'Document all endpoints in Swagger',
            'status': 'TODO',
            'priority': 'MEDIUM',
            'due_date': date.today() + timedelta(days=10),
        },
        {
            'title': 'Setup Docker and PostgreSQL',
            'description': 'Containerize the application',
            'status': 'DONE',
            'priority': 'HIGH',
            'due_date': date.today() - timedelta(days=2),
        },
        {
            'title': 'Write unit tests',
            'description': 'Test authentication and CRUD operations',
            'status': 'IN_PROGRESS',
            'priority': 'HIGH',
            'due_date': date.today() + timedelta(days=5),
        },
        {
            'title': 'Code review',
            'description': 'Review code for style and best practices',
            'status': 'TODO',
            'priority': 'MEDIUM',
            'due_date': date.today() + timedelta(days=14),
        },
    ]

    for task_data in tasks_data:
        task, created = Task.objects.get_or_create(
            owner=demo_user,
            title=task_data['title'],
            defaults=task_data
        )
        if created:
            print(f"✓ Created task: {task.title}")
        else:
            print(f"→ Task already exists: {task.title}")

    print("\nSeed data completed successfully!")
    print(f"\nDemo credentials:")
    print(f"  Username: demo")
    print(f"  Password: demo123")
