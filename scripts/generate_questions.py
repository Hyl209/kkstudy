"""
根据OCR提取的文本生成题库
"""
import json
import os
from typing import List, Dict, Any

def load_extracted_text(file_path: str) -> Dict[str, str]:
    """加载OCR提取的文本"""
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return {}

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('pages', {})

def extract_chapters(pages: Dict[str, str]) -> List[Dict[str, Any]]:
    """从文本中提取章节结构"""
    chapters = []
    current_chapter = None
    chapter_id = 1

    for page_num, text in sorted(pages.items(), key=lambda x: int(x[0])):
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检测章节标题
            if '第' in line and '章' in line:
                if current_chapter:
                    chapters.append(current_chapter)
                current_chapter = {
                    'id': chapter_id,
                    'name': line,
                    'sections': [],
                    'content': ''
                }
                chapter_id += 1
            elif '第' in line and '节' in line and current_chapter:
                current_chapter['sections'].append({
                    'name': line,
                    'content': ''
                })
            elif current_chapter:
                current_chapter['content'] += line + '\n'

    if current_chapter:
        chapters.append(current_chapter)

    return chapters

def generate_single_choice(content: str, chapter_id: int) -> Dict[str, Any]:
    """生成单选题示例"""
    return {
        'type': 'single',
        'chapter_id': chapter_id,
        'content': f'关于{content[:20]}...，下列说法正确的是？',
        'options': ['A. 选项一', 'B. 选项二', 'C. 选项三', 'D. 选项四'],
        'answer': 'A',
        'explanation': '根据原文内容...',
        'difficulty': 2,
        'tags': ['自动生成']
    }

def generate_questions_from_text(pages: Dict[str, str]) -> List[Dict[str, Any]]:
    """从文本生成题目"""
    questions = []
    question_id = 1
    chapters = extract_chapters(pages)

    for chapter in chapters:
        # 为每个章节生成一些示例题目
        content = chapter['content']

        # 生成单选题
        for i in range(5):
            q = generate_single_choice(content, chapter['id'])
            q['id'] = question_id
            questions.append(q)
            question_id += 1

        # 生成多选题
        for i in range(3):
            q = {
                'id': question_id,
                'type': 'multiple',
                'chapter_id': chapter['id'],
                'content': f'关于{chapter["name"]}的内容，下列哪些说法正确？',
                'options': ['A. 选项一', 'B. 选项二', 'C. 选项三', 'D. 选项四'],
                'answer': ['A', 'B'],
                'explanation': '根据原文内容...',
                'difficulty': 3,
                'tags': ['自动生成']
            }
            questions.append(q)
            question_id += 1

        # 生成判断题
        for i in range(3):
            q = {
                'id': question_id,
                'type': 'boolean',
                'chapter_id': chapter['id'],
                'content': f'{chapter["name"]}中提到的内容是否正确？',
                'options': ['正确', '错误'],
                'answer': '正确',
                'explanation': '根据原文内容...',
                'difficulty': 1,
                'tags': ['自动生成']
            }
            questions.append(q)
            question_id += 1

    return questions

def save_questions(questions: List[Dict[str, Any]], output_path: str):
    """保存题目到JSON文件"""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'total': len(questions),
            'questions': questions,
            'chapters': extract_chapters(load_extracted_text('G:/kkstudy/pdf_text.json'))
        }, f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(questions)} 道题目到 {output_path}")

def main():
    # 加载OCR提取的文本
    text_file = 'G:/kkstudy/pdf_text.json'
    pages = load_extracted_text(text_file)

    if not pages:
        print("未找到提取的文本，请先运行OCR提取脚本")
        return

    print(f"已加载 {len(pages)} 页文本")

    # 生成题目
    questions = generate_questions_from_text(pages)
    print(f"生成了 {len(questions)} 道题目")

    # 保存题目
    output_file = 'G:/kkstudy/data/questions.json'
    save_questions(questions, output_file)

    # 保存章节信息
    chapters = extract_chapters(pages)
    chapters_file = 'G:/kkstudy/data/chapters.json'
    with open(chapters_file, 'w', encoding='utf-8') as f:
        json.dump({'chapters': chapters}, f, ensure_ascii=False, indent=2)
    print(f"已保存 {len(chapters)} 个章节到 {chapters_file}")

if __name__ == '__main__':
    main()
