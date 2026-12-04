FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8080

COPY main.py .
COPY index.html .
COPY images ./images

EXPOSE 8080

CMD ["python", "main.py"]
