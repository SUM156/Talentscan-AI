# Base image: lightweight official Python image
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (separately from copying code) so Docker can
# CACHE this layer — re-builds are much faster if only your code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the rest of the project
COPY . .

EXPOSE 8501 8000

# Default command: launch the Streamlit UI
CMD ["streamlit", "run", "src/main.py", "--server.port=8501", "--server.address=0.0.0.0"]
