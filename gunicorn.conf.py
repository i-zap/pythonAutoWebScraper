# Gunicorn configuration file
import multiprocessing

# Bind to the port provided by the environment variable
bind = "0.0.0.0:10000"

# Render's free tier has limited memory (512MB). 
# Using 1 worker prevents OOM (Out of Memory) kills.
workers = 1

# Threads per worker. 
threads = 4

# Timeout for workers (in seconds)
timeout = 120

# Access log - records incoming HTTP requests
accesslog = "-"

# Error log - records Gunicorn errors
errorlog = "-"

# Log level
loglevel = "info"
