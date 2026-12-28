FROM python:3.13-slim
WORKDIR /app
COPY index.html server.py ./
COPY data/catalogue.json ./data/catalogue.json
RUN useradd --system --uid 10001 collector && mkdir -p /data && chown collector:collector /data
USER 10001:10001
ENV BD_DATA_DIR=/data
ENV PORT=8765
EXPOSE 8765
VOLUME ["/data"]
CMD ["python", "server.py", "--host", "0.0.0.0"]
