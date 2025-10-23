# 1. Use an official lightweight Python image as the base
FROM python:3.10.11

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Copy the dependencies file into the container
COPY requirements.txt .

# 4. Install the Python dependencies
# --no-cache-dir keeps the image size smaller
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your application's code into the container
COPY main.py .

# 6. Define the entry point for the container. This runs your script.
# The URL will be passed as an argument to this command.
ENTRYPOINT ["python", "main.py"]