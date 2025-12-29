"""缓存模块 - 提供数据缓存功能"""

import time
from typing import Optional, Dict, Any
from functools import wraps


class Cache:
    """简单的内存缓存实现"""

    def __init__(self, default_ttl: int = 300):
        """
        初始化缓存
        :param default_ttl: 默认过期时间（秒），默认5分钟
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        设置缓存
        :param key: 缓存键
        :param value: 缓存值
        :param ttl: 过期时间（秒），None使用默认值
        """
        ttl = ttl or self.default_ttl
        expire_time = time.time() + ttl
        self._cache[key] = {
            'value': value,
            'expire_time': expire_time
        }

    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存
        :param key: 缓存键
        :return: 缓存值，如果不存在或已过期返回None
        """
        if key not in self._cache:
            return None

        item = self._cache[key]
        if time.time() > item['expire_time']:
            # 已过期，删除
            del self._cache[key]
            return None

        return item['value']

    def delete(self, key: str) -> bool:
        """
        删除缓存（支持前缀匹配）
        :param key: 缓存键或前缀（如果以:结尾，则删除所有匹配前缀的键）
        :return: 是否删除成功
        """
        if key.endswith(':'):
            # 前缀匹配删除
            prefix = key
            keys_to_delete = [k for k in self._cache.keys() if k.startswith(prefix)]
            for k in keys_to_delete:
                del self._cache[k]
            return len(keys_to_delete) > 0
        else:
            # 精确匹配删除
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    def clear(self) -> None:
        """清空所有缓存"""
        self._cache.clear()

    def exists(self, key: str) -> bool:
        """
        检查缓存是否存在且未过期
        :param key: 缓存键
        :return: 是否存在
        """
        if key not in self._cache:
            return False

        item = self._cache[key]
        if time.time() > item['expire_time']:
            del self._cache[key]
            return False

        return True

    def get_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        :return: 统计信息字典
        """
        valid_count = sum(1 for item in self._cache.values()
                          if time.time() <= item['expire_time'])
        expired_count = len(self._cache) - valid_count

        return {
            'total_keys': len(self._cache),
            'valid_keys': valid_count,
            'expired_keys': expired_count,
            'default_ttl': self.default_ttl
        }


# 全局缓存实例
cache = Cache(default_ttl=300)  # 默认5分钟过期


def cached(ttl: Optional[int] = None, key_prefix: str = ''):
    """
    缓存装饰器
    :param ttl: 缓存过期时间（秒）
    :param key_prefix: 键前缀
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{key_prefix}:{func.__name__}:{str(args)}:{str(kwargs)}"

            # 尝试从缓存获取
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                return cached_value

            # 执行函数
            result = func(*args, **kwargs)

            # 存入缓存
            cache.set(cache_key, result, ttl)

            return result

        return wrapper

    return decorator

