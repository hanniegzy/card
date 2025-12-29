"""数据备份与恢复模块"""

import os
import subprocess
import shutil
from datetime import datetime
from typing import Optional, List, Dict
from db_config import DB_CONFIG
from logger import logger


class BackupManager:
    """备份管理器"""

    def __init__(self, backup_dir: str = 'backups'):
        """
        初始化备份管理器
        :param backup_dir: 备份文件存储目录
        """
        self.backup_dir = backup_dir
        os.makedirs(backup_dir, exist_ok=True)
        self.db_config = DB_CONFIG

    def backup_database(self, custom_name: Optional[str] = None) -> Dict[str, any]:
        """
        备份数据库
        :param custom_name: 自定义备份文件名（不含扩展名）
        :return: 备份结果字典
        """
        try:
            # 生成备份文件名
            if custom_name:
                filename = f"{custom_name}.sql"
            else:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"backup_{timestamp}.sql"

            backup_path = os.path.join(self.backup_dir, filename)

            # 构建mysqldump命令
            cmd = [
                'mysqldump',
                f"--host={self.db_config['host']}",
                f"--port={self.db_config['port']}",
                f"--user={self.db_config['user']}",
                f"--password={self.db_config['password']}",
                '--single-transaction',
                '--routines',
                '--triggers',
                self.db_config['database']
            ]

            # 执行备份
            with open(backup_path, 'w', encoding='utf-8') as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    text=True
                )

            if result.returncode == 0:
                file_size = os.path.getsize(backup_path)
                logger.info(f"数据库备份成功: {filename}, 大小: {file_size} 字节")
                return {
                    'success': True,
                    'filename': filename,
                    'path': backup_path,
                    'size': file_size,
                    'message': '备份成功'
                }
            else:
                error_msg = result.stderr.decode('utf-8') if result.stderr else '未知错误'
                logger.error(f"数据库备份失败: {error_msg}")
                # 删除失败的文件
                if os.path.exists(backup_path):
                    os.remove(backup_path)
                return {
                    'success': False,
                    'message': f'备份失败: {error_msg}'
                }

        except FileNotFoundError:
            error_msg = "未找到mysqldump命令，请确保MySQL客户端工具已安装"
            logger.error(error_msg)
            return {
                'success': False,
                'message': error_msg
            }
        except Exception as e:
            logger.error(f"备份过程出错: {str(e)}", exc_info=True)
            return {
                'success': False,
                'message': f'备份失败: {str(e)}'
            }

    def restore_database(self, backup_file: str) -> Dict[str, any]:
        """
        恢复数据库
        :param backup_file: 备份文件名或完整路径
        :return: 恢复结果字典
        """
        try:
            # 处理文件路径
            if not os.path.isabs(backup_file):
                backup_path = os.path.join(self.backup_dir, backup_file)
            else:
                backup_path = backup_file

            if not os.path.exists(backup_path):
                return {
                    'success': False,
                    'message': f'备份文件不存在: {backup_file}'
                }

            # 构建mysql命令
            cmd = [
                'mysql',
                f"--host={self.db_config['host']}",
                f"--port={self.db_config['port']}",
                f"--user={self.db_config['user']}",
                f"--password={self.db_config['password']}",
                self.db_config['database']
            ]

            # 执行恢复
            with open(backup_path, 'r', encoding='utf-8') as f:
                result = subprocess.run(
                    cmd,
                    stdin=f,
                    stderr=subprocess.PIPE,
                    text=True
                )

            if result.returncode == 0:
                logger.info(f"数据库恢复成功: {backup_file}")
                return {
                    'success': True,
                    'message': '恢复成功'
                }
            else:
                error_msg = result.stderr.decode('utf-8') if result.stderr else '未知错误'
                logger.error(f"数据库恢复失败: {error_msg}")
                return {
                    'success': False,
                    'message': f'恢复失败: {error_msg}'
                }

        except FileNotFoundError:
            error_msg = "未找到mysql命令，请确保MySQL客户端工具已安装"
            logger.error(error_msg)
            return {
                'success': False,
                'message': error_msg
            }
        except Exception as e:
            logger.error(f"恢复过程出错: {str(e)}", exc_info=True)
            return {
                'success': False,
                'message': f'恢复失败: {str(e)}'
            }

    def list_backups(self) -> List[Dict[str, any]]:
        """
        列出所有备份文件
        :return: 备份文件列表
        """
        backups = []
        try:
            if os.path.exists(self.backup_dir):
                for filename in os.listdir(self.backup_dir):
                    if filename.endswith('.sql'):
                        filepath = os.path.join(self.backup_dir, filename)
                        file_stat = os.stat(filepath)
                        backups.append({
                            'filename': filename,
                            'size': file_stat.st_size,
                            'created_time': datetime.fromtimestamp(file_stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                            'modified_time': datetime.fromtimestamp(file_stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                        })

            # 按修改时间倒序排列
            backups.sort(key=lambda x: x['modified_time'], reverse=True)
            return backups
        except Exception as e:
            logger.error(f"列出备份文件失败: {str(e)}", exc_info=True)
            return []

    def delete_backup(self, backup_file: str) -> Dict[str, any]:
        """
        删除备份文件
        :param backup_file: 备份文件名
        :return: 删除结果字典
        """
        try:
            backup_path = os.path.join(self.backup_dir, backup_file)
            if os.path.exists(backup_path):
                os.remove(backup_path)
                logger.info(f"删除备份文件: {backup_file}")
                return {
                    'success': True,
                    'message': '删除成功'
                }
            else:
                return {
                    'success': False,
                    'message': '文件不存在'
                }
        except Exception as e:
            logger.error(f"删除备份文件失败: {str(e)}", exc_info=True)
            return {
                'success': False,
                'message': f'删除失败: {str(e)}'
            }


# 全局备份管理器实例
backup_manager = BackupManager()

