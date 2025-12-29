"""工艺卡片管理系统 - Web版本（Flask后端）"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from database import Database
from cache import cache
from logger import logger
from backup import backup_manager
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)  # 用于session加密

# 初始化数据库
try:
    db = Database()
    logger.info("数据库初始化成功")
except Exception as e:
    logger.error(f"数据库初始化失败: {e}", exc_info=True)
    db = None


@app.route('/')
def index():
    """首页 - 重定向到登录页"""
    if 'username' in session:
        return redirect(url_for('main_page'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not password:
            logger.warning(f"登录失败: 用户名或密码为空")
            return jsonify({'success': False, 'message': '请输入用户名和密码！'})

        if db and db.verify_user(username, password):
            session['username'] = username
            logger.log_operation('登录', username, '登录成功')
            # 清除用户相关的缓存
            cache.delete(f"user:{username}")
            return jsonify({'success': True, 'message': '登录成功！'})
        else:
            logger.warning(f"登录失败: 用户名或密码错误 - {username}")
            return jsonify({'success': False, 'message': '用户名或密码错误！'})

    # GET请求，显示登录页面
    if 'username' in session:
        return redirect(url_for('main_page'))
    return render_template('login.html')


@app.route('/logout')
def logout():
    """退出登录"""
    username = session.get('username', 'unknown')
    session.pop('username', None)
    logger.log_operation('退出登录', username)
    return redirect(url_for('login'))


@app.route('/main')
def main_page():
    """主页面"""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('main.html', username=session['username'])


@app.route('/api/cards', methods=['GET'])
def get_cards():
    """获取工艺卡片列表"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    keyword = request.args.get('keyword', '').strip()
    cache_key = f"cards:{keyword}"

    # 尝试从缓存获取
    cached_data = cache.get(cache_key)
    if cached_data is not None:
        logger.debug(f"从缓存获取卡片列表: {keyword}")
        return jsonify({'success': True, 'data': cached_data})

    try:
        cards = db.search_process_cards(keyword) if db else []
        # 存入缓存（5分钟）
        cache.set(cache_key, cards, ttl=300)
        logger.debug(f"查询卡片列表: {keyword}, 结果数量: {len(cards)}")
        return jsonify({'success': True, 'data': cards})
    except Exception as e:
        logger.error(f"获取卡片列表失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/cards/<tag_number>', methods=['GET'])
def get_card(tag_number):
    """获取单个工艺卡片"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        card = db.get_process_card(tag_number) if db else None
        if card:
            return jsonify({'success': True, 'data': card})
        else:
            return jsonify({'success': False, 'message': '卡片不存在'}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/cards', methods=['POST'])
def add_card():
    """添加工艺卡片"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        data = request.get_json()
        tag_number = data.get('tag_number', '').strip()
        name = data.get('name', '').strip()

        if not tag_number or not name:
            return jsonify({'success': False, 'message': '位号和名称为必填项！'})

        success = db.add_process_card(
            tag_number=tag_number,
            name=name,
            unit=data.get('unit', '').strip(),
            normal_value=float(data['normal_value']) if data.get('normal_value') else None,
            upper_limit=float(data['upper_limit']) if data.get('upper_limit') else None,
            lower_limit=float(data['lower_limit']) if data.get('lower_limit') else None,
            alarm_upper_limit=float(data['alarm_upper_limit']) if data.get('alarm_upper_limit') else None,
            alarm_lower_limit=float(data['alarm_lower_limit']) if data.get('alarm_lower_limit') else None,
            remarks=data.get('remarks', '').strip()
        )

        if success:
            # 清除相关缓存
            cache.delete('cards:')
            logger.log_operation('添加工艺卡片', username, f'位号: {tag_number}')
            return jsonify({'success': True, 'message': '添加成功！'})
        else:
            logger.warning(f"添加卡片失败: 位号已存在 - {tag_number}")
            return jsonify({'success': False, 'message': '添加失败！位号已存在。'})
    except ValueError as e:
        logger.error(f"添加卡片失败: 数值格式错误 - {str(e)}")
        return jsonify({'success': False, 'message': '数值格式错误！'})
    except Exception as e:
        logger.error(f"添加卡片失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/cards/<tag_number>', methods=['PUT'])
def update_card(tag_number):
    """更新工艺卡片"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        data = request.get_json()
        success = db.update_process_card(
            tag_number=tag_number,
            name=data.get('name'),
            unit=data.get('unit'),
            normal_value=float(data['normal_value']) if data.get('normal_value') else None,
            upper_limit=float(data['upper_limit']) if data.get('upper_limit') else None,
            lower_limit=float(data['lower_limit']) if data.get('lower_limit') else None,
            alarm_upper_limit=float(data['alarm_upper_limit']) if data.get('alarm_upper_limit') else None,
            alarm_lower_limit=float(data['alarm_lower_limit']) if data.get('alarm_lower_limit') else None,
            remarks=data.get('remarks')
        )

        if success:
            # 清除相关缓存
            cache.delete('cards:')
            logger.log_operation('修改工艺卡片', username, f'位号: {tag_number}')
            return jsonify({'success': True, 'message': '修改成功！'})
        else:
            logger.warning(f"修改卡片失败: {tag_number}")
            return jsonify({'success': False, 'message': '修改失败！'})
    except ValueError as e:
        logger.error(f"修改卡片失败: 数值格式错误 - {str(e)}")
        return jsonify({'success': False, 'message': '数值格式错误！'})
    except Exception as e:
        logger.error(f"修改卡片失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/cards/<tag_number>', methods=['DELETE'])
def delete_card(tag_number):
    """删除工艺卡片"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        success = db.delete_process_card(tag_number)
        if success:
            # 清除相关缓存
            cache.delete('cards:')
            logger.log_operation('删除工艺卡片', username, f'位号: {tag_number}')
            return jsonify({'success': True, 'message': '删除成功！'})
        else:
            logger.warning(f"删除卡片失败: {tag_number}")
            return jsonify({'success': False, 'message': '删除失败！'})
    except Exception as e:
        logger.error(f"删除卡片失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/users', methods=['GET'])
def get_users():
    """获取用户列表（系统维护）"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        users = db.get_all_users() if db else []
        return jsonify({'success': True, 'data': users})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/users', methods=['POST'])
def add_user():
    """添加用户"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        data = request.get_json()
        new_username = data.get('username', '').strip()
        password = data.get('password', '').strip()

        if not new_username or not password:
            return jsonify({'success': False, 'message': '用户名和密码不能为空！'})

        success = db.add_user(new_username, password)
        if success:
            logger.log_operation('添加用户', username, f'新用户: {new_username}')
            return jsonify({'success': True, 'message': '用户添加成功！'})
        else:
            logger.warning(f"添加用户失败: 用户名已存在 - {new_username}")
            return jsonify({'success': False, 'message': '用户名已存在！'})
    except Exception as e:
        logger.error(f"添加用户失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/users/<username>', methods=['DELETE'])
def delete_user(username):
    """删除用户"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    current_user = session.get('username')
    if username == 'admin':
        logger.warning(f"尝试删除admin用户: {current_user}")
        return jsonify({'success': False, 'message': '不能删除admin用户！'})

    try:
        success = db.delete_user(username)
        if success:
            logger.log_operation('删除用户', current_user, f'删除用户: {username}')
            return jsonify({'success': True, 'message': '用户删除成功！'})
        else:
            logger.warning(f"删除用户失败: {username}")
            return jsonify({'success': False, 'message': '删除失败！'})
    except Exception as e:
        logger.error(f"删除用户失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/help')
def help_page():
    """帮助页面"""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('help.html')


@app.route('/users')
def users_page():
    """用户管理页面"""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('users.html', username=session['username'])


@app.route('/backup')
def backup_page():
    """备份恢复页面"""
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('backup.html', username=session['username'])


# 备份恢复API
@app.route('/api/backup', methods=['POST'])
def create_backup():
    """创建备份"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        data = request.get_json() or {}
        custom_name = data.get('name')
        result = backup_manager.backup_database(custom_name)
        if result['success']:
            logger.log_operation('创建备份', username, f"文件名: {result.get('filename', '')}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"创建备份失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/backup', methods=['GET'])
def list_backups():
    """列出所有备份"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        backups = backup_manager.list_backups()
        return jsonify({'success': True, 'data': backups})
    except Exception as e:
        logger.error(f"列出备份失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/backup/restore', methods=['POST'])
def restore_backup():
    """恢复备份"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        data = request.get_json()
        backup_file = data.get('filename')
        if not backup_file:
            return jsonify({'success': False, 'message': '请指定备份文件'})

        result = backup_manager.restore_database(backup_file)
        if result['success']:
            # 清除所有缓存
            cache.clear()
            logger.log_operation('恢复备份', username, f"文件: {backup_file}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"恢复备份失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/backup/<filename>', methods=['DELETE'])
def delete_backup(filename):
    """删除备份"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        result = backup_manager.delete_backup(filename)
        if result['success']:
            logger.log_operation('删除备份', username, f"文件: {filename}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"删除备份失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/cache/stats', methods=['GET'])
def cache_stats():
    """获取缓存统计"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        stats = cache.get_stats()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/api/cache/clear', methods=['POST'])
def clear_cache():
    """清空缓存"""
    if 'username' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    username = session.get('username')
    try:
        cache.clear()
        logger.log_operation('清空缓存', username)
        return jsonify({'success': True, 'message': '缓存已清空'})
    except Exception as e:
        logger.error(f"清空缓存失败: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': str(e)}), 500


if __name__ == '__main__':
    logger.info("启动Web服务器...")
    app.run(debug=True, host='0.0.0.0', port=5000)


