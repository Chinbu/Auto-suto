# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code into the container at /app
COPY . .

# The command to run the web server.
# On Koyeb, you will have two services pointing to this Dockerfile.
# One for the web server (using this default CMD).
# One for the bot worker (overriding the command with "python -m bot.main").
# The port is automatically detected by Koyeb.
CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "web.main:app"]
