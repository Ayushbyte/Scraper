FROM python:3.12-slim

WORKDIR /workspace

COPY requirements-app.txt /workspace/requirements-app.txt
RUN pip install --no-cache-dir -r /workspace/requirements-app.txt

COPY . /workspace

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

