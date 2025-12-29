"""数据库模块 - 负责数据库初始化和操作（MySQL版本）"""

import pymysql
from pymysql.cursors import DictCursor
import os
from typing import Optional, List, Dict, Tuple

# 尝试从配置文件导入数据库配置
try:
    from db_config import DB_CONFIG
except ImportError:
    # 如果配置文件不存在，使用默认配置
    DB_CONFIG = {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': 'xmr155668.',
        'database': 'cards_db',
        'charset': 'utf8mb4'
    }


class Database:
    """数据库管理类（MySQL）"""

    def __init__(self,
                 host: str = None,
                 port: int = None,
                 user: str = None,
                 password: str = None,
                 database: str = None,
                 charset: str = None):
        """初始化数据库连接配置"""
        # 使用传入参数或配置文件中的值
        self.host = host or DB_CONFIG.get('host', 'localhost')
        self.port = port or DB_CONFIG.get('port', 3306)
        self.user = user or DB_CONFIG.get('user', 'root')
        self.password = password if password is not None else DB_CONFIG.get('password', 'xmr155668.')
        self.database = database or DB_CONFIG.get('database', 'cards_db')
        self.charset = charset or DB_CONFIG.get('charset', 'utf8mb4')

        # 初始化数据库和表
        self.init_database()

    def get_connection(self):
        """获取数据库连接"""
        try:
            conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset=self.charset,
                cursorclass=DictCursor,
                autocommit=False
            )
            return conn
        except pymysql.Error as e:
            print(f"数据库连接失败: {e}")
            raise

    def init_database(self):
        """初始化数据库和表"""
        try:
            # 首先连接到MySQL服务器（不指定数据库）
            conn = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                charset=self.charset
            )
            cursor = conn.cursor()

            # 创建数据库（如果不存在）
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database} CHARACTER SET {self.charset} COLLATE {self.charset}_unicode_ci")
            conn.commit()
            cursor.close()
            conn.close()

            # 连接到指定数据库
            conn = self.get_connection()
            cursor = conn.cursor()

            # 创建用户表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(100) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)

            # 创建工艺卡片表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS process_cards (
                    tag_number VARCHAR(50) PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    unit VARCHAR(20),
                    normal_value DECIMAL(10, 2),
                    upper_limit DECIMAL(10, 2),
                    lower_limit DECIMAL(10, 2),
                    alarm_upper_limit DECIMAL(10, 2),
                    alarm_lower_limit DECIMAL(10, 2),
                    remarks TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)

            # 创建默认管理员用户（如果不存在）
            cursor.execute("""
                INSERT IGNORE INTO users (username, password) 
                VALUES ('admin', 'admin123')
            """)

            conn.commit()
            cursor.close()
            conn.close()

        except pymysql.Error as e:
            print(f"数据库初始化失败: {e}")
            raise

    def add_user(self, username: str, password: str) -> bool:
        """添加用户"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, password)
            )
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except pymysql.IntegrityError:
            return False  # 用户名已存在
        except Exception as e:
            print(f"添加用户失败: {e}")
            return False

    def verify_user(self, username: str, password: str) -> bool:
        """验证用户登录"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                (username, password)
            )
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            return result is not None
        except Exception as e:
            print(f"验证用户失败: {e}")
            return False

    def add_process_card(self, tag_number: str, name: str, unit: str = "",
                        normal_value: Optional[float] = None,
                        upper_limit: Optional[float] = None,
                        lower_limit: Optional[float] = None,
                        alarm_upper_limit: Optional[float] = None,
                        alarm_lower_limit: Optional[float] = None,
                        remarks: str = "") -> bool:
        """添加工艺卡片（考虑实体完整性：位号为主键）"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO process_cards 
                (tag_number, name, unit, normal_value, upper_limit, lower_limit,
                 alarm_upper_limit, alarm_lower_limit, remarks)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (tag_number, name, unit, normal_value, upper_limit, lower_limit,
                  alarm_upper_limit, alarm_lower_limit, remarks))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except pymysql.IntegrityError:
            return False  # 位号已存在
        except Exception as e:
            print(f"添加工艺卡片失败: {e}")
            return False

    def update_process_card(self, tag_number: str, name: str = None, unit: str = None,
                           normal_value: Optional[float] = None,
                           upper_limit: Optional[float] = None,
                           lower_limit: Optional[float] = None,
                           alarm_upper_limit: Optional[float] = None,
                           alarm_lower_limit: Optional[float] = None,
                           remarks: str = None) -> bool:
        """更新工艺卡片信息"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # 构建动态更新语句
            updates = []
            params = []

            if name is not None:
                updates.append("name = %s")
                params.append(name)
            if unit is not None:
                updates.append("unit = %s")
                params.append(unit)
            if normal_value is not None:
                updates.append("normal_value = %s")
                params.append(normal_value)
            if upper_limit is not None:
                updates.append("upper_limit = %s")
                params.append(upper_limit)
            if lower_limit is not None:
                updates.append("lower_limit = %s")
                params.append(lower_limit)
            if alarm_upper_limit is not None:
                updates.append("alarm_upper_limit = %s")
                params.append(alarm_upper_limit)
            if alarm_lower_limit is not None:
                updates.append("alarm_lower_limit = %s")
                params.append(alarm_lower_limit)
            if remarks is not None:
                updates.append("remarks = %s")
                params.append(remarks)

            if not updates:
                cursor.close()
                conn.close()
                return False

            # updated_at 会自动更新（ON UPDATE CURRENT_TIMESTAMP）
            params.append(tag_number)

            sql = f"UPDATE process_cards SET {', '.join(updates)} WHERE tag_number = %s"
            cursor.execute(sql, params)
            conn.commit()
            affected_rows = cursor.rowcount
            cursor.close()
            conn.close()
            return affected_rows > 0
        except Exception as e:
            print(f"更新失败: {e}")
            return False

    def delete_process_card(self, tag_number: str) -> bool:
        """删除工艺卡片"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM process_cards WHERE tag_number = %s", (tag_number,))
            conn.commit()
            deleted = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return deleted
        except Exception as e:
            print(f"删除失败: {e}")
            return False

    def get_process_card(self, tag_number: str) -> Optional[Dict]:
        """根据位号查询工艺卡片"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM process_cards WHERE tag_number = %s", (tag_number,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            if row:
                return dict(row)
            return None
        except Exception as e:
            print(f"查询失败: {e}")
            return None

    def search_process_cards(self, keyword: str = "") -> List[Dict]:
        """搜索工艺卡片（支持位号、名称模糊查询）"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if keyword:
                cursor.execute("""
                    SELECT * FROM process_cards 
                    WHERE tag_number LIKE %s OR name LIKE %s
                    ORDER BY tag_number
                """, (f"%{keyword}%", f"%{keyword}%"))
            else:
                cursor.execute("SELECT * FROM process_cards ORDER BY tag_number")

            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"搜索失败: {e}")
            return []

    def get_all_process_cards(self) -> List[Dict]:
        """获取所有工艺卡片"""
        return self.search_process_cards()

    def get_all_users(self) -> List[Dict]:
        """获取所有用户（系统维护用）"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, created_at FROM users ORDER BY id")
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"获取用户列表失败: {e}")
            return []

    def delete_user(self, username: str) -> bool:
        """删除用户（不能删除admin）"""
        if username == "admin":
            return False
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE username = %s", (username,))
            conn.commit()
            deleted = cursor.rowcount > 0
            cursor.close()
            conn.close()
            return deleted
        except Exception as e:
            print(f"删除用户失败: {e}")
            return False
