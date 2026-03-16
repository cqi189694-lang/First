# utils/logger.py
import logging
import sys
from pathlib import Path

from config import settings

# 创建logs目录
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

# 配置日志格式
log_format = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# 控制台处理器
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(log_format)
console_handler.setLevel(settings.LOG_LEVEL)

# 文件处理器
file_handler = logging.FileHandler(
    log_dir / "app.log",
    encoding="utf-8"
)
file_handler.setFormatter(log_format)
file_handler.setLevel(settings.LOG_LEVEL)

# 错误日志文件处理器
error_file_handler = logging.FileHandler(
    log_dir / "error.log",
    encoding="utf-8"
)
error_file_handler.setFormatter(log_format)
error_file_handler.setLevel(logging.ERROR)

# 根日志记录器
logger = logging.getLogger("mistake_analysis")
logger.setLevel(settings.LOG_LEVEL)
logger.addHandler(console_handler)
logger.addHandler(file_handler)
logger.addHandler(error_file_handler)

# 避免重复日志
logger.propagate = False

