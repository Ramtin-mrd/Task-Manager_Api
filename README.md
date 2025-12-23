# Task Manager API

A production-ready RESTful API for managing tasks with user authentication, built with Django REST Framework and PostgreSQL.

## Features

-  User authentication with JWT (access/refresh tokens)
-  CRUD operations for tasks
-  User-owned task isolation (users only see their own tasks)
-  Filtering, searching, and ordering capabilities
-  Comprehensive API documentation with Swagger/OpenAPI
-  Pytest test suite with >80% coverage
-  Docker & Docker Compose setup for easy deployment
-  PostgreSQL database
-  CORS support for frontend integration

## Tech Stack

- **Framework**: Django 5.x
- **API**: Django REST Framework
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: PostgreSQL 16
- **Containerization**: Docker + Docker Compose
- **Server**: Gunicorn
- **Testing**: Pytest + pytest-django
- **API Documentation**: drf-spectacular (Swagger/OpenAPI)

## Quick Start with Docker

### Prerequisites
- Docker & Docker Compose installed
- No Python/PostgreSQL installation required

### Setup

1. **Clone the repository**
