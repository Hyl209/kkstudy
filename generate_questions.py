"""从Word内容生成中医助理技能题库"""

import json
import random

# 读取Word内容
with open('word_content.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

paragraphs = data['paragraphs']

# ========== 第一步：提取病证和证型 ==========

# 存储病证数据
diseases = []
current_disease = None

# 分类关键词
category_keywords = {
    "外科": ["乳癖", "湿疮", "痔", "肠痈", "疖", "痈", "乳核", "肉瘿", "气瘿"],
    "妇科": ["崩漏", "痛经", "绝经", "带下", "胎漏", "胎动不安", "不孕", "月经", "闭经", "产后"],
    "儿科": ["肺炎喘嗽", "小儿泄泻", "积滞", "鹅口疮", "水痘", "手足口病", "麻疹", "痄腮", "惊风"]
}

# 第一遍：提取病证名称
for p in paragraphs:
    text = p['text'].strip()
    if not text:
        continue

    # 检测病证名称：XX.病名：描述
    if len(text) > 3 and text[:2].isdigit() and '.' in text[:4] and '：' in text and '————' not in text:
        parts = text.split('：', 1)
        name_part = parts[0]
        desc = parts[1] if len(parts) > 1 else ""

        if '.' in name_part:
            name = name_part.split('.', 1)[1].strip()
            if '(' in name:
                name = name.split('(')[0].strip()
            if '（' in name:
                name = name.split('（')[0].strip()

            # 确定分类
            category = "内科"
            for cat, keywords in category_keywords.items():
                if any(kw in name for kw in keywords):
                    category = cat
                    break

            diseases.append({
                'name': name,
                'desc': desc,
                'category': category,
                'syndromes': []
            })

# 第二遍：提取证型（按节组织）
current_section = None
disease_map = {d['name']: d for d in diseases}

for p in paragraphs:
    text = p['text'].strip()
    if not text:
        continue

    # 检测节标题：第X节病名
    if text.startswith('第') and '节' in text and len(text) < 30:
        # 提取病名
        if '节' in text:
            section_name = text.split('节', 1)[1].strip()
            # 去掉括号内容
            if '(' in section_name:
                section_name = section_name.split('(')[0].strip()
            if '（' in section_name:
                section_name = section_name.split('（')[0].strip()
            current_section = section_name
            print("节:", current_section)

    # 检测证型：X.证型名：治法————方剂
    elif current_section and text and text[0].isdigit() and '：' in text and '————' in text:
        parts = text.split('：', 1)
        if len(parts) == 2:
            syndrome_name = parts[0]
            if '.' in syndrome_name:
                syndrome_name = syndrome_name.split('.', 1)[1].strip()

            treatment_parts = parts[1].split('————')
            if len(treatment_parts) >= 2:
                treatment = treatment_parts[0].strip()
                formula = treatment_parts[1].strip()
                if '(' in formula:
                    formula = formula.split('(')[0].strip()
                if '（' in formula:
                    formula = formula.split('（')[0].strip()
                if '或' in formula:
                    formula = formula.split('或')[0].strip()

                # 查找对应的病证
                if current_section in disease_map:
                    disease_map[current_section]['syndromes'].append({
                        'name': syndrome_name,
                        'treatment': treatment,
                        'formula': formula
                    })
                    print("  证型:", syndrome_name, "->", formula)

print("\n提取了 {} 个病证".format(len(diseases)))
for d in diseases[:10]:
    print("  {} ({}): {}个证型".format(d['name'], d['category'], len(d['syndromes'])))

# ========== 第二步：生成题库 ==========

questions = []
question_id = 1

def add_question(q_type, content, options, answer, explanation, chapter, tags):
    global question_id
    questions.append({
        'id': question_id,
        'type': q_type,
        'chapter_id': chapter,
        'content': content,
        'options': options,
        'answer': answer,
        'explanation': explanation,
        'difficulty': random.randint(1, 4),
        'tags': tags,
        'created_at': '2026-06-05T00:00:00Z'
    })
    question_id += 1

chapter_map = {"内科": 1, "外科": 2, "妇科": 3, "儿科": 4}

for disease in diseases:
    name = disease['name']
    desc = disease['desc']
    category = disease['category']
    syndromes = disease['syndromes']
    chapter_id = chapter_map.get(category, 1)

    if not syndromes:
        continue

    # 题型1：辨病
    other_diseases = [d['name'] for d in diseases if d['name'] != name]
    if len(other_diseases) >= 3:
        wrong_names = random.sample(other_diseases, 3)
        all_options = [name] + wrong_names
        random.shuffle(all_options)
        options = ["{}. {}".format(chr(65+i), opt) for i, opt in enumerate(all_options)]
        correct_letter = chr(65 + all_options.index(name))
        add_question(
            'single',
            "患者出现" + desc + "，应诊断为：",
            options,
            correct_letter,
            "根据症状描述，符合" + name + "的诊断要点。",
            chapter_id,
            [category, "辨病"]
        )

    # 题型2：证型对应方剂
    for syn in syndromes[:3]:
        other_formulas = [s['formula'] for d in diseases for s in d['syndromes'] if s['formula'] != syn['formula']]
        if len(other_formulas) >= 3:
            wrong_options = random.sample(other_formulas, 3)
            all_options = [syn['formula']] + wrong_options
            random.shuffle(all_options)
            options = ["{}. {}".format(chr(65+i), opt) for i, opt in enumerate(all_options)]
            correct_letter = chr(65 + all_options.index(syn['formula']))
            add_question(
                'single',
                name + "——" + syn['name'] + "的治疗方剂是：",
                options,
                correct_letter,
                name + "的" + syn['name'] + "，治法为" + syn['treatment'] + "，代表方剂为" + syn['formula'] + "。",
                chapter_id,
                [category, "选方"]
            )

        # 题型3：填空题
        add_question(
            'blank',
            name + "——" + syn['name'] + "的治法是______。",
            None,
            syn['treatment'],
            name + "的" + syn['name'] + "，治法为" + syn['treatment'] + "。",
            chapter_id,
            [category, "治法"]
        )

    # 题型4：多选题
    if len(syndromes) >= 4:
        correct_names = [s['name'] for s in syndromes[:4]]
        other_names = [s['name'] for d in diseases for s in d['syndromes'] if s['name'] not in correct_names]
        if len(other_names) >= 2:
            wrong_names = random.sample(other_names, 2)
            all_options = correct_names + wrong_names
            random.shuffle(all_options)

            options = ["{}. {}".format(chr(65+i), opt) for i, opt in enumerate(all_options)]
            correct_letters = [chr(65 + all_options.index(n)) for n in correct_names]

            add_question(
                'multiple',
                name + "的常见证型包括：",
                options,
                sorted(correct_letters),
                name + "的证型包括：" + "、".join(correct_names) + "。",
                chapter_id,
                [category, "证型"]
            )

    # 题型5：判断题
    if syndromes:
        syn = random.choice(syndromes)
        add_question(
            'boolean',
            name + "的" + syn['name'] + "的治疗方剂是" + syn['formula'] + "。",
            ["正确", "错误"],
            "正确",
            "正确。" + name + "的" + syn['name'] + "确实使用" + syn['formula'] + "治疗。",
            chapter_id,
            [category, "判断"]
        )

        wrong_formula = random.choice([s['formula'] for d in diseases for s in d['syndromes'] if s['formula'] != syn['formula']])
        add_question(
            'boolean',
            name + "的" + syn['name'] + "的治疗方剂是" + wrong_formula + "。",
            ["正确", "错误"],
            "错误",
            "错误。" + name + "的" + syn['name'] + "的治疗方剂是" + syn['formula'] + "，而非" + wrong_formula + "。",
            chapter_id,
            [category, "判断"]
        )

# 题型6：给出方剂，问治疗什么病证
for disease in diseases:
    name = disease['name']
    category = disease['category']
    chapter_id = chapter_map.get(category, 1)

    for syn in disease['syndromes'][:2]:
        other_names = [d['name'] for d in diseases if d['name'] != name]
        if len(other_names) >= 3:
            wrong_names = random.sample(other_names, 3)
            all_options = [name] + wrong_names
            random.shuffle(all_options)
            options = ["{}. {}".format(chr(65+i), opt) for i, opt in enumerate(all_options)]
            correct_letter = chr(65 + all_options.index(name))
            add_question(
                'single',
                "方剂「" + syn['formula'] + "」主要用于治疗：",
                options,
                correct_letter,
                syn['formula'] + "是治疗" + name + "（" + syn['name'] + "）的代表方剂。",
                chapter_id,
                [category, "方剂"]
            )

# 题型7：给出治法，问用什么方剂
for disease in diseases:
    name = disease['name']
    category = disease['category']
    chapter_id = chapter_map.get(category, 1)

    for syn in disease['syndromes'][:2]:
        other_formulas = [s['formula'] for d in diseases for s in d['syndromes'] if s['formula'] != syn['formula']]
        if len(other_formulas) >= 3:
            wrong_options = random.sample(other_formulas, 3)
            all_options = [syn['formula']] + wrong_options
            random.shuffle(all_options)
            options = ["{}. {}".format(chr(65+i), opt) for i, opt in enumerate(all_options)]
            correct_letter = chr(65 + all_options.index(syn['formula']))
            add_question(
                'single',
                name + "——" + syn['name'] + "，治法为「" + syn['treatment'] + "」，应选方剂：",
                options,
                correct_letter,
                name + "的" + syn['name'] + "，治法为" + syn['treatment'] + "，代表方剂为" + syn['formula'] + "。",
                chapter_id,
                [category, "治法选方"]
            )

# 题型8：给出病证和方剂，问证型
for disease in diseases:
    name = disease['name']
    category = disease['category']
    chapter_id = chapter_map.get(category, 1)
    syndromes = disease['syndromes']

    if len(syndromes) >= 3:
        for syn in syndromes[:2]:
            other_names = [s['name'] for s in syndromes if s['name'] != syn['name']]
            if len(other_names) >= 2:
                wrong_names = random.sample(other_names, 2)
                all_options = [syn['name']] + wrong_names
                random.shuffle(all_options)
                options = ["{}. {}".format(chr(65+i), opt) for i, opt in enumerate(all_options)]
                correct_letter = chr(65 + all_options.index(syn['name']))
                add_question(
                    'single',
                    name + "患者，使用" + syn['formula'] + "治疗，其证型是：",
                    options,
                    correct_letter,
                    syn['formula'] + "是治疗" + name + "——" + syn['name'] + "的方剂。",
                    chapter_id,
                    [category, "辨证"]
                )

# 简答题
for disease in diseases[:15]:
    name = disease['name']
    syndromes = disease['syndromes']
    if len(syndromes) >= 3:
        syndrome_lines = []
        for i, s in enumerate(syndromes):
            syndrome_lines.append("{}. {}：{}——{}".format(i+1, s['name'], s['treatment'], s['formula']))
        syndrome_list = "\n".join(syndrome_lines)
        add_question(
            'essay',
            "简述" + name + "的辨证论治。",
            None,
            name + "的辨证论治：\n" + syndrome_list,
            "需要掌握" + name + "的所有证型及其治法方剂。",
            chapter_map.get(disease['category'], 1),
            [disease['category'], "简答"]
        )

# ========== 第三步：保存题库 ==========

chapters = [
    {"id": 1, "name": "第一站 内科病证", "parent_id": None, "sort_order": 1, "description": "内科常见病证的辨证论治"},
    {"id": 2, "name": "第一站 外科病证", "parent_id": None, "sort_order": 2, "description": "外科常见病证的辨证论治"},
    {"id": 3, "name": "第一站 妇科病证", "parent_id": None, "sort_order": 3, "description": "妇科常见病证的辨证论治"},
    {"id": 4, "name": "第一站 儿科病证", "parent_id": None, "sort_order": 4, "description": "儿科常见病证的辨证论治"},
    {"id": 5, "name": "第二站 中医操作", "parent_id": None, "sort_order": 5, "description": "中医操作技能"},
    {"id": 6, "name": "第三站 西医操作", "parent_id": None, "sort_order": 6, "description": "西医操作技能"}
]

output = {
    "total": len(questions),
    "questions": questions,
    "chapters": chapters
}

with open('data/questions.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("\n生成题库完成！")
print("  总题数: {}".format(len(questions)))
print("  单选题: {}".format(len([q for q in questions if q['type'] == 'single'])))
print("  多选题: {}".format(len([q for q in questions if q['type'] == 'multiple'])))
print("  判断题: {}".format(len([q for q in questions if q['type'] == 'boolean'])))
print("  填空题: {}".format(len([q for q in questions if q['type'] == 'blank'])))
print("  简答题: {}".format(len([q for q in questions if q['type'] == 'essay'])))
print("\n已保存到 data/questions.json")
