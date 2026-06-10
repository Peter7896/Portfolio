FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=3000

WORKDIR /app
COPY portfolio ./portfolio
COPY public ./public
COPY README.md ./

EXPOSE 3000
CMD ["python", "-m", "portfolio"]
