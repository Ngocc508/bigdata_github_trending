"""Script tự động tạo file thuyết trình PowerPoint báo cáo đồ án Big Data.
Bao gồm: Số liệu chi tiết, các biểu đồ trực quan hóa độ phân giải cao.
Tuân thủ: Tiếng Việt 100%, không sử dụng icon/emoji, loại bỏ các từ tiếng Anh trong ngoặc đơn.
Đích: E:\HK1 2026-2027\BigData\DOAN\bigdata_github_trending.pptx
"""
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

ROOT_DIR = Path(r"E:\HK1 2026-2027\BigData\DOAN\github-trending-dashboard")
ASSETS_DIR = ROOT_DIR / "assets"
CHARTS_DIR = ASSETS_DIR / "charts"
OUTPUT_PATH_LOCAL = ROOT_DIR / "bigdata_github_trending.pptx"
OUTPUT_PATH_PARENT = Path(r"E:\HK1 2026-2027\BigData\DOAN\bigdata_github_trending.pptx")

# Bảng màu chuẩn mực
C_DARK_BG = RGBColor(13, 17, 23)        # Slate đậm
C_BLUE = RGBColor(9, 105, 218)          # Xanh chủ đạo
C_LIGHT_BG = RGBColor(246, 248, 250)    # Nền sáng
C_WHITE = RGBColor(255, 255, 255)
C_INK = RGBColor(31, 35, 40)            # Chữ đen than
C_MUTED = RGBColor(110, 119, 129)       # Chữ phụ xám
C_GOLD = RGBColor(191, 135, 0)          # Vàng nổi bật
C_GREEN = RGBColor(26, 127, 55)         # Xanh lá cây
C_PURPLE = RGBColor(130, 80, 223)       # Tím
C_BORDER = RGBColor(208, 215, 222)      # Viền xám nhạt
C_CARD_BG = RGBColor(255, 255, 255)


def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    total_slides = 19

    def add_bg(slide, color=C_LIGHT_BG):
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        return shape

    def add_header(slide, title_text, category="BÁO CÁO ĐỒ ÁN KẾT THÚC MÔN HỌC: NHẬP MÔN DỮ LIỆU LỚN"):
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.733), Inches(0.9))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p_cat = tf.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = C_BLUE

        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = C_INK

        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.35), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_BORDER
        line.line.fill.background()

    def add_footer(slide, current_slide):
        box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(11.733), Inches(0.35))
        tf = box.text_frame
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = f"Đồ án Dữ liệu lớn: Động lực học độ phổ biến kho lưu trữ GitHub | Trang {current_slide}/{total_slides}"
        p.font.size = Pt(9)
        p.font.color.rgb = C_MUTED

    def add_card(slide, left, top, width, height, title="", bg_color=C_CARD_BG, border_color=C_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1)
        else:
            card.line.fill.background()

        if title:
            tb = slide.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.2), Inches(width - 0.5), Inches(0.4))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.text = title
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = C_BLUE
        return card

    # =========================================================================
    # SLIDE 1: TIÊU ĐỀ
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    add_bg(s1, C_DARK_BG)

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.12))
    accent.fill.solid()
    accent.fill.fore_color.rgb = C_BLUE
    accent.line.fill.background()

    tb_title = s1.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(11.333), Inches(3.2))
    tf = tb_title.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN - ĐHQG TP.HCM\nKHOA CÔNG NGHỆ THÔNG TIN • BỘ MÔN KHOA HỌC DỮ LIỆU"
    p0.font.size = Pt(11)
    p0.font.bold = True
    p0.font.color.rgb = C_BLUE

    p1 = tf.add_paragraph()
    p1.text = "BÁO CÁO ĐỒ ÁN KẾT THÚC MÔN HỌC NHẬP MÔN DỮ LIỆU LỚN"
    p1.font.size = Pt(14)
    p1.font.bold = True
    p1.font.color.rgb = C_GOLD
    p1.space_before = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "Nghiên Cứu Động Lực Học Và Mô Hình Hóa Dự Báo Sớm Mức Độ Phổ Biến Của Kho Lưu Trữ Mã Nguồn Mở Trên Dòng Sự Kiện GitHub Archive Quy Mô Lớn"
    p2.font.size = Pt(26)
    p2.font.bold = True
    p2.font.color.rgb = C_WHITE
    p2.space_before = Pt(12)

    p3 = tf.add_paragraph()
    p3.text = "Kiến trúc xử lý Medallion quy mô lớn trên dòng sự kiện GitHub toàn cầu (78.4 GB nén, 30.6 triệu sự kiện)"
    p3.font.size = Pt(13)
    p3.font.italic = True
    p3.font.color.rgb = C_MUTED
    p3.space_before = Pt(8)

    meta_box = s1.shapes.add_textbox(Inches(1.0), Inches(5.2), Inches(11.333), Inches(1.5))
    tf_meta = meta_box.text_frame
    tf_meta.word_wrap = True

    pm1 = tf_meta.paragraphs[0]
    pm1.text = "Khung công nghệ: Apache Spark, Parquet Snappy, Scikit-Learn, Streamlit Dashboard"
    pm1.font.size = Pt(12)
    pm1.font.color.rgb = C_GREEN

    pm2 = tf_meta.add_paragraph()
    pm2.text = "Học kỳ 1 năm học 2026 - 2027 | Đồ án Thực nghiệm Dữ liệu lớn"
    pm2.font.size = Pt(12)
    pm2.font.color.rgb = RGBColor(200, 205, 215)
    pm2.space_before = Pt(6)

    # =========================================================================
    # SLIDE 2: BỐI CẢNH NGHIÊN CỨU
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_bg(s2)
    add_header(s2, "1. Bối Cảnh Nghiên Cứu Và Tầm Quan Trọng Thực Tiễn")
    add_footer(s2, 2)

    add_card(s2, 0.8, 1.6, 3.65, 5.1, "Nền Kinh Tế Chú Ý")
    tb = s2.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(3.25), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "- Bùng nổ mã nguồn mở:\nGitHub có hơn 100 triệu lập trình viên và hàng trăm triệu kho lưu trữ mã nguồn.\n\n- Hiện tượng nghèo nàn sự chú ý:\nPhần lớn kho lưu trữ chìm vào quên lãng; chỉ dưới 1% thu hút sự chú ý áp đảo theo quy luật lũy thừa Pareto.\n\n- Thách thức đặt ra:\nLàm sao phát hiện sớm các dự án tiềm năng ngay từ tuần đầu tiên ra đời?"
    p.font.size = Pt(12.5)
    p.font.color.rgb = C_INK

    add_card(s2, 4.84, 1.6, 3.65, 5.1, "Giá Trị Ứng Dụng Thực Tiễn")
    tb = s2.shapes.add_textbox(Inches(5.04), Inches(2.2), Inches(3.25), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "- Quản trị rủi ro chuỗi cung ứng:\nĐánh giá tính bền vững lâu dài của thư viện mã nguồn mở trước khi tích hợp vào dự án phần mềm doanh nghiệp.\n\n- Định vị đổi mới công nghệ:\nGiúp quỹ đầu tư và cộng đồng nhận diện sớm các nền tảng đột phá ở giai đoạn sơ khai.\n\n- Tối ưu hạ tầng mạng:\nHỗ trợ các công cụ tìm kiếm mã nguồn ưu tiên lập chỉ mục và phân bổ tài nguyên hợp lý."
    p.font.size = Pt(12.5)
    p.font.color.rgb = C_INK

    add_card(s2, 8.88, 1.6, 3.65, 5.1, "Thách Thức Xử Lý Dữ Liệu Lớn")
    tb = s2.shapes.add_textbox(Inches(9.08), Inches(2.2), Inches(3.25), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "- Khối lượng dữ liệu khổng lồ:\nDòng dữ liệu JSON bán cấu trúc khổng lồ từ GH Archive với hàng chục GB nén mỗi tháng và hơn 30 triệu sự kiện.\n\n- Nhiễu từ tiến trình tự động hóa:\nHàng triệu lượt đẩy mã và yêu cầu kéo do bot tự động tạo ra gây méo mó tín hiệu thực tế.\n\n- Thắt nút cổ chai đọc ghi đĩa:\nĐịnh dạng JSON dạng dòng gây quá tải bộ nhớ và thời gian quét dữ liệu vô cùng chậm."
    p.font.size = Pt(12.5)
    p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 3: BỐN CÂU HỎI NGHIÊN CỨU
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_bg(s3)
    add_header(s3, "2. Bốn Câu Hỏi Nghiên Cứu Cốt Lõi")
    add_footer(s3, 3)

    rqs = [
        ("Câu hỏi 1: Tối Ưu Hóa Lưu Trữ Dữ Liệu Lớn", 
         "Việc áp dụng kiến trúc lưu trữ dạng cột Parquet Snappy kết hợp kỹ thuật lọc nhiễu tự động cải thiện dung lượng nén và thông lượng truy vấn I/O trên dòng sự kiện GH Archive như thế nào so với định dạng dòng JSON?",
         "Mục tiêu: Đạt tỷ lệ nén trên 10 lần và tăng tốc độ đọc trên 200 lần.", C_BLUE),
        ("Câu hỏi 2: Tín Hiệu Sơ Khai Và Động Lực Dài Hạn", 
         "Các tín hiệu tương tác trong 7 ngày đầu đời gồm số sao, commit, vấn đề và pull request có tương quan và năng lực giải thích ở mức độ nào đối với số sao ở ngày thứ 30 dưới phân phối lệch nặng?",
         "Mục tiêu: Đạt hệ số xác định R² trên 0.80 trên thang đo logarit.", C_GOLD),
        ("Câu hỏi 3: Năng Lực Dự Báo So Với Mô Hình Cơ Sở", 
         "Các mô hình học máy phi tuyến như Random Forest và Gradient Boosting có mang lại sự cải thiện vượt trội so với mô hình cơ sở dựa trên số sao tích lũy hay không, đặc biệt trong không gian nhãn mất cân bằng nặng?",
         "Mục tiêu: Cải thiện chỉ số PR-AUC vượt trội hơn 3.0% so với mô hình cơ sở.", C_GREEN),
        ("Câu hỏi 4: Đánh Giá Đóng Góp Của Từng Nhóm Đặc Trưng", 
         "Nhóm đặc trưng nào gồm Lan tỏa sớm, Phát triển mã nguồn, Tương tác cộng đồng hay Mô tả dự án đóng vai trò quyết định đến hiệu năng dự báo, và mức độ suy giảm khi thiếu vắng từng nhóm là bao nhiêu?",
         "Mục tiêu: Đo kiểm thực nghiệm qua phương pháp loại trừ đa hạt giống.", C_PURPLE),
    ]

    for idx, (rq_title, rq_content, rq_target, border_c) in enumerate(rqs):
        row = idx // 2
        col = idx % 2
        left = 0.8 + col * 5.95
        top = 1.6 + row * 2.65
        add_card(s3, left, top, 5.75, 2.45, rq_title, border_color=border_c)
        
        tb = s3.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.65), Inches(5.25), Inches(1.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = rq_content
        p1.font.size = Pt(11.5)
        p1.font.color.rgb = C_INK

        p2 = tf.add_paragraph()
        p2.text = rq_target
        p2.font.size = Pt(11)
        p2.font.bold = True
        p2.font.color.rgb = border_c
        p2.space_before = Pt(6)

    # =========================================================================
    # SLIDE 4: ĐẶC TRƯNG 5Vs CỦA DỮ LIỆU LỚN
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_bg(s4)
    add_header(s4, "3. Bản Chất 5Vs Của Dữ Liệu Lớn Trong Đề Tài")
    add_footer(s4, 4)

    vs = [
        ("1. Khối lượng dữ liệu", "78.4 GB nén dạng tệp json.gz\nXấp xỉ 400 GB văn bản thô\n30,603,463 sự kiện tầng Bạc\n524,078 kho lưu trữ tầng Vàng", C_BLUE),
        ("2. Tốc độ thu nhận", "Dòng sự kiện thời gian thực toàn cầu\n24 mẻ xử lý mỗi ngày được nạp liên tục\nTheo dõi cửa sổ tích lũy 30 ngày", C_GOLD),
        ("3. Đa dạng cấu trúc", "Dữ liệu JSON phân cấp bán cấu trúc\nThông điệp commit và mô tả phi cấu trúc\n7 loại sự kiện hành vi tương tác cốt lõi", C_PURPLE),
        ("4. Tính chân xác", "Loại bỏ 5,266,286 sự kiện bot (17.2%)\nXử lý dữ liệu ngôn ngữ thiếu (96.2%)\nBảo toàn bất biến tích lũy sao ngày 30 >= ngày 7", C_GREEN),
        ("5. Giá trị thực tiễn", "Dự báo sớm kho lưu trữ đột phá top 1%\nGiảm thiểu rủi ro chuỗi cung ứng mã nguồn\nBảng điều khiển hỗ trợ ra quyết định", RGBColor(190, 40, 40)),
    ]

    for idx, (v_title, v_desc, color) in enumerate(vs):
        left = 0.8 + idx * 2.38
        add_card(s4, left, 1.6, 2.25, 5.1, v_title, border_color=color)
        tb = s4.shapes.add_textbox(Inches(left + 0.15), Inches(2.3), Inches(1.95), Inches(4.2))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = v_desc
        p.font.size = Pt(12)
        p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 5: MÔ HÌNH HÓA TOÁN HỌC VÀ KHUNG THỜI GIAN
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_bg(s5)
    add_header(s5, "4. Mô Hình Hóa Toán Học Và Khung Thời Gian Chống Rò Rỉ")
    add_footer(s5, 5)

    add_card(s5, 0.8, 1.6, 11.733, 1.7, "Quy Ước Thời Gian Và Cửa Sổ Quan Sát Trượt")
    tb = s5.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.333), Inches(1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "T0(r): Thời điểm tạo kho lưu trữ r (sự kiện sớm nhất ghi nhận) | Cửa sổ đoàn hệ: 01/01/2024 đến 07/01/2024\n" \
             "- Cửa sổ quan sát 7 ngày đầu [T0(r), T0(r) + 7 ngày] trích xuất vector 14 đặc trưng giải thích x_r.\n" \
             "- Chân trời dự báo tại mốc 30 ngày [T0(r) + 30 ngày] đo lường nhãn thực tế S30(r)."
    p.font.size = Pt(12)
    p.font.color.rgb = C_INK

    add_card(s5, 0.8, 3.5, 5.75, 3.2, "Mục Tiêu 1: Hồi Quy Biến Đổi Logarit", border_color=C_BLUE)
    tb1 = s5.shapes.add_textbox(Inches(1.0), Inches(4.1), Inches(5.35), Inches(2.4))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "- Do số sao tuân theo luật phân phối Pareto lệch phải nặng, áp dụng biến đổi logarit ổn định phương sai:\n" \
              "      y_reg(r) = ln( S_30(r) + 1 )\n\n" \
              "- Hàm mục tiêu: Tối thiểu hóa hàm mất mát Huber chống nhiễu ngoại lai:\n" \
              "      min (1/N) tổng L_Huber( y_reg(r), f(x_r) )\n" \
              "- Đảm bảo tính đơn điệu: Số sao ngày 30 dự báo luôn lớn hơn hoặc bằng số sao ngày 7 quan sát."
    p1.font.size = Pt(11.5)
    p1.font.color.rgb = C_INK

    add_card(s5, 6.78, 3.5, 5.75, 3.2, "Mục Tiêu 2: Phân Loại Top 1% Nổi Bật", border_color=C_GOLD)
    tb2 = s5.shapes.add_textbox(Inches(6.98), Inches(4.1), Inches(5.35), Inches(2.4))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = "- Ngưỡng phân vị top 1% xác định trên tập huấn luyện:\n" \
              "      tau = Ngưỡng phân vị 99% của số sao ngày 30 = 2 sao\n\n" \
              "- Định nghĩa nhãn nhị phân:\n" \
              "      y_cls(r) = 1 nếu S_30(r) >= 2 sao, ngược lại y_cls(r) = 0\n" \
              "- Tỷ lệ nhãn dương: 1.47% ở tập huấn luyện và 1.86% ở tập kiểm tra (mất cân bằng nặng).\n" \
              "- Tối ưu hóa hàm mất mát nhị phân có trọng số để phạt sai sót trên mẫu dương."
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 6: KIẾN TRÚC PHÂN TẦNG MEDALLION
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_bg(s6)
    add_header(s6, "5. Kiến Trúc Dữ Liệu Phân Tầng Medallion Với Apache Spark")
    add_footer(s6, 6)

    layers = [
        ("TẦNG ĐỒNG - BRONZE", "Lưu Trữ Dữ Liệu Gốc", 
         "- Nguồn dữ liệu: Điểm cuối HTTP của GitHub Archive\n- Dung lượng: 78.4 GB nén dạng json.gz\n- Cấu trúc thư mục: năm=2024/tháng=01/ngày=DD/giờ=HH\n- 24 mẻ mỗi ngày, lưu trữ nguyên vẹn làm nguồn dữ liệu gốc duy nhất.", C_GOLD),
        ("TẦNG BẠC - SILVER", "Làm Sạch Và Lưu Trữ Dạng Cột", 
         "- Bộ máy xử lý Spark: Ép kiểu lược đồ cấu trúc lồng nhau\n- Bộ lọc biểu thức chính quy: Khử 5,266,286 bản ghi bot (17.2%)\n- Giữ lại 7 loại sự kiện cốt lõi như gắn sao, đẩy mã, vấn đề, yêu cầu kéo\n- Lưu trữ Parquet Snappy dạng cột dung lượng 0.90 GB (nén 87 lần, tăng tốc 231 lần).", C_BLUE),
        ("TẦNG VÀNG - GOLD", "Tổng Hợp Đoàn Hệ Và Kho Đặc Trưng", 
         "- Lọc đoàn hệ: 524,078 kho lưu trữ tạo lập từ 01/01 đến 07/01/2024\n- Cửa sổ thời gian cá nhân hóa: [T0(r), T0(r) + 7 ngày]\n- Trích xuất ma trận 14 đặc trưng cùng nhãn thực tế ngày thứ 30\n- Xuất bảng dữ liệu hoàn chỉnh dạng CSV và Parquet phục vụ học máy.", C_GREEN)
    ]

    for idx, (ltitle, lsub, lbody, color) in enumerate(layers):
        left = 0.8 + idx * 3.98
        add_card(s6, left, 1.6, 3.75, 5.1, ltitle, border_color=color)
        tb = s6.shapes.add_textbox(Inches(left + 0.2), Inches(2.2), Inches(3.35), Inches(4.3))
        tf = tb.text_frame
        tf.word_wrap = True

        p0 = tf.paragraphs[0]
        p0.text = lsub
        p0.font.size = Pt(12)
        p0.font.bold = True
        p0.font.color.rgb = color

        p1 = tf.add_paragraph()
        p1.text = lbody
        p1.font.size = Pt(11.5)
        p1.font.color.rgb = C_INK
        p1.space_before = Pt(10)

    # =========================================================================
    # SLIDE 7: ĐO KIỂM BENCHMARK SPARK (BẢNG SỐ LIỆU VÀ KPI)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_bg(s7)
    add_header(s7, "6. Đo Kiểm Hiệu Năng Xử Lý Dữ Liệu Lớn Trên Apache Spark")
    add_footer(s7, 7)

    kpis = [
        ("231 LẦN", "TĂNG TỐC ĐỘ TRUY VẤN", "0.2 giây với Parquet so với 46.2 giây với JSON thô", C_BLUE),
        ("91.6%", "TỶ LỆ GIẢM DUNG LƯỢNG", "106.4 MB so với 1,268.8 MB (nén 11.9 lần)", C_GOLD),
        ("O(N)", "KHẢ NĂNG MỞ RỘNG TUYẾN TÍNH", "1 ngày (0.9s), 3 ngày (1.7s), 7 ngày (3.3s)", C_GREEN),
        ("2.38 LẦN", "GIA TỐC SONG SONG 4 LÕI", "Xử lý đơn luồng 8.1s giảm còn 3.4s trên 4 lõi", C_PURPLE),
    ]

    for idx, (val, title, sub, color) in enumerate(kpis):
        left = 0.8 + idx * 2.98
        add_card(s7, left, 1.6, 2.78, 1.6, border_color=color)
        tb = s7.shapes.add_textbox(Inches(left + 0.15), Inches(1.75), Inches(2.48), Inches(1.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = val
        p0.font.size = Pt(22)
        p0.font.bold = True
        p0.font.color.rgb = color

        p1 = tf.add_paragraph()
        p1.text = title
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = C_INK

        p2 = tf.add_paragraph()
        p2.text = sub
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = C_MUTED

    add_card(s7, 0.8, 3.4, 11.733, 3.3, "Bảng Đo Kiểm Thực Nghiệm Hiệu Năng Spark")
    table_shape = s7.shapes.add_table(5, 5, Inches(1.0), Inches(4.0), Inches(11.333), Inches(2.5))
    table = table_shape.table
    table.columns[0].width = Inches(2.6)
    table.columns[1].width = Inches(2.2)
    table.columns[2].width = Inches(1.8)
    table.columns[3].width = Inches(1.2)
    table.columns[4].width = Inches(3.533)

    headers = ["Kịch Bản Thử Nghiệm", "Tham Số / Cấu Hình", "Giá Trị Đo Được", "Đơn Vị", "Đánh Giá Kỹ Thuật"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_BLUE
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = C_WHITE

    trows = [
        ("Định dạng lưu trữ 1 ngày", "JSON thô so với Parquet Snappy", "1,268.8 xuống 106.4", "MB", "Nén giảm 91.6% dung lượng lưu trữ trên đĩa"),
        ("Độ trễ truy vấn I/O 1 ngày", "JSON thô so với Parquet Snappy", "46.2 xuống 0.2", "giây", "Tăng tốc truy vấn 231 lần nhờ cơ chế lọc theo cột"),
        ("Khả năng mở rộng quy mô", "Dữ liệu 1 ngày (0.9s), 3 ngày (1.7s), 7 ngày (3.3s)", "3.3", "giây", "Duy trì độ phức tạp tính toán tuyến tính O(N) hoàn hảo"),
        ("Năng lực xử lý song song", "Đơn luồng 8.1s, 2 lõi 4.4s, 4 lõi 3.4s", "2.38", "lần", "Hiệu suất song song trên 2 lõi đạt 92.1% so với lý thuyết"),
    ]

    for r_idx, r_data in enumerate(trows):
        for c_idx, val in enumerate(r_data):
            cell = table.cell(r_idx + 1, c_idx)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 0 else C_LIGHT_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 8: BIỂU ĐỒ TRỰC QUAN HÓA BENCHMARK SPARK (MỚI BỔ SUNG)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_bg(s8)
    add_header(s8, "7. Biểu Đồ Trực Quan Hóa Hiệu Năng Và Khả Năng Mở Rộng Của Spark")
    add_footer(s8, 8)

    # 2 Cards with charts
    add_card(s8, 0.8, 1.6, 5.75, 5.1, "Thời Gian Truy Vấn Và Tỷ Lệ Nén Lưu Trữ", border_color=C_BLUE)
    chart1_path = CHARTS_DIR / "chart_io_compression.png"
    if chart1_path.exists():
        s8.shapes.add_picture(str(chart1_path), Inches(0.9), Inches(2.2), Inches(5.55), Inches(4.3))

    add_card(s8, 6.78, 1.6, 5.75, 5.1, "Khả Năng Mở Rộng Tuyến Tính Và Gia Tốc Đa Lõi", border_color=C_GOLD)
    chart2_path = CHARTS_DIR / "chart_spark_scaling.png"
    if chart2_path.exists():
        s8.shapes.add_picture(str(chart2_path), Inches(6.88), Inches(2.2), Inches(5.55), Inches(4.3))

    # =========================================================================
    # SLIDE 9: KHÔNG GIAN 14 ĐẶC TRƯNG HÀNH VI
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_bg(s9)
    add_header(s9, "8. Không Gian 14 Đặc Trưng Hành Vi")
    add_footer(s9, 9)

    fgroups = [
        ("1. NHÓM LAN TỎA SỚM (6 biến)", 
         "- stars_day_1: Số sao tích lũy ngày 1 (tác động lan tỏa tức thời ban đầu)\n"
         "- stars_day_3: Số sao tích lũy ngày 3 (động lượng duy trì trong ngắn hạn)\n"
         "- stars_day_7: Số sao tích lũy ngày 7 (quy mô cộng đồng sau tuần đầu)\n"
         "- forks_day_7: Số lượt sao chép mã ngày 7 (nhu cầu sử dụng và mở rộng)\n"
         "- star_growth_rate: Tốc độ gia tốc tăng sao chuẩn hóa giữa ngày 7 và ngày 1\n"
         "- unique_stargazers_7d: Số tài khoản độc nhất gắn sao trong tuần đầu", C_GOLD),
        ("2. NHÓM PHÁT TRIỂN MÃ NGUỒN (3 biến)", 
         "- total_pushes_7d: Tổng số lần đẩy mã trong 7 ngày (cường độ cập nhật)\n"
         "- total_commits_7d: Tổng số lượng commit hoàn thành trong 7 ngày\n"
         "- unique_contributors_7d: Số lập trình viên tham gia đóng góp mã nguồn", C_BLUE),
        ("3. NHÓM TƯƠNG TÁC CỘNG ĐỒNG (3 biến)", 
         "- issues_opened_7d: Số vấn đề được mở trong 7 ngày (nhu cầu phản hồi)\n"
         "- issues_closed_7d: Số vấn đề đã giải quyết (năng lực xử lý kỹ thuật)\n"
         "- pr_opened_7d: Số yêu cầu kéo được mở (mức độ gắn kết cộng đồng)", C_GREEN),
        ("4. NHÓM THUỘC TÍNH MÔ TẢ (2 biến)", 
         "- desc_length: Độ dài chuỗi mô tả (mức độ đầu tư tài liệu hóa dự án)\n"
         "- has_trending_keywords: Có chứa từ khóa công nghệ xu hướng như trí tuệ nhân tạo, mô hình ngôn ngữ lớn, Rust", C_PURPLE)
    ]

    for idx, (gtitle, gbody, color) in enumerate(fgroups):
        left = 0.8 + (idx % 2) * 5.95
        top = 1.6 + (idx // 2) * 2.65
        add_card(s9, left, top, 5.75, 2.45, gtitle, border_color=color)
        tb = s9.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.65), Inches(5.35), Inches(1.7))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = gbody
        p.font.size = Pt(11)
        p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 10: GIAO THỨC HỌC MÁY CHỐNG RÒ RỈ THỜI GIAN
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_bg(s10)
    add_header(s10, "9. Giao Thức Học Máy Chống Rò Rỉ Thời Gian")
    add_footer(s10, 10)

    add_card(s10, 0.8, 1.6, 11.733, 2.3, "Cắt Lớp Dòng Thời Gian Tuyệt Đối")
    tb = s10.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.333), Inches(1.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "- Nguyên tắc cốt tử:\nTrong dữ liệu chuỗi thời gian, việc chia ngẫu nhiên là sai lầm phương pháp luận vì gây ra hiện tượng nhìn trước tương lai để đoán quá khứ, làm méo mó kết quả thực tế.\n\n" \
             "- Giải pháp thực hiện:\nSắp xếp toàn bộ 524,078 kho lưu trữ theo dấu thời gian tạo lập. Dùng 70% tạo sớm nhất làm tập huấn luyện (366,854 kho lưu trữ) và 30% tạo muộn nhất làm tập kiểm định độc lập (157,224 kho lưu trữ).\n\n" \
             "- Cắt lớp thẩm định nội bộ:\nTrích xuất 20% cuối của tập huấn luyện làm tập thẩm định để tìm ngưỡng quyết định tối ưu F1, sau đó đóng băng ngưỡng này áp dụng cho tập kiểm định độc lập."
    p0.font.size = Pt(11)
    p0.font.color.rgb = C_INK

    add_card(s10, 0.8, 4.1, 5.75, 2.6, "Tập Huấn Luyện (70% thời gian đầu)", border_color=C_BLUE)
    tb1 = s10.shapes.add_textbox(Inches(1.0), Inches(4.7), Inches(5.35), Inches(1.9))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "- Quy mô: 366,854 kho lưu trữ\n" \
              "- Thời gian tạo lập: 01/01/2024 đến khoảng 05/01/2024\n" \
              "- Tỷ lệ nhãn dương: 1.473% (5,402 kho lưu trữ)\n" \
              "- Mục đích: Huấn luyện mô hình và xác định ngưỡng phân vị top 1% (ngưỡng 2 sao)."
    p1.font.size = Pt(11.5)
    p1.font.color.rgb = C_INK

    add_card(s10, 6.78, 4.1, 5.75, 2.6, "Tập Kiểm Định Độc Lập (30% thời gian sau)", border_color=C_GOLD)
    tb2 = s10.shapes.add_textbox(Inches(6.98), Inches(4.7), Inches(5.35), Inches(1.9))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = "- Quy mô: 157,224 kho lưu trữ độc lập hoàn toàn\n" \
              "- Thời gian tạo lập: Khoảng 05/01/2024 đến 07/01/2024\n" \
              "- Tỷ lệ nhãn dương: 1.857% (2,919 kho lưu trữ nổi bật thực tế)\n" \
              "- Mục đích: Đo kiểm khách quan các chỉ số PR-AUC, ROC-AUC, RMSE, MAE, R² và nghiên cứu loại trừ."
    p2.font.size = Pt(11.5)
    p2.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 11: ĐÁNH GIÁ MÔ HÌNH HỒI QUY VÀ PHÂN LOẠI (CÓ BIỂU ĐỒ)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_bg(s11)
    add_header(s11, "10. Kết Quả Thực Nghiệm So Với Mô Hình Cơ Sở")
    add_footer(s11, 11)

    # Left Side: 2 Data Tables
    add_card(s11, 0.8, 1.5, 6.2, 2.5, "1. Hiệu Năng Hồi Quy Dự Đoán log(Số sao ngày 30 + 1)")
    tbl_reg_shape = s11.shapes.add_table(4, 4, Inches(0.95), Inches(2.0), Inches(5.9), Inches(1.8))
    treg = tbl_reg_shape.table
    treg.columns[0].width = Inches(2.6)
    treg.columns[1].width = Inches(1.1)
    treg.columns[2].width = Inches(1.1)
    treg.columns[3].width = Inches(1.1)
    for i, h in enumerate(["Kiến Trúc Mô Hình", "RMSE", "MAE", "R²"]):
        cell = treg.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_BLUE
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = C_WHITE

    reg_rows = [
        ("Mô hình cơ sở", "0.1115", "0.0254", "0.8417"),
        ("Random Forest", "0.1124", "0.0251", "0.8391"),
        ("Gradient Boosting (Tối ưu)", "0.1113", "0.0251", "0.8423"),
    ]
    for r_idx, r_data in enumerate(reg_rows):
        for c_idx, val in enumerate(r_data):
            cell = treg.cell(r_idx + 1, c_idx)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 0 else C_LIGHT_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9.5)
                p.font.bold = (r_idx == 2 and c_idx == 3)
                p.font.color.rgb = C_INK

    add_card(s11, 0.8, 4.2, 6.2, 2.7, "2. Hiệu Năng Phân Loại Nhận Diện Top 1% Nổi Bật")
    tbl_cls_shape = s11.shapes.add_table(4, 5, Inches(0.95), Inches(4.7), Inches(5.9), Inches(2.0))
    tcls = tbl_cls_shape.table
    tcls.columns[0].width = Inches(2.3)
    tcls.columns[1].width = Inches(0.9)
    tcls.columns[2].width = Inches(0.9)
    tcls.columns[3].width = Inches(0.9)
    tcls.columns[4].width = Inches(0.9)
    for i, h in enumerate(["Kiến Trúc", "Độ chính xác", "Độ bao phủ", "ROC-AUC", "PR-AUC"]):
        cell = tcls.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_GOLD
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = C_WHITE

    cls_rows = [
        ("Mô hình cơ sở", "1.0000", "0.7386", "0.9369", "0.7878"),
        ("Random Forest", "0.9592", "0.7403", "0.9452", "0.8168"),
        ("Gradient Boosting", "1.0000", "0.7386", "0.9615", "0.8357"),
    ]
    for r_idx, r_data in enumerate(cls_rows):
        for c_idx, val in enumerate(r_data):
            cell = tcls.cell(r_idx + 1, c_idx)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 0 else C_LIGHT_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9.5)
                p.font.bold = (c_idx == 4 and r_idx == 2)
                p.font.color.rgb = C_GREEN if (c_idx == 4 and r_idx == 2) else C_INK

    # Right Side: Comparison Chart
    add_card(s11, 7.2, 1.5, 5.333, 5.4, "Biểu Đồ So Sánh Hiệu Năng Phân Loại", border_color=C_GREEN)
    chart3_path = CHARTS_DIR / "chart_model_comparison.png"
    if chart3_path.exists():
        s11.shapes.add_picture(str(chart3_path), Inches(7.35), Inches(2.1), Inches(5.033), Inches(4.5))

    # =========================================================================
    # SLIDE 12: PHÂN TÍCH LOẠI TRỪ NHÓM ĐẶC TRƯNG (CÓ BIỂU ĐỒ)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_bg(s12)
    add_header(s12, "11. Phân Tích Thực Nghiệm Loại Trừ Nhóm Đặc Trưng")
    add_footer(s12, 12)

    # Left Side: Table & Academic Insights
    add_card(s12, 0.8, 1.5, 5.8, 5.4, "Bảng Thử Nghiệm Lặp Lại 3 Hạt Giống Ngẫu Nhiên")
    tbl_abl_shape = s12.shapes.add_table(6, 3, Inches(0.95), Inches(2.0), Inches(5.5), Inches(2.7))
    tabl = tbl_abl_shape.table
    tabl.columns[0].width = Inches(2.9)
    tabl.columns[1].width = Inches(1.3)
    tabl.columns[2].width = Inches(1.3)
    for i, h in enumerate(["Biến Thể Mô Hình", "Hệ số R² TB", "PR-AUC TB"]):
        cell = tabl.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_PURPLE
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = C_WHITE

    abl_rows = [
        ("Mô hình đầy đủ 14 biến", "0.8432 ± 0.0003", "0.8355 ± 0.0005"),
        ("Bỏ nhóm Lan tỏa sớm", "0.0372 ± 0.0010", "0.0660 ± 0.0010"),
        ("Bỏ nhóm Phát triển mã", "0.8425 ± 0.0003", "0.8300 ± 0.0009"),
        ("Bỏ nhóm Tương tác cộng đồng", "0.8434 ± 0.0001", "0.8350 ± 0.0005"),
        ("Bỏ nhóm Thuộc tính mô tả", "0.8424 ± 0.0003", "0.8320 ± 0.0002"),
    ]
    for r_idx, r_data in enumerate(abl_rows):
        for c_idx, val in enumerate(r_data):
            cell = tabl.cell(r_idx + 1, c_idx)
            cell.text = val
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(255, 235, 235) if r_idx == 1 else (C_WHITE if r_idx % 2 == 0 else C_LIGHT_BG)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(9.5)
                p.font.bold = (r_idx == 0 or r_idx == 1)
                p.font.color.rgb = RGBColor(190, 0, 0) if r_idx == 1 else C_INK

    tb_abl_note = s12.shapes.add_textbox(Inches(0.95), Inches(4.8), Inches(5.5), Inches(1.9))
    tf_an = tb_abl_note.text_frame
    tf_an.word_wrap = True
    p = tf_an.paragraphs[0]
    p.text = "- Kết luận 1: Tín hiệu lan tỏa sao 7 ngày đầu là điều kiện sống còn. Thiếu nó, PR-AUC sụp đổ 92% (từ 0.8355 về 0.0660).\n" \
             "- Kết luận 2: Nhóm phát triển mã và mô tả đóng vai trò phân định ở vùng cận biên (+4.8% PR-AUC so với cơ sở)."
    p.font.size = Pt(10)
    p.font.color.rgb = C_INK

    # Right Side: Ablation Chart
    add_card(s12, 6.8, 1.5, 5.733, 5.4, "Biểu Đồ Suy Giảm Hiệu Năng Loại Trừ", border_color=C_PURPLE)
    chart4_path = CHARTS_DIR / "chart_ablation.png"
    if chart4_path.exists():
        s12.shapes.add_picture(str(chart4_path), Inches(6.95), Inches(2.1), Inches(5.433), Inches(4.5))

    # =========================================================================
    # SLIDE 13: HỆ THỐNG BẢNG ĐIỀU KHIỂN HỖ TRỢ QUYẾT ĐỊNH
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_bg(s13)
    add_header(s13, "12. Hệ Thống Bảng Điều Khiển Hỗ Trợ Quyết Định")
    add_footer(s13, 13)

    app_tabs = [
        ("PHÂN HỆ 1: KHẢO SÁT DỮ LIỆU", 
         "- Chỉ số điều hành thời gian thực của 524,078 kho lưu trữ\n"
         "- Phân phối lũy thừa số sao và phân loại tỷ lệ nổi bật theo ngôn ngữ\n"
         "- Ma trận tương quan Spearman đa biến giữa 14 đặc trưng.", C_BLUE),
        ("PHÂN HỆ 2: SUY LUẬN VÀ GIẢI THÍCH", 
         "- 3 kịch bản chuẩn hóa dựa trên trung vị (Dự án cá nhân, Khởi đầu khá, Bùng nổ)\n"
         "- Đo lường xác suất nổi bật bằng đồng hồ đo trực quan\n"
         "- Biểu đồ đóng góp đặc trưng giải thích cơ chế tăng giảm dự đoán.", C_GOLD),
        ("PHÂN HỆ 3: THẨM ĐỊNH MÔ HÌNH", 
         "- Đối chiếu tự động mô hình học máy với mô hình cơ sở\n"
         "- Biểu diễn trực quan độ quan trọng của từng đặc trưng\n"
         "- Trực quan hóa suy giảm hiệu năng từ ma trận loại trừ đặc trưng.", C_GREEN),
        ("PHÂN HỆ 4 VÀ 5: HIỆU NĂNG VÀ KIẾN TRÚC", 
         "- Biểu đồ đo kiểm tốc độ đọc Parquet so với JSON (tăng tốc 231 lần)\n"
         "- Khả năng mở rộng đa luồng từ 1 lõi đến 4 lõi\n"
         "- Sơ đồ dòng dữ liệu Medallion và từ điển định nghĩa thực thể chuẩn hóa.", C_PURPLE),
    ]

    for idx, (ttitle, tbody, color) in enumerate(app_tabs):
        left = 0.8 + (idx % 2) * 5.95
        top = 1.6 + (idx // 2) * 2.65
        add_card(s13, left, top, 5.75, 2.45, ttitle, border_color=color)
        tb = s13.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.65), Inches(5.35), Inches(1.7))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tbody
        p.font.size = Pt(11.5)
        p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 14: MINH CHỨNG THỰC THI SPARK UI
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_bg(s14)
    add_header(s14, "13. Minh Chứng Thực Thi Điện Toán Phân Tán Trên Spark")
    add_footer(s14, 14)

    img_dag = ASSETS_DIR / "Spark_DAG_Visualization.png"
    img_stages = ASSETS_DIR / "Spark_Stages_Timeline.png"
    img_exec = ASSETS_DIR / "Spark_Executors_Storage.png"

    col_w = 3.75
    if img_dag.exists():
        add_card(s14, 0.8, 1.6, col_w, 5.1, "1. Đồ Thị Luồng Xử Lý Phân Tán DAG")
        s14.shapes.add_picture(str(img_dag), Inches(0.9), Inches(2.2), Inches(3.55), Inches(4.3))

    if img_stages.exists():
        add_card(s14, 4.79, 1.6, col_w, 5.1, "2. Tiến Trình Thực Thi Các Giai Đoạn")
        s14.shapes.add_picture(str(img_stages), Inches(4.89), Inches(2.2), Inches(3.55), Inches(4.3))

    if img_exec.exists():
        add_card(s14, 8.78, 1.6, col_w, 5.1, "3. Quản Lý Bộ Nhớ Và Tiến Trình Thực Thi")
        s14.shapes.add_picture(str(img_exec), Inches(8.88), Inches(2.2), Inches(3.55), Inches(4.3))

    # =========================================================================
    # SLIDE 15: NÂNG CẤP XỬ LÝ DÒNG VÀ KIỂM TOÁN CHẤT LƯỢNG DỮ LIỆU
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_bg(s15)
    add_header(s15, "14. Nâng Cấp Kỹ Nghệ Dữ Liệu: Xử Lý Dòng Và Kiểm Toán Chất Lượng")
    add_footer(s15, 15)

    add_card(s15, 0.8, 1.6, 5.75, 5.1, "Xử Lý Dòng Thời Gian Thực Với Spark", border_color=C_BLUE)
    tb_st = s15.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(5.35), Inches(4.3))
    tf_st = tb_st.text_frame
    tf_st.word_wrap = True
    p = tf_st.paragraphs[0]
    p.text = "- Kiến trúc xử lý dòng sự kiện thời gian thực:\nMô phỏng dòng sự kiện đổ về liên tục theo cơ chế mẻ vi mô (2,000 sự kiện mỗi mẻ) kết hợp cửa sổ trượt theo thời gian phát sinh sự kiện.\n\n" \
             "- Cơ chế kiểm soát độ trễ dữ liệu mạng:\nThiết lập ngưỡng đánh dấu thời gian 10 phút để loại bỏ sự kiện đến trễ ngoài phạm vi, bảo đảm tính nhất quán của trạng thái tích lũy.\n\n" \
             "- Hiệu năng đo được trên thực nghiệm:\n" \
             "  - Thông lượng xử lý trung bình: xấp xỉ 28,000 sự kiện mỗi giây\n" \
             "  - Lọc nhiễu tự động hóa: Loại bỏ 17.2% sự kiện bot trong luồng\n" \
             "  - Thời gian xử lý mỗi mẻ: chỉ từ 0.05 đến 0.07 giây."
    p.font.size = Pt(11)
    p.font.color.rgb = C_INK

    add_card(s15, 6.78, 1.6, 5.75, 5.1, "Cổng Kiểm Toán Chất Lượng Dữ Liệu", border_color=C_GREEN)
    tb_dq = s15.shapes.add_textbox(Inches(6.98), Inches(2.2), Inches(5.35), Inches(4.3))
    tf_dq = tb_dq.text_frame
    tf_dq.word_wrap = True
    p = tf_dq.paragraphs[0]
    p.text = "- Chuẩn hóa kiểm định dữ liệu giữa tầng Bạc và tầng Vàng:\nTự động hóa 5 quy tắc kiểm toán toàn vẹn trước khi nạp vào kho đặc trưng phục vụ học máy:\n\n" \
             "  Quy tắc 1: Đơn điệu sao ngày 30 >= ngày 7: 100% đạt chuẩn (0 bản ghi vi phạm)\n" \
             "  Quy tắc 2: Ràng buộc không âm trên các biến đếm: 100% đạt chuẩn\n" \
             "  Quy tắc 3: Toàn vẹn mốc thời gian tạo lập: 100% đạt chuẩn\n" \
             "  Quy tắc 4: Giám sát tỷ lệ thiếu ngôn ngữ: 96.2% (phù hợp đặc thù nguồn dữ liệu)\n" \
             "  Quy tắc 5: Độc nhất thực thể mã kho lưu trữ: 100% đạt chuẩn\n\n" \
             "- Báo cáo kiểm toán tự động xuất dưới dạng tệp dữ liệu cấu trúc phục vụ quản trị và kiểm tra chất lượng dữ liệu."
    p.font.size = Pt(11)
    p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 16: BIỂU ĐỒ SỐNG CÒN VÀ MẠNG LƯỚI PAGERANK (MỚI BỔ SUNG BIỂU ĐỒ)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    add_bg(s16)
    add_header(s16, "15. Biểu Đồ Phân Tích Sống Còn Và Mạng Lưới PageRank")
    add_footer(s16, 16)

    add_card(s16, 0.8, 1.6, 5.75, 5.1, "Đường Cong Duy Trì Tương Tác Qua Các Tuần", border_color=C_GOLD)
    chart5_path = CHARTS_DIR / "chart_survival.png"
    if chart5_path.exists():
        s16.shapes.add_picture(str(chart5_path), Inches(0.9), Inches(2.2), Inches(5.55), Inches(4.3))

    add_card(s16, 6.78, 1.6, 5.75, 5.1, "Top Kho Lưu Trữ Có Điểm PageRank Cao Nhất", border_color=C_PURPLE)
    chart6_path = CHARTS_DIR / "chart_pagerank.png"
    if chart6_path.exists():
        s16.shapes.add_picture(str(chart6_path), Inches(6.88), Inches(2.2), Inches(5.55), Inches(4.3))

    # =========================================================================
    # SLIDE 17: ĐÁNH GIÁ MỐI ĐE DỌA ĐẾN TÍNH HỢP LỆ
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    add_bg(s17)
    add_header(s17, "16. Đánh Giá Mối Đe Dọa Đến Tính Hợp Lệ")
    add_footer(s17, 17)

    threats = [
        ("Tính Hợp Lệ Về Mặt Cấu Trúc", 
         "- Thước đo mức độ phổ biến:\nSố lượt gắn sao được sử dụng làm biến đại diện cho độ phổ biến. Mặc dù là thước đo chuẩn mực trong nghiên cứu thực nghiệm phần mềm, số sao không phản ánh hoàn toàn chất lượng kỹ thuật nội tại của mã nguồn.\n\n"
         "- Bộ lọc tài khoản tự động:\nBiểu thức chính quy có thể bỏ sót một tỷ lệ nhỏ bot không sử dụng tiền tố hoặc hậu tố tiêu chuẩn.", C_BLUE),
        ("Tính Hợp Lệ Về Mặt Nội Tại", 
         "- Khung thời gian cố định:\nĐoàn hệ nghiên cứu được quan sát trong tuần đầu tháng 1/2024. Giai đoạn đầu năm có thể chịu ảnh hưởng từ chu kỳ nghỉ lễ, làm giảm nhẹ tần suất đẩy mã nguồn của các tổ chức doanh nghiệp lớn.\n\n"
         "- Độ trễ ghi nhận sự kiện:\nHành động gắn sao hoặc báo cáo vấn đề có thể có độ trễ nhất định tùy thuộc vào múi giờ của người dùng toàn cầu.", C_GOLD),
        ("Tính Hợp Lệ Về Mặt Bên Ngoài", 
         "- Khả năng tổng quát hóa kết quả:\nNghiên cứu tập trung trên các kho lưu trữ công khai của GitHub.\n\n"
         "- Sự khác biệt môi trường doanh nghiệp:\nCác dự án lưu trữ nội bộ doanh nghiệp có chu kỳ phát triển và văn hóa làm việc khác biệt, không thể áp dụng máy móc quy luật này.", C_PURPLE),
    ]

    for idx, (ttitle, tbody, color) in enumerate(threats):
        left = 0.8 + idx * 3.98
        add_card(s17, left, 1.6, 3.75, 5.1, ttitle, border_color=color)
        tb = s17.shapes.add_textbox(Inches(left + 0.2), Inches(2.2), Inches(3.35), Inches(4.3))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = tbody
        p.font.size = Pt(11)
        p.font.color.rgb = C_INK

    # =========================================================================
    # SLIDE 18: KẾT LUẬN VÀ ĐÓNG GÓP
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    add_bg(s18)
    add_header(s18, "17. Kết Luận Và Đóng Góp Chính Của Đề Tài")
    add_footer(s18, 18)

    contribs = [
        ("1. Khung Xử Lý Medallion Cho Dữ Liệu Lớn", 
         "Xây dựng thành công quy trình xử lý chuẩn hóa từ tầng Đồng (78.4 GB nén) sang tầng Bạc (0.90 GB Parquet) và tầng Vàng (524,078 kho lưu trữ). Khử sạch 5.26 triệu sự kiện bot (17.2%) và tăng tốc độ đọc I/O gấp 231 lần.", C_BLUE),
        ("2. Giao Thức Chống Rò Rỉ Thời Gian Nghiêm Ngặt", 
         "Thiết lập ranh giới quan sát 7 ngày và phân tách đoàn hệ theo thứ tự thời gian đơn điệu (70% huấn luyện, 30% kiểm định độc lập), loại trừ hoàn toàn sai lệch nhìn trước tương lai.", C_GOLD),
        ("3. Đột Phá Năng Lực Dự Báo Với PR-AUC Đạt 0.836", 
         "Chứng minh tính ưu việt của chỉ số PR-AUC so với ROC-AUC dưới phân phối nhãn lệch nặng (chỉ 1.85% mẫu dương). Mô hình Gradient Boosting đạt PR-AUC 0.836, vượt trội 4.8% so với mô hình cơ sở.", C_GREEN),
        ("4. Bằng Chứng Thực Nghiệm Từ Nghiên Cứu Loại Trừ", 
         "Chứng minh định lượng rằng tốc độ lan tỏa sao trong 7 ngày đầu là điều kiện sống còn (thiếu nhóm này hệ số R² sụp đổ về 0.037), trong khi các biến mã nguồn và mô tả mang tính quyết định ở vùng cận biên.", C_PURPLE),
        ("5. Mở Rộng Toàn Diện Về Kỹ Nghệ Dữ Liệu Và Triển Khai", 
         "Hiện thực hóa xử lý dòng với Spark, cổng kiểm toán chất lượng dữ liệu, đồ thị mạng lưới PageRank, phân tích sống còn, công cụ tra cứu kho lưu trữ trực tiếp và dịch vụ API container.", RGBColor(190, 40, 40)),
    ]

    for idx, (ctitle, cdesc, color) in enumerate(contribs):
        top = 1.6 + idx * 1.05
        add_card(s18, 0.8, top, 11.733, 0.95, border_color=color)
        tb = s18.shapes.add_textbox(Inches(1.0), Inches(top + 0.1), Inches(11.333), Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = ctitle
        p0.font.size = Pt(12)
        p0.font.bold = True
        p0.font.color.rgb = color

        p1 = tf.add_paragraph()
        p1.text = cdesc
        p1.font.size = Pt(10.5)
        p1.font.color.rgb = C_INK
        p1.space_before = Pt(3)

    # =========================================================================
    # SLIDE 19: HỎI VÀ ĐÁP
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    add_bg(s19, C_DARK_BG)

    accent_end = s19.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.12))
    accent_end.fill.solid()
    accent_end.fill.fore_color.rgb = C_GOLD
    accent_end.line.fill.background()

    tb_qa = s19.shapes.add_textbox(Inches(1.5), Inches(2.2), Inches(10.333), Inches(3.2))
    tf = tb_qa.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "CẢM ƠN THẦY CÔ VÀ HỘI ĐỒNG ĐÃ LẮNG NGHE"
    p0.font.size = Pt(28)
    p0.font.bold = True
    p0.font.color.rgb = C_WHITE
    p0.alignment = PP_ALIGN.CENTER

    p1 = tf.add_paragraph()
    p1.text = "PHẦN HỎI VÀ ĐÁP"
    p1.font.size = Pt(20)
    p1.font.bold = True
    p1.font.color.rgb = C_GOLD
    p1.alignment = PP_ALIGN.CENTER
    p1.space_before = Pt(16)

    p2 = tf.add_paragraph()
    p2.text = "Đồ án: Động lực học độ phổ biến kho lưu trữ GitHub | Bảng điều khiển phân tích trực quan và dịch vụ API đã sẵn sàng trình chiếu trực tiếp."
    p2.font.size = Pt(12)
    p2.font.color.rgb = C_MUTED
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(24)

    # Lưu file
    prs.save(OUTPUT_PATH_LOCAL)
    print(f"[THÀNH CÔNG] Đã lưu file PPTX tại workspace:\n{OUTPUT_PATH_LOCAL}")
    try:
        prs.save(OUTPUT_PATH_PARENT)
        print(f"[THÀNH CÔNG] Đã lưu file PPTX tại thư mục DOAN:\n{OUTPUT_PATH_PARENT}")
    except Exception as e:
        print(f"[LƯU Ý] Không thể ghi ra thư mục cha (sẽ copy bằng lệnh ngoài sandbox): {e}")


if __name__ == "__main__":
    create_presentation()
