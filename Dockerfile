FROM python:3.12-slim
WORKDIR /app
ENV PORT=7860
ENV PYTHONUNBUFFERED=1
COPY app.py .
COPY static/ static/
EXPOSE 7860
CMD ["python", "app.py"]
