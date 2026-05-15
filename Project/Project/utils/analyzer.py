# utils/analyzer.py
def get_class_overview(students):
    """班级整体学情概览"""
    if not students:
        return {}
    n = len(students)
    avg_knowledge = sum(s['知识掌握'] for s in students)/n
    avg_logic = sum(s['逻辑推理'] for s in students)/n
    avg_experiment = sum(s['实验探究'] for s in students)/n
    avg_latest_score = sum(s['成绩3'] for s in students)/n
    
    # 识别班级薄弱知识点（模拟）
    weak_points = []
    if avg_knowledge < 65:
        weak_points.append("牛顿第二定律概念理解 (平均分低)")
    if avg_logic < 60:
        weak_points.append("受力分析与模型构建 (逻辑推理薄弱)")
    if avg_experiment < 60:
        weak_points.append("实验探究方法 (控制变量法不熟练)")
    
    # 分层学生统计
    basic_students = [s for s in students if s['成绩3'] < 60]
    improve_students = [s for s in students if 60 <= s['成绩3'] < 75]
    expand_students = [s for s in students if s['成绩3'] >= 75]
    
    return {
        "avg_knowledge": round(avg_knowledge,1),
        "avg_logic": round(avg_logic,1),
        "avg_experiment": round(avg_experiment,1),
        "avg_score": round(avg_latest_score,1),
        "weak_points": weak_points,
        "levels": {"基础层": len(basic_students), "提升层": len(improve_students), "拓展层": len(expand_students)}
    }

def generate_test_analysis(students, questions_db):
    """AI试卷分析（模拟高频错题和共性薄弱点）"""
    # 基于学生最近成绩和能力模拟分析
    weak_knowledge = {}
    for s in students:
        if s['知识掌握'] < 60:
            weak_knowledge['牛顿第二定律表达式'] = weak_knowledge.get('牛顿第二定律表达式',0)+1
        if s['逻辑推理'] < 60:
            weak_knowledge['受力分析步骤'] = weak_knowledge.get('受力分析步骤',0)+1
        if s['实验探究'] < 60:
            weak_knowledge['平衡摩擦力实验'] = weak_knowledge.get('平衡摩擦力实验',0)+1
    
    # 高频错题（模拟）
    high_freq_errors = [
        {"question": "牛顿第二定律的表达式应用", "error_rate": "68%", "main_reason": "公式记忆不准确"},
        {"question": "加速度与合力方向关系", "error_rate": "55%", "main_reason": "方向判断错误"},
        {"question": "斜面物体加速度计算", "error_rate": "72%", "main_reason": "受力分解不熟练"}
    ]
    
    # 教学建议
    suggestions = [
        "针对牛顿第二定律表达式，建议进行专项公式默写与辨析练习",
        "受力分析薄弱，推荐使用'隔离法'分步骤训练，画受力图",
        "实验题错误率高，建议重做课本探究实验，理解平衡摩擦力的目的"
    ]
    
    return {
        "weak_knowledge": weak_knowledge,
        "high_freq_errors": high_freq_errors,
        "suggestions": suggestions,
        "total_students": len(students)
    }