# Use Python 3.13 slim image
FROM python:3.13-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY uv.lock .
COPY README.md .
COPY server.py .
COPY schema.py .
COPY contracts/ ./contracts/

# Install dependencies
RUN uv sync --frozen

# Expose the SSE port
EXPOSE 8000

# Run the server in SSE mode
CMD ["uv", "run", "python", "server.py"]
