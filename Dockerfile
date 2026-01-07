FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY ./requirementx.txt /app/
RUN pip install --upgrade pip
RUN pip install -r requirementx.txt

COPY . /app/

RUN python manage.py collectstatic --noinput

CMD ["python3", "manage.py", "runserver", "0.0.0.0:8000",]
