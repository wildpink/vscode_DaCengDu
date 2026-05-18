"""
成绩管理服务层
"""

import json
import os
from pathlib import Path
from django.conf import settings
from django.db import transaction
from django.db import models
import pandas as pd

from apps.courses.models import Student, AssessmentItem, CourseObjective, Class
from apps.users.models import User
from .models import StudentScore, AchievementResult, ScoreConversionRule, ScoreUploadRecord
from apps.utils.helpers import (
    read_excel_file, convert_score_to_percentage,
    calculate_achievement_score, calculate_score_rate,
    generate_filename, clean_filename
)
from apps.utils.exceptions import ValidationError


class ScoreManagementService:
    """
    成绩管理服务
    """

    @staticmethod
    def upload_excel(file, class_id, user):
        """
        上传 Excel 文件
        :param file: 上传的文件
        :param class_id: 班级 ID
        :param user: 上传用户
        :return: 上传记录
        """
        # 验证班级
        try:
            class_obj = Class.objects.get(id=class_id)
        except Class.DoesNotExist:
            raise ValidationError('班级不存在')

        # 验证权限
        if not user.is_admin and class_obj.course.teacher_id != user.id:
            raise ValidationError('权限不足')

        # 验证文件大小
        if file.size > settings.FILE_UPLOAD_MAX_MEMORY_SIZE:
            raise ValidationError('文件大小超过限制（10MB）')

        # 生成文件名和路径
        filename = generate_filename(file.name, 'score_upload')
        media_root = Path(settings.MEDIA_ROOT) / 'score_uploads'
        media_root.mkdir(parents=True, exist_ok=True)
        file_path = media_root / filename

        # 保存文件
        with open(file_path, 'wb') as f:
            for chunk in file.chunks():
                f.write(chunk)

        # 创建上传记录
        record = ScoreUploadRecord.objects.create(
            class_obj=class_obj,
            uploader=user,
            original_filename=file.name,
            file_path=str(file_path),
            file_size=round(file.size / 1024, 2),
            status='completed'
        )

        return record

    @staticmethod
    def preview_excel(file_path):
        """
        预览 Excel 文件
        :param file_path: 文件路径
        :return: 表头和数据行
        """
        # 读取 Excel
        df = read_excel_file(file_path)

        # 获取表头
        headers = df.columns.tolist()

        # 获取前 10 行数据
        preview_rows = []
        for _, row in df.head(10).iterrows():
            preview_rows.append([str(x) if pd.notna(x) else '' for x in row.values])

        return {
            'headers': headers,
            'rows': preview_rows,
            'total_rows': len(df)
        }

    @staticmethod
    def validate_and_import_scores(record_id, column_mapping, score_data):
        """
        验证并导入成绩数据
        :param record_id: 上传记录 ID
        :param column_mapping: 列映射
        :param score_data: 成绩数据列表
        :return: 导入结果
        """
        # 获取上传记录
        try:
            record = ScoreUploadRecord.objects.get(id=record_id)
        except ScoreUploadRecord.DoesNotExist:
            raise ValidationError('上传记录不存在')

        class_obj = record.class_obj
        course = class_obj.course

        # 获取班级的所有考核项
        items = AssessmentItem.objects.filter(
            objective__course=course
        ).select_related('objective')
        items_dict = {item.id: item for item in items}

        # 获取预设转换规则
        default_rules = ScoreManagementService._get_default_conversion_rules()

        errors = []
        success_count = 0
        error_count = 0

        # 使用事务导入数据
        with transaction.atomic():
            for data in score_data:
                try:
                    # 获取学号和姓名
                    student_no = str(data.get('student_no', '')).strip()
                    student_name = str(data.get('student_name', '')).strip()

                    if not student_no or not student_name:
                        raise ValidationError('学号或姓名不能为空')

                    # 获取或创建学生
                    student, created = Student.objects.get_or_create(
                        student_no=student_no,
                        defaults={
                            'student_name': student_name,
                            'class_obj': class_obj
                        }
                    )

                    if not created and student.class_obj_id != class_obj.id:
                        raise ValidationError(f'学号 {student_no} 已在其他班级')

                    # 处理各考核项成绩
                    scores = data.get('scores', {})
                    for item_id, raw_score in scores.items():
                        if not raw_score or str(raw_score).strip() == '':
                            continue

                        try:
                            item_id = int(item_id)
                            item = items_dict.get(item_id)
                            if not item:
                                continue

                            # 转换成绩
                            percentage_score = convert_score_to_percentage(
                                raw_score,
                                item.score_type,
                                default_rules.get(item.score_type)
                            )

                            # 计算实际分值和得分率
                            actual_score = calculate_achievement_score(
                                percentage_score,
                                float(item.weight),
                                float(item.max_score)
                            )
                            score_rate = calculate_score_rate(
                                float(actual_score),
                                float(item.weight)
                            )

                            # 创建或更新成绩
                            StudentScore.objects.update_or_create(
                                student=student,
                                item=item,
                                defaults={
                                    'raw_score': str(raw_score),
                                    'percentage_score': percentage_score,
                                    'actual_score': actual_score,
                                    'score_rate': score_rate
                                }
                            )

                        except ValueError as e:
                            errors.append({
                                'row': data.get('row', ''),
                                'student_no': student_no,
                                'error': f'考核项 {item_id}: {str(e)}'
                            })
                            error_count += 1

                    success_count += 1

                except Exception as e:
                    errors.append({
                        'row': data.get('row', ''),
                        'student_no': data.get('student_no', ''),
                        'error': str(e)
                    })
                    error_count += 1

            # 更新班级学生数量
            class_obj.student_count = class_obj.students.count()
            class_obj.save()

            # 更新记录
            record.student_count = success_count
            record.status = 'completed'
            record.save()

        return {
            'upload_id': record.id,
            'total_rows': len(score_data),
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors
        }

    @staticmethod
    def _get_default_conversion_rules():
        """
        获取默认转换规则
        :return: 转换规则字典
        """
        rules = {
            'five_level': {
                '5': 100, '4': 85, '3': 75, '2': 60, '1': 40
            },
            'grade': {
                '优': 95, '良': 85, '中': 75, '合格': 60, '不合格': 40
            }
        }

        # 检查数据库中是否有自定义规则
        custom_rules = ScoreConversionRule.objects.all()
        for rule in custom_rules:
            try:
                conversion_data = json.loads(rule.conversion_json)
                rules[rule.rule_type] = conversion_data
            except:
                pass

        return rules

    @staticmethod
    def calculate_achievement(class_id):
        """
        计算班级达成度
        :param class_id: 班级 ID
        :return: 计算结果
        """
        # 获取班级
        try:
            class_obj = Class.objects.get(id=class_id)
        except Class.DoesNotExist:
            raise ValidationError('班级不存在')

        course = class_obj.course
        objectives = list(CourseObjective.objects.filter(course=course))

        # 获取班级学生
        students = list(class_obj.students.all())

        if not students or not objectives:
            return []

        student_ids = [s.id for s in students]
        objective_ids = [o.id for o in objectives]
        objective_map = {o.id: o for o in objectives}

        # 批量获取所有成绩，避免 N+1 查询
        all_scores = StudentScore.objects.filter(
            student_id__in=student_ids,
            item__objective_id__in=objective_ids
        ).select_related('student', 'item__objective')

        # 按 (student_id, objective_id) 分组聚合
        from collections import defaultdict
        score_sums = defaultdict(float)
        for score in all_scores:
            key = (score.student_id, score.item.objective_id)
            score_sums[key] += float(score.actual_score) if score.actual_score else 0

        results = []

        with transaction.atomic():
            for student in students:
                for objective in objectives:
                    total_actual = score_sums.get((student.id, objective.id), 0)

                    if total_actual > 0:
                        # 计算达成度 = 实际分值总和 / 课程目标权重
                        achievement_rate = calculate_score_rate(
                            total_actual,
                            float(objective.weight)
                        )

                        # 创建或更新达成度结果
                        AchievementResult.objects.update_or_create(
                            student=student,
                            objective=objective,
                            defaults={
                                'actual_score': total_actual,
                                'achievement_rate': achievement_rate
                            }
                        )

                        results.append({
                            'student': student.id,
                            'student_name': student.student_name,
                            'student_no': student.student_no,
                            'objective': objective.id,
                            'objective_name': objective.objective_name,
                            'actual_score': total_actual,
                            'achievement_rate': achievement_rate
                        })

        return results

    @staticmethod
    def calculate_batch(class_ids):
        """
        批量计算多班级达成度
        :param class_ids: 班级 ID 列表
        :return: 计算结果
        """
        results = []

        for class_id in class_ids:
            try:
                class_results = ScoreManagementService.calculate_achievement(class_id)
                results.extend(class_results)
            except Exception as e:
                results.append({
                    'error': f'班级 {class_id} 计算失败: {str(e)}'
                })

        return results

