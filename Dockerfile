FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# ۱. تغییر مخازن سیستم‌عامل دبیان به آینه اروان‌کلاد
RUN sed -i 's/deb.debian.org/mirror.arvancloud.ir/g' /etc/apt/sources.list.d/debian.sources || \
    sed -i 's/deb.debian.org/mirror.arvancloud.ir/g' /etc/apt/sources.list

# ۲. آپدیت و نصب پیش‌نیازهای سیستم‌عامل
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# ۳. نصب پکیج‌های پایتون با استفاده از میرور پایتون اروان‌کلاد
RUN pip install --no-cache-dir --default-timeout=1000 \
    --index-url https://mirror-pypi.runflare.com/simple \
    --trusted-host mirror-pypi.runflare.com \
    -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4", "--timeout", "60"]

