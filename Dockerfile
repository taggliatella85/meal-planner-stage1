FROM python:3.12-slim

WORKDIR /app

# Install packages before copying the code, so code changes don't reinstall them.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

# 0.0.0.0 lets requests from outside the container reach the app.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
