// static/js/main.js
let radarChart = null, lineChart = null, parentRadarChart = null;

// 通用API请求
async function fetchAPI(endpoint, data = null) {
    const options = { method: data ? 'POST' : 'GET', headers: { 'Content-Type': 'application/json' } };
    if (data) options.body = JSON.stringify(data);
    const res = await fetch(endpoint, options);
    return res.json();
}

// 页面路由与角色切换
document.addEventListener('DOMContentLoaded', () => {
    const path = window.location.pathname;
    if (path === '/' || path === '/student') loadStudentData();
    else if (path === '/teacher') loadTeacherData();
    else if (path === '/parent') loadParentData();
    else if (path === '/admin') loadAdminData();

    // 角色切换按钮事件
    document.querySelectorAll('.role-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const role = btn.getAttribute('data-role');
            window.location.href = `/${role}`;
        });
    });
});

// ========== 学生端 ==========
async function loadStudentData() {
    const stuData = await fetchAPI('/api/student/s1001');
    const homework = await fetchAPI('/api/homework/s1001');
    const diagnosis = await fetchAPI('/api/diagnosis/s1001');
    
    document.getElementById('studentName').innerText = stuData.name;
    
    // 诊断内容
    document.getElementById('diagnosisContent').innerHTML = `
        <div class="space-y-2">
            <p><span class="font-semibold">📖 知识漏洞:</span> ${diagnosis.knowledge_gaps.map(g => g.point).join(', ')}</p>
            <p><span class="font-semibold">⚡ 能力短板:</span> ${diagnosis.ability_shortcomings.join('; ')}</p>
            <p><span class="font-semibold">⚠️ 易错归因:</span> ${diagnosis.error_causes.map(e => `${e.cause} ${e.ratio}%`).join(' · ')}</p>
            <div class="bg-blue-50 p-2 rounded-lg mt-2">
                <span class="font-semibold">🧠 知识图谱 (掌握度):</span><br>
                ${Object.entries(stuData.knowledge_graph).map(([k, v]) => `${k}: ${Math.round(v*100)}%`).join(' · ')}
            </div>
        </div>
    `;
    
    // 分层作业
    document.getElementById('homeworkContent').innerHTML = `
        <div class="bg-gray-50 p-3 rounded-lg">
            <p class="font-bold text-blue-700">${homework.level}</p>
            <ul class="list-disc ml-5 mt-1">${homework.items.map(i => `<li>${i.title} (${i.type})</li>`).join('')}</ul>
            <p class="text-gray-600 text-sm mt-2">💡 建议: ${homework.advice}</p>
        </div>
    `;
    
    // 雷达图
    const radarCtx = document.getElementById('radarCanvas').getContext('2d');
    if (radarChart) radarChart.destroy();
    radarChart = new Chart(radarCtx, {
        type: 'radar',
        data: {
            labels: Object.keys(stuData.dimensions),
            datasets: [{
                label: '核心素养',
                data: Object.values(stuData.dimensions),
                backgroundColor: 'rgba(59,130,246,0.2)',
                borderColor: '#3b82f6',
                borderWidth: 2,
                pointBackgroundColor: '#1e3a8a'
            }]
        },
        options: { responsive: true, maintainAspectRatio: true }
    });
    
    // 趋势折线图
    const trendCtx = document.getElementById('trendCanvas').getContext('2d');
    if (lineChart) lineChart.destroy();
    lineChart = new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: stuData.trend_labels,
            datasets: [{ label: '成绩趋势', data: stuData.score_trend, borderColor: '#f97316', backgroundColor: 'rgba(249,115,22,0.1)', fill: true, tension: 0.3 }]
        }
    });
    
    // Excel上传
    document.getElementById('excelInput').addEventListener('change', async (e) => {
        if (e.target.files.length === 0) return;
        const formData = new FormData();
        formData.append('file', e.target.files[0]);
        const res = await fetch('/api/upload_excel', { method: 'POST', body: formData });
        const result = await res.json();
        alert(result.message);
        if (result.data) location.reload();
    });
}

window.showQuiz = async function() {
    let ans = prompt("模拟答题：输入牛顿第二定律公式以及加速度计算结果（简答）");
    if (ans) {
        const res = await fetchAPI('/api/auto_grade', { answers: { q1: ans } });
        alert(`🤖 AI批改得分: ${res.score}/${res.max_score}\n反馈: ${res.feedback.join(', ')}`);
    }
};

window.askAI = async function() {
    const q = document.getElementById('askInput').value;
    if (!q) return;
    const res = await fetchAPI('/api/ai_answer', { question: q });
    const answerBox = document.getElementById('answerBox');
    answerBox.innerHTML = `<i class="fas fa-robot text-indigo-500"></i> ${res.answer}`;
    answerBox.classList.remove('hidden');
};

// ========== 教师端 ==========
async function loadTeacherData() {
    const classData = await fetchAPI('/api/class_overview');
    const report = await fetchAPI('/api/class_report');
    document.getElementById('classOverview').innerHTML = `
        <p>👥 班级人数: ${classData.total_students}</p>
        <p>📉 全班薄弱知识点: ${classData.global_weak.join(', ')}</p>
        <p>📊 学科掌握度: 牛顿第二定律 ${(classData.subject_accuracy['牛顿第二定律']*100).toFixed(0)}% | 受力分析 ${(classData.subject_accuracy['受力分析']*100).toFixed(0)}% | 实验专题 ${(classData.subject_accuracy['实验专题']*100).toFixed(0)}%</p>
    `;
    document.getElementById('examAnalysis').innerHTML = `
        <p>📈 平均分: ${classData.exam_analysis.avg_score}</p>
        <ul class="mt-2 space-y-1">${report.high_freq_mistakes.map(e => `<li class="bg-red-50 p-2 rounded">❌ ${e.question} (错误率 ${e.error_rate*100}%) 错因: ${e.reason}</li>`).join('')}</ul>
        <p class="mt-3 bg-yellow-50 p-2 rounded">🧑‍🏫 教学建议: ${report.teaching_suggestion}</p>
    `;
}

window.generateHomework = async function() {
    const panel = document.getElementById('homeworkPanel');
    panel.innerHTML = `<p>✅ 分层练习已推送: 基础层(牛顿定律公式题) · 提升层(连接体) · 拓展层(实验设计)</p><p class="text-sm text-gray-500 mt-1">学生端可查看个性化作业</p>`;
    panel.classList.remove('hidden');
};

window.generateReport = async function() {
    const res = await fetchAPI('/api/generate_report');
    document.getElementById('evalResult').innerHTML = `<div class="bg-white border rounded-lg p-3">⭐ ${res.report}</div>`;
};

// ========== 家长端 ==========
async function loadParentData() {
    const stu = await fetchAPI('/api/student/s1001');
    const ctx = document.getElementById('parentRadarCanvas').getContext('2d');
    if (parentRadarChart) parentRadarChart.destroy();
    parentRadarChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: Object.keys(stu.dimensions),
            datasets: [{ label: '当前素养', data: Object.values(stu.dimensions), backgroundColor: 'rgba(6,182,212,0.2)', borderColor: '#06b6d4' }]
        }
    });
    document.getElementById('weakAlert').innerHTML = `⚠️ 薄弱点提醒: ${stu.weak_points.join(', ')}，建议加强受力分析模型训练。`;
    document.getElementById('suggestion').innerHTML = `🤝 家校共育建议: 每天完成一道牛顿第二定律变式题，周末观看实验微课视频。`;
    document.getElementById('monthTrend').innerHTML = `📆 月报趋势: 成绩从 ${stu.score_trend.join(' → ')}，需关注瞬时加速度理解。`;
}

// ========== 管理员端 ==========
async function loadAdminData() {
    const dash = await fetchAPI('/api/admin_dashboard');
    let html = `<p>📊 年级平均正确率: ${dash.grade_accuracy}%</p>`;
    html += `<p>🔥 高频薄弱知识点: ${dash.weak_rank.join(', ')}</p>`;
    html += `<h4 class="font-bold mt-3">班级对比:</h4><ul class="list-disc ml-5">`;
    dash.class_comparison.forEach(c => {
        html += `<li>${c.class} : 正确率 ${c.accuracy}%</li>`;
    });
    html += `</ul>`;
    document.getElementById('adminDashboard').innerHTML = html;
}

window.exportData = function() {
    alert("📎 导出功能模拟: 将生成包含班级成绩、薄弱点雷达数据的CSV文件。实际开发中可调用后端导出接口。");
};