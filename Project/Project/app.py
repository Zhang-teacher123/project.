# app.py
import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

# 导入自定义工具模块
from utils.file_parser import parse_student_excel, parse_word_questions
from utils.ai_diagnosis import generate_student_diagnosis, get_personalized_homework
from utils.analyzer import get_class_overview, generate_test_analysis
from utils.mistake_manager import (
    add_mistake, get_student_mistakes, mark_mastered, get_similar_question
)

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# 全局数据存储
students_data = []      # 学生信息列表
questions_db = []       # 题库列表

# 初始化示例数据（若文件存在则加载，否则使用内置模拟数据）
def init_sample_data():
    global students_data, questions_db
    if not students_data:
        # 尝试加载示例 Excel
        if os.path.exists('学生信息表.xlsx'):
            students_data = parse_student_excel('学生信息表.xlsx')
        else:
            # 模拟学生数据
            students_data = [
                {"姓名": "刘子墨", "知识掌握": 58, "实验探究": 52, "逻辑推理": 48, "审题习惯": 55, "学习参与": 50, "心理状态": 62, "成绩1": 68, "成绩2": 62, "成绩3": 54},
                {"姓名": "王一帆", "知识掌握": 72, "实验探究": 68, "逻辑推理": 70, "审题习惯": 65, "学习参与": 78, "心理状态": 80, "成绩1": 82, "成绩2": 79, "成绩3": 85},
                {"姓名": "李晨", "知识掌握": 45, "实验探究": 40, "逻辑推理": 42, "审题习惯": 48, "学习参与": 55, "心理状态": 58, "成绩1": 52, "成绩2": 48, "成绩3": 46},
                {"姓名": "孙雪", "知识掌握": 81, "实验探究": 76, "逻辑推理": 79, "审题习惯": 72, "学习参与": 68, "心理状态": 70, "成绩1": 88, "成绩2": 85, "成绩3": 90},
                {"姓名": "张子轩", "知识掌握": 63, "实验探究": 59, "逻辑推理": 61, "审题习惯": 66, "学习参与": 72, "心理状态": 75, "成绩1": 70, "成绩2": 68, "成绩3": 72}
            ]
    if not questions_db:
        # 尝试加载示例 Word 题库
        if os.path.exists('题库.docx'):
            questions_db = parse_word_questions('题库.docx')
        else:
            # 模拟题库
            questions_db = [
                {"id": 1, "type": "choice", "question": "牛顿第二定律的表达式是？", "options": ["F=mv", "F=ma", "F=kx", "F=ma^2"], "answer": "B", "level": "基础", "knowledge": "牛顿第二定律"},
                {"id": 2, "type": "choice", "question": "物体所受合力为零时，加速度是？", "options": ["最大", "恒定", "零", "无法确定"], "answer": "C", "level": "基础", "knowledge": "牛顿第二定律"},
                {"id": 3, "type": "calc", "question": "质量为2kg的物体受4N合力，加速度为？", "answer": "2 m/s^2", "level": "基础", "knowledge": "牛顿第二定律"},
                {"id": 4, "type": "fill", "question": "牛顿第二定律的核心公式是______。", "answer": "F=ma", "level": "基础", "knowledge": "牛顿第二定律"},
                {"id": 5, "type": "calc", "question": "质量2kg的物体受4N水平拉力，滑动摩擦力为2N，求加速度大小。", "answer": "1 m/s^2", "level": "提升", "knowledge": "牛顿第二定律-摩擦力"},
                {"id": 6, "type": "exp", "question": "设计探究加速度与力、质量关系的实验方案。", "answer": "控制变量法，打点计时器，平衡摩擦力", "level": "拓展", "knowledge": "实验探究"}
            ]

# 启动时初始化
init_sample_data()

# 确保上传目录存在
if not os.path.exists('uploads'):
    os.makedirs('uploads')

# ------------------- 页面路由 -------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/student')
def student():
    student_name = request.args.get('name', '刘子墨')
    student = next((s for s in students_data if s['姓名'] == student_name), students_data[0])
    diagnosis = generate_student_diagnosis(student)
    homework = get_personalized_homework(student, questions_db)
    return render_template('student.html', student=student, diagnosis=diagnosis, homework=homework, students=[s['姓名'] for s in students_data])

@app.route('/teacher')
def teacher():
    overview = get_class_overview(students_data)
    test_analysis = generate_test_analysis(students_data, questions_db)
    return render_template('teacher.html', overview=overview, analysis=test_analysis, students=students_data)

@app.route('/parent')
def parent():
    student_name = request.args.get('name', '刘子墨')
    student = next((s for s in students_data if s['姓名'] == student_name), students_data[0])
    diagnosis = generate_student_diagnosis(student)
    return render_template('parent.html', student=student, diagnosis=diagnosis)

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    global students_data, questions_db
    if request.method == 'POST':
        if 'student_file' in request.files:
            file = request.files['student_file']
            if file.filename.endswith(('.xlsx', '.xls')):
                filepath = os.path.join('uploads', file.filename)
                file.save(filepath)
                students_data = parse_student_excel(filepath)
        if 'question_file' in request.files:
            file = request.files['question_file']
            if file.filename.endswith('.docx'):
                filepath = os.path.join('uploads', file.filename)
                file.save(filepath)
                questions_db = parse_word_questions(filepath)
        return redirect(url_for('admin'))
    return render_template('admin.html', student_count=len(students_data), question_count=len(questions_db))

# ------------------- API 路由 -------------------
@app.route('/api/trend/<name>')
def trend_data(name):
    student = next((s for s in students_data if s['姓名'] == name), None)
    if student:
        return jsonify({'dates': ['月考1', '月考2', '月考3'], 'scores': [student['成绩1'], student['成绩2'], student['成绩3']]})
    return jsonify({'error': 'not found'})

@app.route('/api/radar/<name>')
def radar_data(name):
    student = next((s for s in students_data if s['姓名'] == name), None)
    if student:
        indicators = ['知识掌握', '实验探究', '逻辑推理', '审题习惯', '学习参与', '心理状态']
        values = [student['知识掌握'], student['实验探究'], student['逻辑推理'], student['审题习惯'], student['学习参与'], student['心理状态']]
        return jsonify({'indicators': indicators, 'values': values})
    return jsonify({'error': 'not found'})

# ---------- 错题本 API ----------
@app.route('/api/submit_answer', methods=['POST'])
def submit_answer():
    """提交答案并自动批改，错误则自动记录错题"""
    data = request.json
    student_name = data.get('student')
    question_id = data.get('question_id')
    user_answer = data.get('user_answer', '').strip()

    # 查找题目
    question = next((q for q in questions_db if q['id'] == question_id), None)
    if not question:
        return jsonify({'success': False, 'error': '题目不存在'})

    correct_answer = question.get('answer', '')
    # 简单判断正误（可根据题型扩展）
    is_correct = user_answer.lower() == correct_answer.lower()

    if not is_correct:
        # 记录错题
        add_mistake(student_name, question, user_answer, correct_answer, question_id)

    return jsonify({
        'success': True,
        'is_correct': is_correct,
        'correct_answer': correct_answer,
        'message': '回答正确！' if is_correct else '回答错误，已加入错题本'
    })

@app.route('/api/mistakes/<student_name>')
def mistakes_list(student_name):
    """获取学生未掌握的错题列表"""
    mistakes = get_student_mistakes(student_name, include_mastered=False)
    return jsonify(mistakes)

@app.route('/api/retry', methods=['POST'])
def retry_question():
    """根据错题推荐一道同类型变式题"""
    data = request.json
    student_name = data.get('student')
    mistake_id = data.get('mistake_id')  # 错题记录中的 question_id

    # 从错题中找到原题信息
    mistakes = get_student_mistakes(student_name, include_mastered=True)
    mistake = next((m for m in mistakes if m.get('question_id') == mistake_id), None)
    if not mistake:
        return jsonify({'success': False, 'error': '错题记录不存在'})

    similar_q = get_similar_question(mistake, questions_db)
    if similar_q:
        return jsonify({'success': True, 'question': similar_q})
    else:
        return jsonify({'success': False, 'error': '没有找到合适的变式题'})

@app.route('/api/master', methods=['POST'])
def mark_master():
    """标记错题为已掌握"""
    data = request.json
    student_name = data.get('student')
    question_id = data.get('question_id')
    mark_mastered(student_name, question_id)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True)