FROM python:3.12-slim
RUN useradd -m -u 1000 user
WORKDIR /home/user/app
COPY --chown=user services/ ./services/
RUN pip install --no-cache-dir \
    -r services/api-gateway/requirements.txt \
    -r services/auth-service/requirements.txt \
    -r services/user-service/requirements.txt \
    -r services/assessment-service/requirements.txt
COPY --chown=user start.sh ./start.sh
RUN chmod +x start.sh && mkdir -p services/user-service/uploads && chown -R user /home/user/app
USER user
ENV AUTH_SERVICE_URL=http://127.0.0.1:8001 \
    USER_SERVICE_URL=http://127.0.0.1:8002 \
    ASSESSMENT_SERVICE_URL=http://127.0.0.1:8003 \
    NOTIFICATION_SERVICE_URL=http://127.0.0.1:8004
EXPOSE 7860
CMD ["./start.sh"]
