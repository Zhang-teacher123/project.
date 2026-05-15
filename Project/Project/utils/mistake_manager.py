# utils/mistake_manager.py
import json
import os
from datetime import datetime

MISTAKES_FILE = 'mistakes.json'

def load_mistakes():
    """加载所有错题记录"""
    if not os.path.exists(MISTAKES_FILE):
        return []
    with open(MISTAKES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_mistakes(mistakes):
    with open(MISTAKES_FILE, 'w', encoding='utf-8') as f:
        json.dump(mistakes, f, ensure_ascii=False, indent=2)

def add_mistake(student_name, question, user_answer, correct_answer, question_id=None):
    """记录一条错题"""
    mistakes = load_mistakes()
    # 查找是否已有相同学生相同题目的记录
    existing = None
    for m in mistakes:
        if m['student'] == student_name and (m.get('question_id') == question_id or m['question_text'] == question['question']):
            existing = m
            break
    if existing:
        existing['wrong_count'] += 1
        existing['last_wrong_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        existing['user_answer'] = user_answer
        existing['mastered'] = False   # 再次做错，重置掌握状态
    else:
        mistakes.append({
            'student': student_name,
            'question_id': question_id,
            'question_text': question['question'],
            'question_type': question.get('type', 'unknown'),
            'correct_answer': correct_answer,
            'user_answer': user_answer,
            'wrong_count': 1,
            'first_wrong_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'last_wrong_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'mastered': False
        })
    save_mistakes(mistakes)

def mark_mastered(student_name, question_id):
    """标记某错题已掌握"""
    mistakes = load_mistakes()
    for m in mistakes:
        if m['student'] == student_name and m.get('question_id') == question_id:
            m['mastered'] = True
            break
    save_mistakes(mistakes)

def get_student_mistakes(student_name, include_mastered=False):
    """获取学生的错题列表，默认只返回未掌握的"""
    mistakes = load_mistakes()
    result = [m for m in mistakes if m['student'] == student_name]
    if not include_mastered:
        result = [m for m in result if not m['mastered']]
    return result

def get_similar_question(question, questions_db):
    """
    根据错题，从题库中查找同类型、同知识点、难度相近的变式题
    返回一个新的题目（不包含原题）
    """
    if not questions_db:
        return None
    # 优先根据知识点匹配
    target_knowledge = question.get('knowledge', '')
    target_type = question.get('question_type', '')
    candidates = [q for q in questions_db if q.get('knowledge') == target_knowledge and q.get('type') == target_type and q['question'] != question['question_text']]
    if candidates:
        return candidates[0]
    # 降级：同类型
    candidates = [q for q in questions_db if q.get('type') == target_type and q['question'] != question['question_text']]
    if candidates:
        return candidates[0]
    return None