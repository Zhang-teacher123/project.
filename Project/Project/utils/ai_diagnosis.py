# utils/ai_diagnosis.py

def generate_student_diagnosis(student):
    """基于学生能力维度生成AI诊断报告"""
    diagnosis = {
        "knowledge_gaps": [],
        "skill_weaknesses": [],
        "error_reasons": []
    }
    
    knowledge = student.get('知识掌握', 60)
    if knowledge < 60:
        diagnosis["knowledge_gaps"].append("牛顿第二定律概念不清（公式F=ma理解不深入）")
        diagnosis["knowledge_gaps"].append("加速度与合力的方向关系模糊")
    elif knowledge < 75:
        diagnosis["knowledge_gaps"].append("牛顿第二定律应用场景不熟练")
    
    logic = student.get('逻辑推理', 60)
    if logic < 55:
        diagnosis["skill_weaknesses"].append("逻辑推理能力弱，物理模型构建困难")
        diagnosis["error_reasons"].append("方法错误：不会分析受力情况")
    elif logic < 70:
        diagnosis["skill_weaknesses"].append("模型构建不完整，容易遗漏关键条件")
    
    careful = student.get('审题习惯', 60)
    if careful < 60:
        diagnosis["error_reasons"].append("粗心：忽略单位换算或受力分析遗漏")
    
    experiment = student.get('实验探究', 60)
    if experiment < 55:
        diagnosis["skill_weaknesses"].append("实验探究能力不足，不会设计对照实验")
        diagnosis["knowledge_gaps"].append("平衡摩擦力的原理不理解")
    
    participation = student.get('学习参与', 60)
    if participation < 50:
        diagnosis["error_reasons"].append("学习主动性差，作业完成质量不稳定")
    
    if not any(diagnosis.values()):
        diagnosis["knowledge_gaps"].append("整体基础尚可，建议加强综合应用题训练")
    
    return diagnosis


def get_personalized_homework(student, questions_db):
    """
    返回全部题库（按基础、提升、拓展分层）
    不做任何数量限制，显示所有题目
    """
    # 按层级分类
    basic_questions = [q for q in questions_db if q.get('level') == '基础']
    improve_questions = [q for q in questions_db if q.get('level') == '提升']
    expand_questions = [q for q in questions_db if q.get('level') == '拓展']
    
    # 如果没有分级信息，按位置动态分级（前1/3基础，中间1/3提升，后1/3拓展）
    if not basic_questions and not improve_questions and not expand_questions:
        total = len(questions_db)
        if total > 0:
            basic_questions = questions_db[:total//3] if total//3 > 0 else questions_db[:2]
            improve_questions = questions_db[total//3:2*total//3] if total//3 > 0 else questions_db[2:4]
            expand_questions = questions_db[2*total//3:] if 2*total//3 < total else []
    
    homework = {
        "basic": basic_questions,
        "improve": improve_questions,
        "expand": expand_questions
    }
    
    # 调试输出
    print(f"[DEBUG] 基础题: {len(basic_questions)}道, 提升题: {len(improve_questions)}道, 拓展题: {len(expand_questions)}道")
    print(f"[DEBUG] 总计: {len(basic_questions) + len(improve_questions) + len(expand_questions)}道题")
    
    return homework