FROM ubuntu:22.04

# Установка необходимых пакетов
RUN apt-get update && \
    apt-get install -y python3 python3-pip xinetd && \
    rm -rf /var/lib/apt/lists/*

# Создание пользователя для запуска сервиса
RUN useradd -m ctf && \
    chown -R root:root /home/ctf

WORKDIR /home/ctf

# Копирование файлов
COPY task.py .
COPY flag.txt .
COPY ctf.xinetd /etc/xinetd.d/ctf
COPY start.sh .
COPY run_task.sh .

# Установка прав доступа
RUN chmod +x start.sh && \
    chmod +x run_task.sh && \
    chmod 444 flag.txt && \
    chmod 755 task.py

# Открываем порт
EXPOSE 9999

# Запуск сервиса
CMD ["./start.sh"]
