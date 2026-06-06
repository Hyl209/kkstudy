"""PDF OCR文本提取脚本 - 使用PaddleOCR识别扫描版PDF"""

import json
import logging
import os
import sys
import time
import traceback

# 抑制PaddlePaddle冗余日志 & 兼容性设置
os.environ["GLOG_minloglevel"] = "3"
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
os.environ["FLAGS_enable_pir_api"] = "0"
os.environ["FLAGS_enable_pir_in_executor"] = "0"
os.environ["FLAGS_pir_apply_inplace_pass"] = "0"
logging.disable(logging.WARNING)

import fitz  # PyMuPDF
from paddleocr import PaddleOCR

# ============ 配置 ============
PDF_PATH = r"G:\kkstudy\2025康康笔记中医助理 技能.pdf"
OUTPUT_PATH = r"G:\kkstudy\pdf_text.json"
PROGRESS_PATH = r"G:\kkstudy\pdf_text_progress.json"
SAVE_INTERVAL = 10  # 每10页保存一次
DPI = 200  # 渲染DPI

MODEL_DIR = os.path.expanduser("~/.paddlex/official_models")


def init_ocr():
    """初始化PaddleOCR (PP-OCRv4 mobile)"""
    return PaddleOCR(
        text_detection_model_name="PP-OCRv4_mobile_det",
        text_detection_model_dir=os.path.join(MODEL_DIR, "PP-OCRv4_mobile_det"),
        text_recognition_model_name="PP-OCRv4_mobile_rec",
        text_recognition_model_dir=os.path.join(MODEL_DIR, "PP-OCRv4_mobile_rec"),
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
        enable_mkldnn=False,
    )


def render_page_to_image(page, dpi=DPI):
    """将PDF页面渲染为图片"""
    import numpy as np
    import cv2

    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat)
    img_bytes = pix.tobytes("png")
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    return img


def extract_text_from_image(ocr, img):
    """从图片中提取文本"""
    result = ocr.predict(img)
    if not result:
        return ""
    lines = []
    for item in result:
        # 新版PaddleOCR返回OCRResult对象, 文本在 item.json['res']['rec_texts']
        if hasattr(item, "json"):
            d = item.json
            if isinstance(d, dict) and "res" in d:
                texts = d["res"].get("rec_texts", [])
                lines.extend(texts)
    return "\n".join(lines)


def load_progress():
    """加载已有的进度"""
    if os.path.exists(PROGRESS_PATH):
        with open(PROGRESS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_progress(pages_dict, total_pages):
    """保存进度"""
    data = {"total_pages": total_pages, "pages": pages_dict}
    with open(PROGRESS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def save_final(pages_dict, total_pages):
    """保存最终结果"""
    data = {"total_pages": total_pages, "pages": pages_dict}
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    print(f"PDF文件: {PDF_PATH}")
    print(f"输出文件: {OUTPUT_PATH}")
    print("=" * 50)

    if not os.path.exists(PDF_PATH):
        print(f"错误: PDF文件不存在 - {PDF_PATH}")
        sys.exit(1)

    doc = fitz.open(PDF_PATH)
    total_pages = len(doc)
    print(f"总页数: {total_pages}")

    # 加载已有进度
    progress = load_progress()
    pages_dict = {}
    start_page = 0
    if progress and "pages" in progress:
        pages_dict = progress["pages"]
        start_page = len(pages_dict)
        print(f"检测到已有进度，从第{start_page + 1}页继续")

    # 初始化OCR
    print("初始化PaddleOCR (PP-OCRv4 mobile)...")
    ocr = init_ocr()
    print("OCR引擎就绪")
    print("=" * 50)

    success_count = 0
    error_count = 0
    start_time = time.time()

    for i in range(start_page, total_pages):
        page_num = i + 1
        try:
            page = doc[i]
            img = render_page_to_image(page)
            text = extract_text_from_image(ocr, img)
            pages_dict[str(page_num)] = text
            success_count += 1

            chars = len(text)
            elapsed = time.time() - start_time
            avg = elapsed / max(success_count, 1)
            remaining = avg * (total_pages - page_num)
            print(
                f"[{page_num}/{total_pages}] "
                f"{chars}字符 "
                f"({elapsed:.0f}s已用, 剩余{remaining:.0f}s)"
            )

            if page_num % SAVE_INTERVAL == 0:
                save_progress(pages_dict, total_pages)
                print(f"  -> 进度已保存({page_num}页)")

        except Exception as e:
            error_count += 1
            pages_dict[str(page_num)] = f"[OCR_ERROR] {str(e)}"
            print(f"[{page_num}/{total_pages}] 错误: {e}")
            traceback.print_exc()

    doc.close()
    save_final(pages_dict, total_pages)

    total_time = time.time() - start_time
    total_chars = sum(
        len(v) for v in pages_dict.values() if not v.startswith("[OCR_ERROR]")
    )
    print("=" * 50)
    print("处理完成!")
    print(f"  成功: {success_count}/{total_pages}页")
    print(f"  失败: {error_count}页")
    print(f"  总字符: {total_chars}")
    print(f"  用时: {total_time:.1f}s ({total_time/60:.1f}min)")
    print(f"  文件: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
