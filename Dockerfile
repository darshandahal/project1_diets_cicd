# Dockerfile - simple and reproducible environment
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# install tiny system deps needed by some wheels / matplotlib
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libfreetype6 \
    libpng16-16 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt

# copy whole project (keeps same structure: /app/src, /app/data, /app/outputs)
COPY . /app

# default command runs your analysis script
CMD ["python", "src/data_analysis.py"]
