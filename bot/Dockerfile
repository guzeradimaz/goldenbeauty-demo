FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Europe/Minsk
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY goldenbeauty_bot ./goldenbeauty_bot
COPY config.json faq.json ./
RUN python -m goldenbeauty_bot.main --check
ENV DB_PATH=/app/state/goldenbeauty.db HTTP_HOST=0.0.0.0 HTTP_PORT=8832
RUN useradd -m bot && mkdir -p /app/state && chown bot /app/state
USER bot
EXPOSE 8832
CMD ["python", "-m", "goldenbeauty_bot.main"]
