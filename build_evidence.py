"""Rebuild reviewed paragraph mappings from original notes; no inferred teacher names."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
notes = {}
for line in (ROOT / 'data/xhs/jsonl/search_contents_2026-12-21.jsonl').read_text(encoding='utf-8').splitlines():
    n = json.loads(line)
    notes.setdefault(n['note_id'], n)

# Reviewed mapping: source, exact section start/end, course, teacher, type,
# self-reported score, assessment summary, tags, explicit workload label.
groups = [
    ('683dc272000000001101ce9f', '待确认', [
        ('1.   公共政策', '2.   资产', '公共政策分析', '王明璐', 97, '3次个人作业、1次小组pre、期末论文', ['论文', '展示'], '较多'),
        ('2.   资产', '3.   行为', '资产评估学', '杜艳', 96, '3次小组报告、期末评估报告和pre', ['报告', '展示'], '较多'),
        ('3.   行为', '4.   网络', '行为金融学', '金祖本', 95, '学术论文pre、期末论文计划', ['论文', '展示'], '未明确'),
        ('4.   网络', '5.   数字', '网络信息检索', '王征', 94, '无平时作业、期末检查笔记', ['报告'], '较少'),
        ('5.   数字', '后续见图', '数字经济', '王璐', 94, '一次pre、电子实验、期末开卷', ['展示', '实践', '开卷'], '较少'),
    ]),
    ('688c7205000000002303ac83', '公选课', [
        ('[一R]', '[二R]', '资产配置与风险管理', '王鹏', 98, '线上课程与题目、期末论文', ['论文'], '未明确'),
        ('[二R]', '[三R]', '计算社会学', '卢冲', 96, '论文读书笔记、小组实验设计', ['报告'], '未明确'),
        ('[三R]', '[四R]', '本科学术论文研究与写作', '秦路', 95, '3次作业、期末实证论文框架设计', ['论文'], '未明确'),
        ('[四R]', '[五R]', '相声表演艺术', '田海龙', 95, '每节课简短心得、期末双人表演', ['实践'], '未明确'),
        ('[五R]', '[六R]', '威士忌经济学', '李丁', 92, '3次作业、期末小组汇报', ['展示'], '未明确'),
        ('[六R]', '这些课程', '消费者决策的经济学分析', '叶胥/江舟', 89, '小组汇报、期末论文', ['展示', '论文'], '未明确'),
        ('[七R]', '#西南', '红楼梦的空间艺术', '', 95, '纯线上；具体考核未明确', [], '未明确'),
    ]),
    ('676d12cc000000000800d1d3', '公选课', [
        ('刘婵老师的数字', '谭亚莉老师', '数字社会学', '刘婵', 95, '期末pre或论文、不定期点名', ['展示', '论文'], '未明确'),
        ('谭亚莉老师', '王梦潇老师', '经济伦理学', '谭亚莉', 95, '签到、小组论文与展示', ['论文', '展示'], '未明确'),
        ('王梦潇老师', '王征老师', '卫生系统与医疗改革', '王梦潇', 93, '中期小组展示、期末论文、课堂互动', ['展示', '论文'], '未明确'),
        ('王征老师', '王翔宇老师', '网络信息检索', '王征', 92, '平时笔记、期末文献综述', ['报告'], '未明确'),
        ('王翔宇老师', '#西财', '近现代国际关系史', '王翔宇', 90, '无小组作业、期末论文', ['论文'], '较少'),
    ]),
    ('66f2f1ef000000001902ec21', '待确认', [
        ('1.申宇', '2.魏', '本科学术论文研究与写作', '申宇', None, '期中论文汇报、期末论文', ['论文', '展示'], '未明确'),
        ('2.魏', '3.盛', '公司金融（双语）', '魏嘉莹', None, '两次测试、期末小组估值报告与汇报', ['报告', '展示'], '未明确'),
        ('3.盛', '4.刘', '微观经济学（双语）', '盛大林', None, '期中、期末考试', [], '未明确'),
        ('4.刘', '5.贾', '大学英语写作', '刘洋', None, '每节作文练习、两次单词测验、期末写作', ['实践'], '未明确'),
        ('5.贾', '6.杨', '法律经典案例解析', '贾子欢', None, '未明确', [], '未明确'),
        ('6.杨', '7.叶', '非寿险精算', '杨亮', None, '两次R作业、期末电脑操作开卷考', ['开卷', '实践'], '未明确'),
        ('7.叶', '8.聂', '消费者决策的经济学分析', '叶胥/江舟', None, '期末盲盒设计汇报、论文', ['展示', '论文'], '未明确'),
        ('8.聂', '9.各', '运动健康和康复技术', '聂开迪', None, '期末手写心得', ['报告'], '未明确'),
    ]),
    ('68b888ee000000001d038f99', '公选课', [
        ('1️⃣素质', '2️⃣韩语', '素质拓展', '', 94, '无平时作业、期末感想、需要出勤', ['报告'], '较少'),
        ('2️⃣韩语', '3️⃣ 烹饪', '韩语', '', 98, '无作业、期末小作文', ['论文'], '较少'),
        ('3️⃣ 烹饪', '以上是我', '烹饪技能实训', '', 95, '签到、课堂做菜评分、期末做菜与感想', ['实践', '报告'], '未明确'),
    ]),
]

rows = []
for note_id, kind, mappings in groups:
    n = notes[note_id]
    for start, end, course, teacher, score, assessment, tags, workload in mappings:
        begin = n['desc'].index(start)
        stop = n['desc'].index(end, begin + len(start))
        excerpt = n['desc'][begin:stop].strip()
        timestamp = int(n.get('time') or 0)
        if timestamp > 10**11:
            timestamp /= 1000
        rows.append(dict(course=course, teacher=teacher, course_type=kind,
                         reported_score=score, assessment=assessment, assessment_tags=tags,
                         workload=workload, excerpt=excerpt, source_id=note_id,
                         source_title=n['title'], source_url=f'https://www.xiaohongshu.com/explore/{note_id}',
                         source_date=datetime.fromtimestamp(timestamp, timezone.utc).strftime('%Y-%m-%d'),
                         platform='小红书', review_status='原文段落已核对',
                         caution='个人历史体验；课程类别、当前开课、考核与成绩核算范围需以教务及学院信息核实。' +
                         ('老师姓名未明确，不推断为同名课程的其他老师。' if not teacher else '') +
                         ('原文说明分数可能有较大差异。' if teacher == '刘洋' else '')))
out = ROOT / 'data/course_evidence.jsonl'
out.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
print(f'Built {len(rows)} source-grounded records')
