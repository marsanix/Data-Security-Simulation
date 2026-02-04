FROM mysql:8.0

# Set timezone
ENV TZ=Asia/Jakarta

# Copy initialization script
COPY init.sql /docker-entrypoint-initdb.d/

# Expose MySQL port
EXPOSE 3306
