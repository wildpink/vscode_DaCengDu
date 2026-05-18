"""
报表生成服务层
"""

import os
from pathlib import Path
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from django.db import models
from django.conf import settings
from django.db.models import Avg

from apps.courses.models import Class, Student, AssessmentItem, CourseObjective
from apps.scores.models import StudentScore, AchievementResult
from .models import ReportRecord
from apps.utils.helpers import (
    generate_scatter_chart, clean_filename, get_file_size
)
from apps.utils.exceptions import ValidationError


class ReportGenerationService:
    """
    报表生成服务
    """

    @staticmethod
    def generate_raw_scores_report(class_id, user):
        """
        生成原始考核成绩表
        :param class_id: 班级 ID
        :param user: 生成用户
        :return: 报表记录
        """
        # 获取班级
        try:
            class_obj = Class.objects.select_related('course').get(id=class_id)
        except Class.DoesNotExist:
            raise ValidationError('班级不存在')

        # 权限检查
        if not user.is_admin and class_obj.course.teacher_id != user.id:
            raise ValidationError('权限不足')

        # 获取班级学生
        students = class_obj.students.all().order_by('student_no')

        # 获取课程考核项
        items = AssessmentItem.objects.filter(
            objective__course=class_obj.course
        ).select_related('objective').order_by('objective__sort_order', 'sort_order')

        # 创建 Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "原始考核成绩表"

        # 表头
        headers = ['学号', '姓名', '班级']
        for item in items:
            headers.append(item.item_name)

        # 写入表头
        ws.append(headers)

        # 设置表头样式
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")

        # 写入数据
        for student in students:
            row_data = [student.student_no, student.student_name, class_obj.class_name]

            # 获取学生各考核项成绩
            for item in items:
                try:
                    score = StudentScore.objects.get(student=student, item=item)
                    row_data.append(score.raw_score or '')
                except StudentScore.DoesNotExist:
                    row_data.append('')

            ws.append(row_data)

        # 调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # 生成文件名
        clean_class_name = clean_filename(class_obj.class_name)
        filename = f"原始考核成绩表_{clean_class_name}.xlsx"

        # 保存文件
        media_root = Path(settings.MEDIA_ROOT) / 'reports' / 'raw_scores'
        media_root.mkdir(parents=True, exist_ok=True)
        file_path = media_root / filename
        wb.save(str(file_path))

        # 创建报表记录
        record = ReportRecord.objects.create(
            class_obj=class_obj,
            report_type='raw_scores',
            file_name=filename,
            file_path=str(file_path),
            file_size=get_file_size(str(file_path)),
            creator=user
        )

        return record

    @staticmethod
    def generate_achievement_report(class_id, user):
        """
        生成达成度分析表
        :param class_id: 班级 ID
        :param user: 生成用户
        :return: 报表记录
        """
        # 获取班级
        try:
            class_obj = Class.objects.select_related('course').get(id=class_id)
        except Class.DoesNotExist:
            raise ValidationError('班级不存在')

        # 权限检查
        if not user.is_admin and class_obj.course.teacher_id != user.id:
            raise ValidationError('权限不足')

        # 获取班级学生
        students = class_obj.students.all().order_by('student_no')

        # 获取课程目标和考核项
        objectives = CourseObjective.objects.filter(
            course=class_obj.course
        ).prefetch_related('assessment_items').order_by('sort_order')
        items = AssessmentItem.objects.filter(
            objective__course=class_obj.course
        ).select_related('objective').order_by('objective__sort_order', 'sort_order')

        # 创建 Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "达成度分析表"

        # 构建表头
        headers = ['学号', '姓名', '班级']

        # 考核项列
        for item in items:
            headers.extend([item.item_name, ''])

        # 课程目标列
        for objective in objectives:
            headers.extend([objective.objective_name, ''])

        # 总计列
        headers.extend(['课程总得分率', '课程总达成度'])

        # 写入表头
        ws.append(headers)

        # 写入第二行（分类）
        second_row = ['', '', '']
        for item in items:
            second_row.extend(['实际分值', '得分率'])
        for objective in objectives:
            second_row.extend(['实际分值', '达成度'])
        second_row.extend(['', ''])
        ws.append(second_row)

        # 设置表头样式
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")

        for cell in ws[2]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")

        # 写入数据
        total_achievement_rates = []

        # 计算课程权重总和
        course_total_weight = sum(obj.weight for obj in objectives) if objectives.exists() else 100

        # 预加载所有学生的成绩和达成度结果，避免N+1查询
        all_scores = StudentScore.objects.filter(
            student__in=students,
            item__in=items
        ).select_related('student', 'item')

        all_achievements = AchievementResult.objects.filter(
            student__in=students,
            objective__in=objectives
        ).select_related('student', 'objective')

        # 构建字典以便快速查找
        scores_dict = {}
        for score in all_scores:
            key = (score.student_id, score.item_id)
            scores_dict[key] = score

        achievements_dict = {}
        for achievement in all_achievements:
            key = (achievement.student_id, achievement.objective_id)
            achievements_dict[key] = achievement

        for student in students:
            row_data = [student.student_no, student.student_name, class_obj.class_name]

            # 考核项数据
            item_total_actual = 0
            for item in items:
                score = scores_dict.get((student.id, item.id))
                if score:
                    row_data.extend([
                        round(float(score.actual_score), 2) if score.actual_score else '',
                        round(float(score.score_rate), 4) if score.score_rate else ''
                    ])
                    item_total_actual += float(score.actual_score) if score.actual_score else 0
                else:
                    row_data.extend(['', ''])

            # 课程目标数据
            objective_achievement_rates = []
            for objective in objectives:
                achievement = achievements_dict.get((student.id, objective.id))
                if achievement:
                    row_data.extend([
                        round(float(achievement.actual_score), 2) if achievement.actual_score else '',
                        round(float(achievement.achievement_rate), 4) if achievement.achievement_rate else ''
                    ])
                    objective_achievement_rates.append(float(achievement.achievement_rate) if achievement.achievement_rate else 0)
                else:
                    row_data.extend(['', ''])

            # 课程总达成度 = 所有考核项实际分值之和 / 100（需求文档 2.5.4）
            course_total_score_rate = item_total_actual / 100 if item_total_actual > 0 else 0
            course_total_achievement = course_total_score_rate
            row_data.extend([
                round(course_total_score_rate, 4),
                round(course_total_achievement, 4)
            ])

            total_achievement_rates.append(course_total_achievement)
            ws.append(row_data)

        # 添加平均值行
        avg_row = ['', '', '平均值']

        # 考核项平均值
        for item in items:
            avg_actual = StudentScore.objects.filter(
                item=item,
                student__class_obj=class_obj
            ).aggregate(avg=models.Avg('actual_score'))['avg'] or 0
            avg_rate = StudentScore.objects.filter(
                item=item,
                student__class_obj=class_obj
            ).aggregate(avg=models.Avg('score_rate'))['avg'] or 0
            avg_row.extend([round(avg_actual, 2), round(avg_rate, 4)])

        # 课程目标平均值
        for objective in objectives:
            avg_actual = AchievementResult.objects.filter(
                objective=objective,
                student__class_obj=class_obj
            ).aggregate(avg=models.Avg('actual_score'))['avg'] or 0
            avg_rate = AchievementResult.objects.filter(
                objective=objective,
                student__class_obj=class_obj
            ).aggregate(avg=models.Avg('achievement_rate'))['avg'] or 0
            avg_row.extend([round(avg_actual, 2), round(avg_rate, 4)])

        # 总计平均值
        total_avg = sum(total_achievement_rates) / len(total_achievement_rates) if total_achievement_rates else 0
        avg_row.extend([round(total_avg, 4), round(total_avg, 4)])

        ws.append(avg_row)

        # 设置平均值行样式
        for cell in ws[ws.max_row]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")

        # 调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # 生成文件名
        clean_class_name = clean_filename(class_obj.class_name)
        filename = f"达成度_{clean_class_name}.xlsx"

        # 保存文件
        media_root = Path(settings.MEDIA_ROOT) / 'reports' / 'achievement'
        media_root.mkdir(parents=True, exist_ok=True)
        file_path = media_root / filename
        wb.save(str(file_path))

        # 创建报表记录
        record = ReportRecord.objects.create(
            class_obj=class_obj,
            report_type='achievement',
            file_name=filename,
            file_path=str(file_path),
            file_size=get_file_size(str(file_path)),
            creator=user
        )

        return record

    @staticmethod
    def generate_achievement_chart(class_id, user):
        """
        生成达成度分析图
        :param class_id: 班级 ID
        :param user: 生成用户
        :return: 报表记录
        """
        # 获取班级
        try:
            class_obj = Class.objects.select_related('course').get(id=class_id)
        except Class.DoesNotExist:
            raise ValidationError('班级不存在')

        # 权限检查
        if not user.is_admin and class_obj.course.teacher_id != user.id:
            raise ValidationError('权限不足')

        # 获取班级学生及其课程总达成度
        students = Student.objects.filter(class_obj=class_obj).order_by('student_no')

        # 获取达成度结果
        results = AchievementResult.objects.filter(
            student__class_obj=class_obj
        ).select_related('student')

        # 计算每个学生的课程总达成度
        student_achievements = {}
        for result in results:
            student_id = result.student_id
            if student_id not in student_achievements:
                student_achievements[student_id] = []
            student_achievements[student_id].append(float(result.achievement_rate) if result.achievement_rate else 0)

        # 计算平均值
        x_data = []  # 学号
        y_data = []  # 达成度
        student_names = []

        for student in students:
            x_data.append(student.student_no)
            student_names.append(student.student_name)

            if student.id in student_achievements and student_achievements[student.id]:
                avg = sum(student_achievements[student.id]) / len(student_achievements[student.id])
                y_data.append(avg)
            else:
                y_data.append(0)

        # 计算班级平均达成度
        class_avg = sum(y_data) / len(y_data) if y_data else 0

        # 生成文件名
        clean_class_name = clean_filename(class_obj.class_name)
        filename = f"达成度分析图_{clean_class_name}.png"

        # 保存文件路径
        media_root = Path(settings.MEDIA_ROOT) / 'reports' / 'charts'
        media_root.mkdir(parents=True, exist_ok=True)
        file_path = media_root / filename

        # 生成图表
        generate_scatter_chart(
            data=[{'name': name, 'x': x, 'y': y} for x, y, name in zip(x_data, y_data, student_names)],
            title=f'{class_obj.class_name} 课程目标达成度分析',
            x_label='学号',
            y_label='课程目标总达成度',
            x_data=x_data,
            y_data=y_data,
            avg_y=class_avg,
            output_path=str(file_path)
        )

        # 创建报表记录
        record = ReportRecord.objects.create(
            class_obj=class_obj,
            report_type='chart',
            file_name=filename,
            file_path=str(file_path),
            file_size=get_file_size(str(file_path)),
            creator=user
        )

        return record

    @staticmethod
    def generate_merged_achievement_report(class_ids, user):
        """
        生成合并达成度表
        :param class_ids: 班级 ID 列表
        :param user: 生成用户
        :return: 报表记录
        """
        # 获取班级
        classes = Class.objects.filter(id__in=class_ids).select_related('course')

        if not classes.exists():
            raise ValidationError('班级不存在')

        # 权限检查
        for class_obj in classes:
            if not user.is_admin and class_obj.course.teacher_id != user.id:
                raise ValidationError(f'无权访问班级 {class_obj.class_name}')

        # 获取所有考核项（假设所有班级的考核结构相同）
        first_class = classes.first()
        items = AssessmentItem.objects.filter(
            objective__course=first_class.course
        ).select_related('objective').order_by('objective__sort_order', 'sort_order')

        # 创建 Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "合并达成度分析表"

        # 构建表头
        headers = ['班级', '考核项平均得分', '考核项平均得分率']

        # 写入表头
        ws.append(headers)

        # 设置表头样式
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")

        # 写入各班级数据
        for class_obj in classes:
            row_data = [class_obj.class_name]

            # 计算各考核项平均
            total_avg_actual = 0
            total_avg_rate = 0
            item_count = 0

            for item in items:
                avg_actual = StudentScore.objects.filter(
                    item=item,
                    student__class_obj=class_obj
                ).aggregate(avg=models.Avg('actual_score'))['avg'] or 0
                avg_rate = StudentScore.objects.filter(
                    item=item,
                    student__class_obj=class_obj
                ).aggregate(avg=models.Avg('score_rate'))['avg'] or 0

                total_avg_actual += float(avg_actual) if avg_actual else 0
                total_avg_rate += float(avg_rate) if avg_rate else 0
                item_count += 1

            row_data.extend([
                round(total_avg_actual / item_count, 2) if item_count > 0 else '',
                round(total_avg_rate / item_count, 4) if item_count > 0 else ''
            ])

            ws.append(row_data)

        # 添加平均行
        if classes.count() > 1:
            avg_row = ['总计平均']
            for item in items:
                avg_actual = StudentScore.objects.filter(
                    item=item,
                    student__class_obj__in=classes
                ).aggregate(avg=models.Avg('actual_score'))['avg'] or 0
                avg_rate = StudentScore.objects.filter(
                    item=item,
                    student__class_obj__in=classes
                ).aggregate(avg=models.Avg('score_rate'))['avg'] or 0
                avg_row.extend([round(avg_actual, 2), round(avg_rate, 4)])

            ws.append(avg_row)

            # 设置平均行样式
            for cell in ws[ws.max_row]:
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
                cell.alignment = Alignment(horizontal="center")

        # 调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        # 生成文件名
        class_names = '_'.join([clean_filename(c.class_name) for c in classes])
        filename = f"合并达成度_{class_names}.xlsx"

        # 保存文件
        media_root = Path(settings.MEDIA_ROOT) / 'reports' / 'merged'
        media_root.mkdir(parents=True, exist_ok=True)
        file_path = media_root / filename
        wb.save(str(file_path))

        # 创建报表记录（合并报表不关联单个班级）
        record = ReportRecord.objects.create(
            report_type='merged_achievement',
            file_name=filename,
            file_path=str(file_path),
            file_size=get_file_size(str(file_path)),
            creator=user
        )

        return record
