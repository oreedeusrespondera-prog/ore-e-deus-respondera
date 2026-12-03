FROM python:3.12-slim
WORKDIR /app
ENV PORT=7860
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir pywebpush
COPY app.py .
COPY static/ static/
COPY sitemap.xml robots.txt ./
EXPOSE 7860
CMD ["python", "app.py"]
