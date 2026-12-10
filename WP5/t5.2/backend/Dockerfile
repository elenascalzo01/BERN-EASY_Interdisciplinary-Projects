# 1. Start from a clean Python 3.11
FROM python:3.11-slim

# 2. Work inside /srv in the box
WORKDIR /srv

# 3. Install the libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy our code
COPY app ./app

# 5. Start the server on port 8000
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]