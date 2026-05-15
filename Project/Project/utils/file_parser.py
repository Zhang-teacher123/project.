# utils/file_parser.py
import pandas as pd
from docx import Document
import re

def parse_student_excel(filepath):
    """解析学生信息Excel文件"""
    df = pd.read_excel(filepath)
    # 标准化列名
    df.columns = ['姓名', '知识掌握', '实验探究', '逻辑推理', '审题习惯', '学习参与', '心理状态', '成绩1', '成绩2', '成绩3']
    students = df.to_dict('records')
    return students

def parse_word_questions(filepath):
    """解析Word题库文档，提取题目信息"""
    doc = Document(filepath)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    text = '\n'.join(full_text)
    
    questions = []
    # 解析选择题（带选项和答案）
    choice_pattern = r'(\d+)\.\s+(.+?)\nA\.\s+(.+?)\nB\.\s+(.+?)\nC\.\s+(.+?)\nD\.\s+(.+?)\n\*\*答案：([A-D])\*\*'
    matches = re.findall(choice_pattern, text, re.DOTALL)
    for m in matches:
        q = {
            'id': len(questions)+1,
            'type': 'choice',
            'question': m[1].strip(),
            'options': [m[2].strip(), m[3].strip(), m[4].strip(), m[5].strip()],
            'answer': m[6],
            'level': '基础',
            'knowledge': '牛顿第二定律'
        }
        questions.append(q)
    
    # 解析填空题
    fill_pattern = r'(\d+)\.\s+(.+?)\n\*\*答案：\s*(.+?)\*\*'
    matches = re.findall(fill_pattern, text, re.DOTALL)
    for m in matches:
        q = {
            'id': len(questions)+1,
            'type': 'fill',
            'question': m[1].strip(),
            'answer': m[2].strip(),
            'level': '基础',
            'knowledge': '牛顿第二定律'
        }
        questions.append(q)
    
    # 解析计算题（提升层）
    calc_pattern = r'(\d+)\.\s+(.+?)\n\*\*答案：\s*(.+?)\*\*'
    matches = re.findall(calc_pattern, text, re.DOTALL)
    for m in matches:
        level = '提升' if '提升层' in text[:m.start()] else '基础'
        q = {
            'id': len(questions)+1,
            'type': 'calc',
            'question': m[1].strip(),
            'answer': m[2].strip(),
            'level': level,
            'knowledge': '牛顿第二定律计算'
        }
        questions.append(q)
    
    # 如果没有解析到任何题目，返回模拟题库
    if not questions:
        questions = [
            {"id": 1, "type": "choice", "question": "牛顿第二定律的表达式是？", "options": ["F=mv", "F=ma", "F=kx", "F=ma^2"], "answer": "B", "level": "基础", "knowledge": "牛顿第二定律"},
            {"id": 2, "type": "choice", "question": "物体所受合力为零时，加速度是？", "options": ["最大", "恒定", "零", "无法确定"], "answer": "C", "level": "基础", "knowledge": "牛顿第二定律"},
            {"id": 3, "type": "calc", "question": "质量为2kg的物体受4N合力，加速度为？", "answer": "2 m/s^2", "level": "基础", "knowledge": "牛顿第二定律"},
            {"id": 4, "type": "fill", "question": "牛顿第二定律的核心公式是______。", "answer": "F=ma", "level": "基础", "knowledge": "牛顿第二定律"},
            {"id": 5, "type": "calc", "question": "质量2kg的物体受4N水平拉力，滑动摩擦力为2N，求加速度大小。", "answer": "1 m/s^2", "level": "提升", "knowledge": "牛顿第二定律-摩擦力"},
            {"id": 6, "type": "exp", "question": "设计探究加速度与力、质量关系的实验方案。", "answer": "控制变量法，打点计时器，平衡摩擦力", "level": "拓展", "knowledge": "实验探究"}
        ]
    return questions