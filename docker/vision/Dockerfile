FROM python:3.12-slim

WORKDIR /workspace

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

COPY requirements-vision.txt /workspace/requirements-vision.txt
RUN pip install --no-cache-dir -r /workspace/requirements-vision.txt

COPY . /workspace

EXPOSE 9001

CMD ["uvicorn", "vision.main:app", "--host", "0.0.0.0", "--port", "9001"]

