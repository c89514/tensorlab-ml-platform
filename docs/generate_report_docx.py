from pathlib import Path
import docx
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

DOCS_DIR = Path(__file__).resolve().parent
ROOT_DIR = DOCS_DIR.parent
FIG_DIR = DOCS_DIR / "figures"
OUT_DOCX = DOCS_DIR / "Bao_Cao_Nen_Tang_Hoc_Truc_Tuyen_Hoc_May.docx"


def _set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_page_border(section):
    sectPr = section._sectPr
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        '<w:top w:val="double" w:sz="8" w:space="24" w:color="1E3A8A"/>'
        '<w:bottom w:val="double" w:sz="8" w:space="24" w:color="1E3A8A"/>'
        '<w:left w:val="double" w:sz="8" w:space="24" w:color="1E3A8A"/>'
        '<w:right w:val="double" w:sz="8" w:space="24" w:color="1E3A8A"/>'
        "</w:pgBorders>"
    )
    sectPr.append(pgBorders)


def _add_p(doc: Document, text: str = "", bold=False, italic=False, size=13,
           color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, space_before=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(*color)
    return p


def _add_bullet(doc: Document, lead: str, body: str):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(4)
    if lead:
        r1 = p.add_run(lead)
        r1.bold = True
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(13)
        r1.font.color.rgb = RGBColor(15, 23, 42)
    r2 = p.add_run(body)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(13)
    r2.font.color.rgb = RGBColor(15, 23, 42)
    return p


def _add_chapter(doc: Document, title: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(30, 58, 138)
    return p


def _add_h2(doc: Document, title: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.color.rgb = RGBColor(15, 23, 42)
    return p


def _add_table(doc: Document, headers: list[str], rows: list[list[str]]):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header row
    hdr_cells = table.rows[0].cells
    for idx, text in enumerate(headers):
        _set_cell_shading(hdr_cells[idx], "1E3A8A")
        _set_cell_margins(hdr_cells[idx])
        p = hdr_cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row_data in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            _set_cell_shading(cells[c_idx], bg)
            _set_cell_margins(cells[c_idx])
            p = cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)
            r.font.color.rgb = RGBColor(15, 23, 42)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def _add_code_block(doc: Document, caption: str, code_text: str):
    _add_p(doc, caption, bold=True, italic=True, size=11.5, color=(30, 58, 138), space_before=6, space_after=3)
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    _set_cell_shading(cell, "F1F5F9")
    _set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(code_text.rstrip())
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def _add_figure(doc: Document, filename: str, caption: str):
    img_path = FIG_DIR / filename
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(5.8))
    _add_p(doc, caption, italic=True, size=11.5, color=(71, 85, 105),
           align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)


def _read_lines(rel_path: str, start: int, end: int) -> str:
    lines = (ROOT_DIR / rel_path).read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[start - 1:end])


def build_report():
    doc = Document()

    # Base A4 section with Vietnamese standard margins
    sec0 = doc.sections[0]
    sec0.page_width = Cm(21.0)
    sec0.page_height = Cm(29.7)
    sec0.left_margin = Cm(3.0)
    sec0.right_margin = Cm(2.0)
    sec0.top_margin = Cm(2.5)
    sec0.bottom_margin = Cm(2.5)
    _set_page_border(sec0)

    # ---------- COVER PAGE ----------
    _add_p(doc, "[TÊN TRƯỜNG ĐẠI HỌC]", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    _add_p(doc, "[KHOA / VIỆN CÔNG NGHỆ THÔNG TIN]", bold=True, size=13.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=48)

    _add_p(doc, "BÁO CÁO ĐỀ TÀI / ĐỒ ÁN MÔN HỌC", bold=True, size=20, color=(30, 58, 138),
           align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14)
    _add_p(doc, "XÂY DỰNG NỀN TẢNG HỌC TRỰC TUYẾN\nHỖ TRỢ ĐÀO TẠO HỌC MÁY (TENSORLAB)",
           bold=True, size=17, color=(15, 23, 42), align=WD_ALIGN_PARAGRAPH.CENTER, space_after=56)

    cover_info = [
        ("Sinh viên thực hiện:", "[Họ và tên sinh viên]"),
        ("Mã số sinh viên:", "[MSSV]"),
        ("Lớp / Ngành:", "[Khoa học Dữ liệu / Trí tuệ Nhân tạo]"),
        ("Giảng viên hướng dẫn:", "[Học hàm, học vị, Họ và tên GVHD]"),
        ("Hệ thống triển khai:", "TensorLab (React 19 + TypeScript + FastAPI + Python ML Sandbox)"),
    ]
    tbl = doc.add_table(rows=len(cover_info), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(cover_info):
        c0, c1 = tbl.rows[i].cells[0], tbl.rows[i].cells[1]
        c0.width = Cm(5.5)
        c1.width = Cm(9.5)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(4)
        r0 = p0.add_run(k)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(4)
        r1 = p1.add_run(v)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(13)

    _add_p(doc, "", space_after=72)
    _add_p(doc, "NĂM 2026", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)

    # New section without cover border for body pages
    sec1 = doc.add_section()
    sec1.page_width = Cm(21.0)
    sec1.page_height = Cm(29.7)
    sec1.left_margin = Cm(3.0)
    sec1.right_margin = Cm(2.0)
    sec1.top_margin = Cm(2.5)
    sec1.bottom_margin = Cm(2.5)

    # ---------- TOC & LIST OF FIGURES/TABLES ----------
    _add_chapter(doc, "MỤC LỤC")
    toc_lines = [
        "TÓM TẮT ĐỀ TÀI",
        "CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI VÀ KHẢO SÁT HIỆN TRẠNG",
        "   1.1. Đặt vấn đề và bối cảnh thực tế",
        "   1.2. Mục tiêu và phạm vi đề tài",
        "   1.3. Khảo sát và so sánh với nền tảng TensorTonic",
        "CHƯƠNG 2. PHÂN TÍCH YÊU CẦU VÀ THIẾT KẾ HỆ THỐNG",
        "   2.1. Phân tích yêu cầu chức năng và phi chức năng",
        "   2.2. Thiết kế kiến trúc tổng thể 3 tầng",
        "   2.3. Thiết kế Cơ sở dữ liệu (9 bảng quan hệ)",
        "   2.4. Thiết kế hệ thống REST API",
        "   2.5. Thiết kế Python ML Sandbox 2 lớp và chấm bài tự động",
        "   2.6. Thiết kế động cơ Đề xuất thích ứng 8 miền năng lực",
        "CHƯƠNG 3. CÀI ĐẶT VÀ TRIỂN KHAI HỆ THỐNG",
        "   3.1. Cấu trúc mã nguồn và công nghệ sử dụng",
        "   3.2. Kho nội dung đào tạo: 6 khóa học, 5 bộ dữ liệu CSV và 26 bài tập ML",
        "   3.3. Mã nguồn cốt lõi của hệ thống",
        "   3.4. Thiết kế giao diện Archival Paper & Ink và 8 Agent Skills",
        "CHƯƠNG 4. KIỂM THỬ, ĐÁNH GIÁ VÀ HƯỚNG PHÁT TRIỂN",
        "   4.1. Kết quả kiểm thử tự động Backend (pytest)",
        "   4.2. Kiểm thử đóng gói Frontend và vận hành thực tế",
        "   4.3. Đánh giá tổng kết và hướng phát triển",
        "TÀI LIỆU THAM KHẢO",
    ]
    for line in toc_lines:
        _add_p(doc, line, bold=line.startswith("CHƯƠNG") or line.startswith("TÓM") or line.startswith("TÀI"),
               size=12.5, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=3)

    _add_h2(doc, "DANH MỤC HÌNH VẼ VÀ BẢNG BIỂU")
    _add_p(doc, "Hình 2.1: Kiến trúc tổng thể 3 tầng của nền tảng TensorLab", size=12, space_after=2)
    _add_p(doc, "Hình 2.2: Sơ đồ thực thể liên kết (ERD) 9 bảng cơ sở dữ liệu", size=12, space_after=2)
    _add_p(doc, "Hình 2.3: Luồng kiểm tra bảo mật AST, thực thi cô lập và chấm bài tự động", size=12, space_after=2)
    _add_p(doc, "Hình 2.4: Đồ thị phụ thuộc tiên quyết 8 miền kỹ năng và công thức đánh giá", size=12, space_after=2)
    _add_p(doc, "Bảng 1.1: So sánh nền tảng TensorTonic và hệ thống TensorLab", size=12, space_after=2)
    _add_p(doc, "Bảng 2.1: Mô tả chi tiết 9 bảng cơ sở dữ liệu SQLite", size=12, space_after=2)
    _add_p(doc, "Bảng 3.1: Danh mục 26 bài tập lập trình Học máy đã triển khai", size=12, space_after=2)
    _add_p(doc, "Bảng 4.1: Kết quả bộ kiểm thử tự động pytest (9/9 test pass)", size=12, space_after=8)

    doc.add_page_break()

    # ---------- ABSTRACT ----------
    _add_chapter(doc, "TÓM TẮT ĐỀ TÀI")
    _add_p(
        doc,
        "Đề tài tập trung thiết kế và xây dựng nền tảng học trực tuyến TensorLab hỗ trợ đào tạo chuyên sâu các môn học về Học máy (Machine Learning) và Khoa học Dữ liệu (Data Science). Hệ thống tích hợp ba trụ cột trong một ứng dụng web thống nhất: (1) quản lý khóa học, bài giảng công thức toán học KaTeX và bài kiểm tra trắc nghiệm tự động; (2) kho dữ liệu thực hành CSV trực quan kèm trình biên tập mã nguồn Monaco Editor kết nối Python ML Sandbox cô lập trên backend, giúp người học viết, chạy và kiểm thử mô hình trực tiếp mà không cần cài đặt môi trường riêng; và (3) hệ thống chấm bài tự động, trực quan hóa đồ thị huấn luyện cùng động cơ đề xuất lộ trình học thích ứng theo năng lực từng học viên."
    )
    _add_p(
        doc,
        "Hệ thống đã được cài đặt hoàn chỉnh với 6 khóa học, 18 bài giảng, 6 bài kiểm tra trắc nghiệm, 5 bộ dữ liệu CSV thực hành, 26 bài tập lập trình ML/DL/MLOps/NLP/CV/RecSys (bao gồm các bài tái hiện kiến trúc bài báo Transformer, DDPM, Vision Transformer) và Studio quản lý dành cho Giảng viên. Kết quả kiểm thử tự động pytest đạt 9/9 nhóm kiểm thử thành công (toàn bộ 26/26 bài tập đạt 100/100 điểm với lời giải chuẩn) và quá trình đóng gói giao diện Vite/TypeScript thành công."
    )

    # ---------- CHAPTER 1 ----------
    _add_chapter(doc, "CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI VÀ KHẢO SÁT HIỆN TRẠNG")
    _add_h2(doc, "1.1. Đặt vấn đề và bối cảnh thực tế")
    _add_p(
        doc,
        "Trong giảng dạy và tự học các môn Học máy và Khoa học Dữ liệu, người học thường gặp ba trở ngại chính: (1) khó khăn khi cài đặt và đồng bộ thư viện Python trên máy cá nhân; (2) khoảng cách giữa công thức toán học lý thuyết và kỹ năng hiện thực hóa bằng mã nguồn; và (3) thiếu công cụ phản hồi tức thời, trực quan hóa kết quả mô hình cũng như gợi ý nội dung ôn tập cá nhân hóa."
    )

    _add_h2(doc, "1.2. Mục tiêu và phạm vi đề tài")
    _add_bullet(doc, "Quản lý đào tạo khép kín: ", "Xây dựng đầy đủ chức năng quản lý khóa học, bài giảng Markdown + LaTeX, bài tập lập trình và bài kiểm tra trắc nghiệm cho cả học viên và giảng viên.")
    _add_bullet(doc, "Thực thi & Chấm bài không cần cài đặt: ", "Triển khai Python ML Sandbox hỗ trợ NumPy, Pandas, Scikit-learn, SciPy và Matplotlib ngay trên trình duyệt.")
    _add_bullet(doc, "Kho dữ liệu & Trực quan hóa: ", "Quản lý dữ liệu CSV thực hành (xem trước 20 dòng, thống kê mô tả, histogram phân phối) và tự động thu thập ảnh đồ thị, đường cong loss, ma trận nhầm lẫn.")
    _add_bullet(doc, "Đề xuất học tập thích ứng: ", "Theo dõi năng lực trên 8 miền kỹ năng và đề xuất bài giảng hoặc bài tập phù hợp trình độ hiện tại của từng người học.")

    _add_h2(doc, "1.3. Khảo sát và so sánh với nền tảng TensorTonic")
    _add_p(
        doc,
        "Đề tài tham khảo mô hình luyện thuật toán Học máy của TensorTonic (tensortonic.com) và mở rộng thành hệ thống LMS đào tạo toàn diện. Bảng 1.1 tổng hợp các điểm tương đồng và khác biệt cốt lõi."
    )
    _add_table(
        doc,
        ["Tiêu chí", "TensorTonic", "Hệ thống TensorLab (Đề tài)"],
        [
            ["Bản chất hệ thống", "Nền tảng luyện thuật toán ML kiểu LeetCode phục vụ phỏng vấn.", "Hệ thống học trực tuyến toàn diện (ML-LMS) phục vụ đào tạo môn Học máy & Khoa học Dữ liệu."],
            ["Quản lý khóa học & Giảng viên", "Lộ trình bài tập cố định; không hỗ trợ mô hình lớp học.", "Quản lý khóa học, bài giảng KaTeX, Quiz và Studio Giảng viên thống kê lớp học."],
            ["Dữ liệu thực hành CSV", "Chủ yếu dùng mảng NumPy/tensor nhỏ tổng hợp trong test.", "Kho dữ liệu CSV thực tế (preview bảng, thống kê, histogram, upload/download) và load_dataset()."],
            ["Chấm bài & Trực quan hóa", "Chấm unit test Pass/Fail trên từng hàm độc lập.", "Chấm cả unit test lẫn ngưỡng hiệu năng (Accuracy, F1, R²); vẽ Matplotlib, Loss Curve, Confusion Matrix."],
            ["Cá nhân hóa lộ trình", "Người học tự lọc theo độ khó/chủ đề.", "Adaptive Recommender đánh giá 8 mảng kỹ năng và gợi ý bài giảng/bài tập kèm lý do."],
        ],
    )

    # ---------- CHAPTER 2 ----------
    _add_chapter(doc, "CHƯƠNG 2. PHÂN TÍCH YÊU CẦU VÀ THIẾT KẾ HỆ THỐNG")
    _add_h2(doc, "2.1. Phân tích yêu cầu chức năng và phi chức năng")
    _add_bullet(doc, "Phân hệ Học viên: ", "Đăng ký/đăng nhập; học bài giảng KaTeX và chạy thử ví dụ; làm Quiz chấm điểm tức thì; viết và nộp mã nguồn Python trên Workspace chia đôi màn hình; thử nghiệm tự do tại Playground; khám phá kho dữ liệu CSV; theo dõi tiến độ Radar 8 chiều và nhận đề xuất cá nhân hóa.")
    _add_bullet(doc, "Phân hệ Giảng viên: ", "Thống kê tỷ lệ đạt, điểm trung bình từng bài tập và bài nộp của học viên; tạo/xóa khóa học, bài giảng, bài tập lập trình và tải lên bộ dữ liệu CSV mới.")
    _add_bullet(doc, "Yêu cầu phi chức năng: ", "Bảo mật sandbox chống thực thi lệnh hệ điều hành, giới hạn timeout 15 giây, băm mật khẩu PBKDF2-SHA256 và xác thực JWT HS256.")

    _add_h2(doc, "2.2. Thiết kế kiến trúc tổng thể 3 tầng")
    _add_p(
        doc,
        "Hệ thống gồm 3 tầng tách biệt: Tầng trình bày React 19 + TypeScript + Tailwind CSS v4 (giao tiếp qua Vite proxy `/api`), tầng nghiệp vụ REST API FastAPI + SQLAlchemy 2.0, và tầng thực thi/lưu trữ gồm SQLite, thư mục CSV và tiến trình Python ML Sandbox."
    )
    _add_figure(doc, "fig1_architecture.png", "Hình 2.1: Kiến trúc tổng thể 3 tầng của nền tảng TensorLab.")

    _add_h2(doc, "2.3. Thiết kế Cơ sở dữ liệu (9 bảng quan hệ)")
    _add_p(doc, "Cơ sở dữ liệu SQLite (`tensorlab.db`) được định nghĩa trong `backend/app/models.py` với 9 bảng quan hệ chặt chẽ như Hình 2.2 và Bảng 2.1.")
    _add_figure(doc, "fig2_erd.png", "Hình 2.2: Sơ đồ thực thể liên kết (ERD) 9 bảng cơ sở dữ liệu.")
    _add_table(
        doc,
        ["Tên bảng", "Khóa chính / Ngoại", "Các trường thông tin chính"],
        [
            ["users", "PK id", "email, full_name, password_hash, role (student|instructor), xp, streak_days"],
            ["courses", "PK id, FK created_by", "slug, title, description, level, category, skill_domain, estimated_hours"],
            ["lessons", "PK id, FK course_id", "slug, title, content_md, code_example, duration_minutes, skill_domain"],
            ["lesson_progress", "PK id, FK user_id, lesson_id", "completed, completed_at"],
            ["datasets", "PK id, FK created_by", "slug, name, filename, task_type, row_count, col_count, target_column"],
            ["problems", "PK id, FK course_id, lesson_id, dataset_id", "slug, title, difficulty, skill_domain, starter_code, solution_code, test_cases_json"],
            ["submissions", "PK id, FK user_id, problem_id", "code, status, score, passed_tests, total_tests, runtime_ms, metrics_json, plots_json"],
            ["quizzes", "PK id, FK course_id", "title, skill_domain, questions_json"],
            ["quiz_attempts", "PK id, FK user_id, quiz_id", "answers_json, score, correct_count, total_count"],
        ],
    )

    _add_h2(doc, "2.4. Thiết kế hệ thống REST API")
    _add_bullet(doc, "Auth (/api/auth): ", "POST /register, POST /login, GET /me.")
    _add_bullet(doc, "Courses & Quizzes (/api): ", "GET /courses, GET /courses/{slug}, CRUD khóa học & bài giảng (Instructor), POST /lessons/{id}/complete, POST /quizzes/{id}/submit.")
    _add_bullet(doc, "Problems & Sandbox (/api): ", "GET /problems, GET /problems/{slug}, CRUD bài tập (Instructor), POST /problems/{slug}/run, POST /problems/{slug}/submit, POST /playground/run.")
    _add_bullet(doc, "Datasets (/api/datasets): ", "GET /, GET /{slug} (preview 20 dòng + stats + histogram), GET /{slug}/download, POST / (upload CSV), DELETE /{id}.")
    _add_bullet(doc, "Analytics (/api/analytics): ", "GET /dashboard, GET /recommendations, GET /instructor.")

    _add_h2(doc, "2.5. Thiết kế Python ML Sandbox 2 lớp và chấm bài tự động")
    _add_p(
        doc,
        "Mọi đoạn mã người học gửi lên đều đi qua kiểm tra tĩnh AST (`validate_user_code`) để chặn các module/hàm nguy hiểm (`os`, `sys`, `subprocess`, `open`, `eval`, `exec`, `__globals__`, v.v.), sau đó mới được thực thi trong thư mục tạm cô lập với biến môi trường `MPLBACKEND=Agg` và `PYTHONUTF8=1`. Kết quả kiểm thử ẩn (`is_hidden=True`) được che chi tiết assertion nhằm đảm bảo tính khách quan."
    )
    _add_figure(doc, "fig3_sandbox_flow.png", "Hình 2.3: Luồng kiểm tra bảo mật AST, thực thi cô lập và chấm bài tự động.")

    _add_h2(doc, "2.6. Thiết kế động cơ Đề xuất thích ứng 8 miền năng lực")
    _add_p(
        doc,
        "Hệ thống đánh giá 8 miền kỹ năng ML theo công thức trọng số Mastery = 0.70 × CodingAvg + 0.20 × QuizAvg + 0.10 × LessonPct (với CodingAvg có điều chỉnh hệ số số lần nộp) và sử dụng đồ thị tiên quyết DAG để gợi ý tối đa 5 nội dung phù hợp nhất: củng cố bài chưa đạt, lấp lỗ hổng bài giảng ở miền dưới 55%, bài tập vừa sức (ZPD) và quiz chưa làm."
    )
    _add_figure(doc, "fig4_recommender.png" if False else "fig4_recommender_domains.png",
                "Hình 2.4: Đồ thị phụ thuộc tiên quyết 8 miền kỹ năng và công thức đánh giá.")

    # ---------- CHAPTER 3 ----------
    _add_chapter(doc, "CHƯƠNG 3. CÀI ĐẶT VÀ TRIỂN KHAI HỆ THỐNG")
    _add_h2(doc, "3.1. Cấu trúc mã nguồn và công nghệ sử dụng")
    _add_p(
        doc,
        "Backend triển khai trên Python 3.13.5 với FastAPI 0.115, SQLAlchemy 2.0, Pydantic v2, NumPy 2.3, Pandas 2.3, Scikit-learn 1.8 và Matplotlib 3.10. Frontend triển khai với React 19, TypeScript 5.7, Vite 6.4, Tailwind CSS v4, Monaco Editor, Recharts và KaTeX."
    )

    _add_h2(doc, "3.2. Kho nội dung đào tạo: 6 khóa học, 5 bộ dữ liệu CSV và 26 bài tập ML")
    _add_p(
        doc,
        "Hệ thống tích hợp sẵn 6 khóa học (18 bài giảng KaTeX, 6 bài quiz), 5 bộ dữ liệu CSV thực hành (`housing_vn.csv`, `iris_flowers.csv`, `customer_churn.csv`, `student_performance.csv`, `mall_customers.csv`) và 26 bài tập lập trình ML được liệt kê tại Bảng 3.1."
    )
    _add_table(
        doc,
        ["STT", "Slug bài tập", "Chủ đề / Track", "Độ khó", "Nội dung cốt lõi"],
        [
            ["1", "softmax-from-scratch", "Toán học ML", "Cơ bản", "Softmax ổn định số học 1D/2D"],
            ["2", "gradient-descent-1d", "Tối ưu hóa", "Cơ bản", "Cập nhật Gradient Descent & lịch sử hội tụ"],
            ["3", "linear-regression-normal-eq", "Hồi quy (housing_vn)", "Cơ bản", "Normal Equation với pinv, R² >= 0.75"],
            ["4", "logistic-regression-scratch", "Phân loại", "Trung cấp", "Sigmoid, Binary Cross-Entropy & huấn luyện GD"],
            ["5", "knn-iris-classifier", "Phân loại (iris_flowers)", "Cơ bản", "Pipeline StandardScaler + KNN, Accuracy >= 90%"],
            ["6", "churn-ml-pipeline", "Đánh giá (customer_churn)", "Trung cấp", "ColumnTransformer + OneHotEncoder, F1 >= 0.72"],
            ["7", "kmeans-from-scratch", "Phân cụm (mall_customers)", "Trung cấp", "K-Means bằng broadcasting NumPy"],
            ["8", "pca-from-scratch", "Giảm chiều", "Trung cấp", "Ma trận hiệp phương sai & trị riêng eigh"],
            ["9", "relu-and-cross-entropy", "Deep Learning", "Trung cấp", "ReLU forward/backward & Categorical Cross-Entropy"],
            ["10", "scaled-dot-product-attention", "Paper: Transformer", "Nâng cao", "Scaled Dot-Product Attention & Causal Mask"],
            ["11", "adam-optimizer-step", "Tối ưu hóa", "Trung cấp", "Adam step với hiệu chỉnh thiên lệch m_hat, v_hat"],
            ["12", "focal-loss-binary", "Hàm mất mát", "Trung cấp", "Binary Focal Loss cho dữ liệu mất cân bằng"],
            ["13", "info-nce-loss", "Hàm mất mát", "Nâng cao", "InfoNCE Contrastive Loss chuẩn hóa L2"],
            ["14", "zscore-and-minmax", "Tiền xử lý", "Cơ bản", "Z-Score & Min-Max an toàn với cột hằng số"],
            ["15", "kfold-stratified-split", "Tiền xử lý", "Cơ bản", "Chia K-Fold rời nhau cân bằng kích thước"],
            ["16", "exponential-moving-average", "Chuỗi thời gian", "Cơ bản", "Tính EMA và tạo ma trận Lag Features"],
            ["17", "data-drift-psi", "MLOps", "Trung cấp", "Phát hiện Data Drift bằng chỉ số PSI"],
            ["18", "decision-tree-gini-split", "Học máy cổ điển", "Trung cấp", "Gini Impurity & ngưỡng chia tối ưu CART"],
            ["19", "roc-auc-from-scratch", "Đánh giá mô hình", "Trung cấp", "Đường cong ROC & tích phân np.trapezoid"],
            ["20", "tfidf-vectorizer-scratch", "NLP", "Trung cấp", "TF-IDF với Smooth IDF và chuẩn hóa L2"],
            ["21", "bleu-score-nlp", "NLP", "Trung cấp", "Clipped n-gram precision & Brevity Penalty"],
            ["22", "iou-bounding-box-cv", "Thị giác Máy tính", "Cơ bản", "Tính IoU cặp khung & ma trận IoU (M, N)"],
            ["23", "item-cf-adjusted-cosine", "Hệ Gợi ý", "Trung cấp", "Adjusted Cosine Similarity trừ trung bình user"],
            ["24", "transformers-layer-norm-pe", "Paper: Transformer", "Trung cấp", "Sinusoidal Positional Encoding & LayerNorm"],
            ["25", "ddpm-forward-diffusion", "Paper: DDPM", "Nâng cao", "Lịch beta tuyến tính & lấy mẫu thuận x_t"],
            ["26", "vit-patch-embedding", "Paper: ViT", "Nâng cao", "Patch Embedding (B, H, W, C) & CLS token"],
        ],
    )

    _add_h2(doc, "3.3. Mã nguồn cốt lõi của hệ thống")
    _add_code_block(
        doc,
        "Đoạn mã 3.1: Bộ kiểm tra bảo mật AST trong backend/app/sandbox.py (dòng 73–98)",
        _read_lines("backend/app/sandbox.py", 73, 102),
    )
    _add_code_block(
        doc,
        "Đoạn mã 3.2: Tính điểm thành thạo 8 miền năng lực trong backend/app/recommender.py (dòng 82–120)",
        _read_lines("backend/app/recommender.py", 82, 120),
    )
    _add_code_block(
        doc,
        "Đoạn mã 3.3: Băm mật khẩu PBKDF2-SHA256 và tạo JWT HS256 trong backend/app/auth.py (dòng 20–60)",
        _read_lines("backend/app/auth.py", 20, 60),
    )

    _add_h2(doc, "3.4. Thiết kế giao diện Archival Paper & Ink và 8 Agent Skills")
    _add_p(
        doc,
        "Giao diện sử dụng hệ thống màu Archival Lab Paper & Ink (#F6F7F9 nền trang, #FFFFFF thẻ nội dung, #0F172A chữ chính, #1D4ED8 màu nhấn, #0E1117 cho vùng soạn thảo Monaco Editor) với hai bộ font Plus Jakarta Sans và JetBrains Mono. Hệ thống tích hợp 8 Agent Skills trong thư mục .agents/skills/ nhằm chuẩn hóa quy trình phát triển giao diện, tối ưu React, kiểm thử Playwright và biên soạn bài tập ML."
    )

    # ---------- CHAPTER 4 ----------
    _add_chapter(doc, "CHƯƠNG 4. KIỂM THỬ, ĐÁNH GIÁ VÀ HƯỚNG PHÁT TRIỂN")
    _add_h2(doc, "4.1. Kết quả kiểm thử tự động Backend (pytest)")
    _add_p(
        doc,
        "Thực thi bộ kiểm thử backend/tests/test_api.py bằng lệnh `python -m pytest tests/test_api.py -v` cho kết quả 9/9 ca kiểm thử đều vượt qua trong 54.48 giây (Bảng 4.1)."
    )
    _add_table(
        doc,
        ["Tên kiểm thử", "Mục tiêu kiểm chứng", "Kết quả"],
        [
            ["test_health", "Kiểm tra /api/health trả HTTP 200", "PASSED"],
            ["test_auth_flow_and_roles", "Đăng ký, đăng nhập và chặn quyền 403 đối với student", "PASSED"],
            ["test_courses_lessons_and_quiz", "Lấy danh sách 6 khóa học, đánh dấu bài giảng và nộp Quiz", "PASSED"],
            ["test_datasets_list_preview_and_download", "Kiểm tra 5 CSV, 20 dòng preview, histogram và tải CSV", "PASSED"],
            ["test_sandbox_security_guard", "Chặn import os, open(), __import__('subprocess')", "PASSED"],
            ["test_playground_matplotlib_and_metrics", "Chụp biểu đồ Matplotlib PNG base64 và ghi nhận log_metrics", "PASSED"],
            ["test_all_26_seeded_problems_pass_with_solution_and_fail_with_wrong_code", "Toàn bộ 26/26 bài tập đạt 100/100 với lời giải chuẩn và < 100 với starter code", "PASSED"],
            ["test_analytics_dashboard_and_recommendations", "Trả về đủ 8 mảng năng lực Radar và danh sách đề xuất", "PASSED"],
            ["test_instructor_crud_course_and_dataset", "Giảng viên tạo/xóa khóa học và upload/xóa CSV thành công", "PASSED"],
        ],
    )

    _add_h2(doc, "4.2. Kiểm thử đóng gói Frontend và vận hành thực tế")
    _add_p(
        doc,
        "Quá trình kiểm tra kiểu TypeScript và đóng gói sản phẩm (`tsc -b && vite build`) chuyển đổi thành công 2.322 module với mã thoát 0. Trên trình duyệt thực tế (`http://127.0.0.1:5173/`), hệ thống tải đầy đủ 6 khóa học, 26 bài tập, 5 bộ dữ liệu CSV và sân khấu chạy thử Python trực tiếp."
    )

    _add_h2(doc, "4.3. Đánh giá tổng kết và hướng phát triển")
    _add_bullet(doc, "Ưu điểm: ", "Khép kín chu trình học tập từ lý thuyết KaTeX, dữ liệu CSV, viết & chấm code tự động đến trực quan hóa và đề xuất thích ứng; triển khai nhẹ và ổn định.")
    _add_bullet(doc, "Hạn chế: ", "Sandbox tiến trình con chưa giới hạn cgroups RAM/CPU mức nhân hệ điều hành; các bài Deep Learning hiện mô phỏng trên CPU bằng NumPy.")
    _add_bullet(doc, "Hướng phát triển: ", "Nâng cấp sandbox bằng Docker/gVisor hoặc Pyodide WebAssembly; bổ sung bài thực hành PyTorch GPU; tích hợp trợ lý AI giải thích lỗi và gợi ý sửa mã nguồn theo ngữ cảnh.")

    # ---------- REFERENCES ----------
    _add_chapter(doc, "TÀI LIỆU THAM KHẢO")
    refs = [
        "[1] FastAPI Documentation — https://fastapi.tiangolo.com/",
        "[2] React & TypeScript Documentation — https://react.dev/",
        "[3] Pedregosa et al. (2011), Scikit-learn: Machine Learning in Python, JMLR 12.",
        "[4] Vaswani et al. (2017), Attention Is All You Need, NeurIPS.",
        "[5] Ho et al. (2020), Denoising Diffusion Probabilistic Models, NeurIPS.",
        "[6] Dosovitskiy et al. (2020), An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale, ICLR.",
        "[7] TensorTonic Machine Learning Practice Platform — https://www.tensortonic.com/",
    ]
    for ref in refs:
        _add_p(doc, ref, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)

    doc.save(str(OUT_DOCX))
    print("Saved:", OUT_DOCX)


if __name__ == "__main__":
    build_report()
