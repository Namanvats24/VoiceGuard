FROM python:3.13.5-slim
WORKDIR /app
COPY src src
COPY tests tests
COPY run.py .
CMD ["python", "run.py"]
