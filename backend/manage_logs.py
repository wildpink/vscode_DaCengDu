#!/usr/bin/env python
"""
日志管理脚本

使用方法：
    python manage_logs.py --tail django.log          # 查看日志末尾
    python manage_logs.py --error django.log        # 只看错误日志
    python manage_logs.py --search "用户登录"       # 搜索关键词
    python manage_logs.py --stats django.log        # 日志统计
    python manage_logs.py --clear                   # 清空所有日志
"""

import os
import re
import sys
import argparse
from datetime import datetime
from collections import Counter

# 日志文件目录
LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')


def get_log_files():
    """获取所有日志文件"""
    log_files = []
    for filename in os.listdir(LOG_DIR):
        if filename.endswith('.log'):
            filepath = os.path.join(LOG_DIR, filename)
            log_files.append((filename, filepath))
    return sorted(log_files)


def tail_log(filepath, lines=100):
    """查看日志末尾"""
    if not os.path.exists(filepath):
        print(f"日志文件不存在: {filepath}")
        return

    print(f"\n=== {os.path.basename(filepath)} (末尾 {lines} 行) ===\n")
    with open(filepath, 'r', encoding='utf-8') as f:
        all_lines = f.readlines()
        for line in all_lines[-lines:]:
            print(line.rstrip())


def filter_errors(filepath):
    """只显示错误日志"""
    if not os.path.exists(filepath):
        print(f"日志文件不存在: {filepath}")
        return

    print(f"\n=== {os.path.basename(filepath)} (错误日志) ===\n")
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            if 'ERROR' in line:
                print(line.rstrip())


def search_logs(keyword, log_file=None):
    """搜索日志关键词"""
    log_files = []

    if log_file:
        filepath = os.path.join(LOG_DIR, log_file)
        if os.path.exists(filepath):
            log_files = [(log_file, filepath)]
    else:
        log_files = get_log_files()

    print(f"\n=== 搜索关键词: {keyword} ===\n")
    found_count = 0

    for filename, filepath in log_files:
        file_found = 0
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                if keyword in line:
                    print(f"[{filename}] {line.rstrip()}")
                    found_count += 1
                    file_found += 1

        if file_found > 0:
            print(f"--- 在 {filename} 中找到 {file_count} 条 ---\n")

    print(f"\n总共找到 {found_count} 条匹配的日志\n")


def analyze_logs(filepath):
    """分析日志统计信息"""
    if not os.path.exists(filepath):
        print(f"日志文件不存在: {filepath}")
        return

    stats = {
        'ERROR': 0,
        'WARNING': 0,
        'INFO': 0,
        'DEBUG': 0,
    }

    modules = Counter()

    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            # 统计日志级别
            for level in stats:
                if level in line:
                    stats[level] += 1

            # 提取模块信息
            module_match = re.search(r'\[([^\]]+)\]', line)
            if module_match:
                module = module_match.group(1)
                modules[module] += 1

    # 打印统计结果
    print(f"\n=== {os.path.basename(filepath)} 日志统计 ===\n")

    print("日志级别分布:")
    for level, count in stats.items():
        if count > 0:
            percentage = count / sum(stats.values()) * 100
            print(f"  {level:8s}: {count:6d} ({percentage:5.2f}%)")

    print(f"\n总计: {sum(stats.values())} 条日志\n")

    print("模块分布 (Top 10):")
    for module, count in modules.most_common(10):
        print(f"  {module:30s}: {count:6d}")


def clear_logs():
    """清空所有日志文件"""
    log_files = get_log_files()

    if not log_files:
        print("没有找到日志文件")
        return

    print("\n将清空以下日志文件:")
    for filename, _ in log_files:
        print(f"  - {filename}")

    confirm = input("\n确认清空所有日志? (yes/no): ")
    if confirm.lower() != 'yes':
        print("已取消")
        return

    for filename, filepath in log_files:
        try:
            open(filepath, 'w').close()
            print(f"✓ 已清空 {filename}")
        except Exception as e:
            print(f"✗ 清空 {filename} 失败: {e}")


def main():
    parser = argparse.ArgumentParser(description='日志管理工具')
    parser.add_argument('--tail', metavar='N', type=int, const=100, nargs='?',
                        help='查看日志末尾 N 行 (默认 100 行)')
    parser.add_argument('--error', action='store_true', help='只显示错误日志')
    parser.add_argument('--search', metavar='KEYWORD', help='搜索日志关键词')
    parser.add_argument('--stats', action='store_true', help='显示日志统计信息')
    parser.add_argument('--clear', action='store_true', help='清空所有日志文件')
    parser.add_argument('--file', help='指定日志文件名')

    args = parser.parse_args()

    # 确保日志目录存在
    os.makedirs(LOG_DIR, exist_ok=True)

    # 执行相应操作
    if args.clear:
        clear_logs()
    elif args.search:
        search_logs(args.search, args.file)
    elif args.stats:
        if args.file:
            filepath = os.path.join(LOG_DIR, args.file)
            analyze_logs(filepath)
        else:
            for filename, filepath in get_log_files():
                analyze_logs(filepath)
    elif args.error:
        if args.file:
            filepath = os.path.join(LOG_DIR, args.file)
            filter_errors(filepath)
        else:
            for filename, filepath in get_log_files():
                filter_errors(filepath)
    elif args.tail:
        if args.file:
            filepath = os.path.join(LOG_DIR, args.file)
            tail_log(filepath, args.tail)
        else:
            # 默认查看主日志
            filepath = os.path.join(LOG_DIR, 'django.log')
            tail_log(filepath, args.tail)
    else:
        # 默认显示所有日志文件
        print("\n=== 可用的日志文件 ===\n")
        log_files = get_log_files()
        if log_files:
            for filename, filepath in log_files:
                size = os.path.getsize(filepath) / 1024  # KB
                mtime = datetime.fromtimestamp(os.path.getmtime(filepath))
                print(f"  {filename:30s} {size:10.2f} KB  {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print("  没有找到日志文件")
        print()


if __name__ == '__main__':
    main()
