import os
from urllib.parse import urlparse, unquote

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    url = urlparse(DATABASE_URL)

    MYSQL_HOST = url.hostname
    MYSQL_USER = unquote(url.username or "")
    MYSQL_PASSWORD = unquote(url.password or "")
    MYSQL_DATABASE = url.path.lstrip("/")
    MYSQL_PORT = url.port or 3306

else:
    MYSQL_HOST = "localhost"
    MYSQL_USER = "root"
    MYSQL_PASSWORD = "YOUR_LOCAL_PASSWORD"
    MYSQL_DATABASE = "legal_learning"
    MYSQL_PORT = 3306

print("DATABASE_URL detected:", bool(DATABASE_URL))
print("MYSQL_HOST:", MYSQL_HOST)
