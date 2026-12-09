# Imagem única para produção (Render): compila o front-end e serve tudo pelo FastAPI
FROM node:20-alpine AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
COPY --from=web /web/dist ./static
ENV PORT=10000
EXPOSE 10000
CMD ["sh", "-c", "python -m app.seed && uvicorn app.server:site --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]
