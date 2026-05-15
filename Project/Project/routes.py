from flask import render_template, request, redirect, url_for, jsonify
import os
from utils import (
    parse_student_excel, parse_word_questions, get_mock_questions, get_mock_students,
    generate_student_diagnosis, get_personalized_homework,
    get_class_overview, generate_test_analysis,
    add_mistake, get_student_mistakes, mark_mastered, get_similar_question,
    load_mistakes, save_mistakes
)

# 全局数据存储
students_data = []
questions_db = []

def init_data():
    global students_data, questions_db
    if not students_data:
        if os.path.exists('学生信息表.xlsx'):
            students_data = parse_student_excel('学生信息表.xlsx')
        else:
            students_data = get_mock_students()
    if not questions_db:
        if os.path.exists('题库.docx'):
            questions_db = parse_word_questions('题库.docx')
        else:
            questions_db = get_mock_questions()

def register_routes(app):
    init_data()
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/student')
    def student():
        student_name = request.args.get('name', '刘子墨')
        student = next((s for s in students_data if s['姓名'] == student_name), students_data[0])
        diagnosis = generate_student_diagnosis(student)
        homework = get_personalized_homework(student, questions_db)
        return render_template('student.html', 
                             student=student, diagnosis=diagnosis, homework=homework,
                             students=[s['姓名'] for s in students_data])
    
    @app.route('/teacher')
    def teacher():
        overview = get_class_overview(students_data)
        analysis = generate_test_analysis(students_data, questions_db)
        return render_template('teacher.html', overview=overview, analysis=analysis, students=students_data)
    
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
    
    # ==================== API 路由 ====================
    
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
            values = [student['知识掌握'], student['实验探究'], student['逻辑推理'], 
                     student['审题习惯'], student['学习参与'], student['心理状态']]
            return jsonify({'indicators': indicators, 'values': values})
        return jsonify({'error': 'not found'})
    
    @app.route('/api/submit_answer', methods=['POST'])
    def submit_answer():
        data = request.json
        student_name = data.get('student')
        question_id = data.get('question_id')
        user_answer = data.get('user_answer', '').strip()
        
        question = next((q for q in questions_db if q['id'] == question_id), None)
        if not question:
            return jsonify({'success': False, 'error': '题目不存在'})
        
        correct_answer = question.get('answer', '')
        is_correct = user_answer.lower() == correct_answer.lower()
        
        if not is_correct:
            add_mistake(student_name, question, user_answer, correct_answer, question_id)
        
        return jsonify({
            'success': True,
            'is_correct': is_correct,
            'correct_answer': correct_answer,
            'message': '回答正确！' if is_correct else '回答错误，已加入错题本'
        })
    
    @app.route('/api/mistakes/<student_name>')
    def mistakes_list(student_name):
        mistakes = get_student_mistakes(student_name, include_mastered=False)
        return jsonify(mistakes)
    
    @app.route('/api/retry', methods=['POST'])
    def retry_question():
        data = request.json
        student_name = data.get('student')
        question_id = data.get('question_id')
        
        mistakes = get_student_mistakes(student_name, include_mastered=True)
        mistake = next((m for m in mistakes if m.get('question_id') == question_id), None)
        if not mistake:
            return jsonify({'success': False, 'error': '错题记录不存在'})
        
        similar_q = get_similar_question(mistake, questions_db)
        if similar_q:
            return jsonify({'success': True, 'question': similar_q})
        return jsonify({'success': False, 'error': '没有找到合适的变式题'})
    
    @app.route('/api/master', methods=['POST'])
    def mark_master():
        data = request.json
        student_name = data.get('student')
        question_id = data.get('question_id')
        mark_mastered(student_name, question_id)
        return jsonify({'success': True})
    
    @app.route('/api/question/<int:qid>')
    def get_question(qid):
        question = next((q for q in questions_db if q['id'] == qid), None)
        if question:
            return jsonify(question)
        return jsonify({'error': 'not found'}), 404