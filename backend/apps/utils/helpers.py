"""
通用工具函数
"""

import uuid
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from django.conf import settings

# 配置 matplotlib 使用非交互式后端
matplotlib.use('Agg')


def generate_filename(original_filename, prefix=None):
    """
    生成唯一文件名
    :param original_filename: 原始文件名
    :param prefix: 文件名前缀
    :return: 唯一文件名
    """
    # 获取文件扩展名
    ext = original_filename.split('.')[-1] if '.' in original_filename else ''

    # 生成唯一标识
    unique_id = uuid.uuid4().hex[:8]

    # 拼接文件名
    if prefix:
        filename = f"{prefix}_{unique_id}.{ext}" if ext else f"{prefix}_{unique_id}"
    else:
        filename = f"{unique_id}.{ext}" if ext else unique_id

    return filename


def read_excel_file(file_path):
    """
    读取 Excel 文件
    :param file_path: 文件路径
    :return: DataFrame
    """
    try:
        # 尝试读取 Excel 文件
        df = pd.read_excel(file_path, engine='openpyxl')

        # 检查数据是否为空
        if df.empty:
            raise ValueError("Excel 文件为空")

        return df
    except Exception as e:
        raise ValueError(f"读取 Excel 文件失败: {str(e)}")


def convert_score_to_percentage(score, score_type='percentage', custom_rules=None):
    """
    将不同格式的成绩转换为百分制
    :param score: 原始成绩
    :param score_type: 成绩类型（percentage/five_level/grade）
    :param custom_rules: 自定义转换规则
    :return: 百分制成绩
    """
    # 预设转换规则
    default_rules = {
        'five_level': {
            '5': 100, '4': 85, '3': 75, '2': 60, '1': 40
        },
        'grade': {
            '优': 95, '良': 85, '中': 75, '合格': 60, '不合格': 40
        }
    }

    # 如果是百分制，直接返回
    if score_type == 'percentage':
        try:
            score_val = float(score)
            if not 0 <= score_val <= 100:
                raise ValueError(f"百分制成绩 {score} 超出范围")
            return score_val
        except (ValueError, TypeError):
            raise ValueError(f"无效的百分制成绩: {score}")

    # 使用自定义规则或默认规则
    rules = custom_rules if custom_rules else default_rules.get(score_type, {})

    # 转换成绩
    score_str = str(score).strip()
    if score_str in rules:
        return rules[score_str]
    else:
        raise ValueError(f"无法转换 {score_type} 成绩: {score}")


def calculate_achievement_score(raw_score, weight, max_score=100):
    """
    计算考核项实际分值
    :param raw_score: 原始成绩
    :param weight: 权重百分比
    :param max_score: 考核项满分值
    :return: 实际分值
    """
    return round(raw_score * (weight / max_score), 2)


def calculate_score_rate(actual_score, weight):
    """
    计算得分率
    :param actual_score: 实际分值
    :param weight: 应得分数（权重）
    :return: 得分率
    """
    if weight == 0:
        return 0
    return round(actual_score / weight, 4)


def generate_scatter_chart(data, title, x_label, y_label, x_data, y_data, avg_y, output_path):
    """
    生成散点图
    :param data: 数据列表 [{"name": "张三", "x": 1, "y": 0.85}, ...]
    :param title: 图表标题
    :param x_label: X 轴标签
    :param y_label: Y 轴标签
    :param x_data: X 轴数据（学号或姓名列表）
    :param y_data: Y 轴数据（达成度列表）
    :param avg_y: 平均值
    :param output_path: 输出路径
    """
    # 设置中文字体（必须在创建图形之前）
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False

    plt.figure(figsize=(12, 6))

    # 根据达成度设置颜色
    colors = []
    for y in y_data:
        if y < 0.6:
            colors.append('red')
        elif y < 0.7:
            colors.append('orange')
        elif y < 0.8:
            colors.append('#FFD700')  # 金黄色
        else:
            colors.append('green')

    # 绘制散点图
    plt.scatter(x_data, y_data, c=colors, s=100, alpha=0.7)

    # 添加平均值参考线
    plt.axhline(y=avg_y, color='blue', linestyle='-', linewidth=2, label=f'平均值: {avg_y:.4f}')

    # 设置图表属性
    plt.title(title, fontsize=14)
    plt.xlabel(x_label, fontsize=12)
    plt.ylabel(y_label, fontsize=12)

    # 显示网格
    plt.grid(True, linestyle='--', alpha=0.3)

    # 显示图例
    plt.legend(fontsize=10)

    # 调整布局
    plt.tight_layout()

    # 保存图表
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()


def validate_weight_sum(weights, expected_sum=100):
    """
    验证权重总和
    :param weights: 权重列表
    :param expected_sum: 期望的总和
    :return: 是否有效
    """
    total = sum(weights)
    # 允许浮点数误差
    return abs(total - expected_sum) < 0.01


def format_datetime(dt=None):
    """
    格式化日期时间
    :param dt: datetime 对象，默认为当前时间
    :return: 格式化后的字符串
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime('%Y-%m-%d %H:%M:%S')


def get_file_size(file_path):
    """
    获取文件大小（以 KB 为单位）
    :param file_path: 文件路径
    :return: 文件大小（KB）
    """
    import os
    size_bytes = os.path.getsize(file_path)
    return round(size_bytes / 1024, 2)


def clean_filename(filename):
    """
    清理文件名，移除非法字符
    :param filename: 原始文件名
    :return: 清理后的文件名
    """
    import re
    # 移除或替换非法字符
    cleaned = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # 去除首尾空格
    cleaned = cleaned.strip()
    return cleaned
