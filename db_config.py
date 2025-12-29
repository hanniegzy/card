"""数据库配置文件 - MySQL连接配置"""

# MySQL数据库连接配置
# 请根据您的MySQL服务器配置修改以下参数

DB_CONFIG = {
    'host': 'localhost',      # MySQL服务器地址
    'port': 3306,             # MySQL端口（默认3306）
    'user': 'root',           # MySQL用户名
    'password': 'xmr155668.',           # MySQL密码（请修改为您的密码）
    'database': 'cards_db',  # 数据库名称
    'charset': 'utf8mb4'      # 字符集
}

# 使用示例：
# 如果您的MySQL密码是 '123456'，请修改为：
# 'password': '123456'
#
# 如果MySQL运行在远程服务器，请修改host：
# 'host': '192.168.1.100'
#
# 如果使用非默认端口，请修改port：
# 'port': 3307

