from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "presentation.pdf"


def register_fonts() -> tuple[str, str]:
    regular = Path("C:/Windows/Fonts/tahoma.ttf")
    bold = Path("C:/Windows/Fonts/tahomabd.ttf")
    if regular.exists():
        pdfmetrics.registerFont(TTFont("ThaiBody", str(regular)))
    else:
        pdfmetrics.registerFont(TTFont("ThaiBody", "Helvetica"))
    if bold.exists():
        pdfmetrics.registerFont(TTFont("ThaiBold", str(bold)))
    else:
        pdfmetrics.registerFont(TTFont("ThaiBold", "Helvetica-Bold"))
    return "ThaiBody", "ThaiBold"


FONT, FONT_BOLD = register_fonts()


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleThai",
            parent=base["Title"],
            fontName=FONT_BOLD,
            fontSize=26,
            leading=34,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=10,
            alignment=TA_LEFT,
        ),
        "subtitle": ParagraphStyle(
            "SubtitleThai",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=13,
            leading=22,
            textColor=colors.HexColor("#334155"),
            spaceAfter=18,
        ),
        "h1": ParagraphStyle(
            "Heading1Thai",
            parent=base["Heading1"],
            fontName=FONT_BOLD,
            fontSize=18,
            leading=26,
            textColor=colors.HexColor("#166534"),
            spaceBefore=8,
            spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "Heading2Thai",
            parent=base["Heading2"],
            fontName=FONT_BOLD,
            fontSize=13,
            leading=20,
            textColor=colors.HexColor("#0f172a"),
            spaceBefore=8,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "BodyThai",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=10.5,
            leading=18,
            textColor=colors.HexColor("#1f2937"),
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "BulletThai",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=10.2,
            leading=17,
            leftIndent=14,
            firstLineIndent=-8,
            textColor=colors.HexColor("#1f2937"),
            spaceAfter=4,
        ),
        "callout": ParagraphStyle(
            "CalloutThai",
            parent=base["BodyText"],
            fontName=FONT_BOLD,
            fontSize=11,
            leading=18,
            textColor=colors.HexColor("#065f46"),
            backColor=colors.HexColor("#ecfdf5"),
            borderColor=colors.HexColor("#bbf7d0"),
            borderWidth=0.6,
            borderPadding=8,
            spaceBefore=6,
            spaceAfter=10,
        ),
        "small": ParagraphStyle(
            "SmallThai",
            parent=base["BodyText"],
            fontName=FONT,
            fontSize=8.8,
            leading=14,
            textColor=colors.HexColor("#64748b"),
        ),
    }


S = styles()


def p(text: str, style: str = "body"):
    return Paragraph(text.replace("\n", "<br/>"), S[style])


def bullets(items: list[str]):
    story = []
    for item in items:
        story.append(p(f"- {item}", "bullet"))
    return story


def section(title: str, paragraphs: list[str], bullet_items: list[str] | None = None):
    story = [p(title, "h1")]
    for paragraph in paragraphs:
        story.append(p(paragraph))
    if bullet_items:
        story.extend(bullets(bullet_items))
    story.append(Spacer(1, 0.15 * cm))
    return story


def page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(1.7 * cm, 1.1 * cm, "Urban Green Planning AI - Prototype Presentation")
    canvas.drawRightString(A4[0] - 1.7 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build():
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.7 * cm,
        title="Urban Green Planning AI Presentation",
        author="Urban Green Planning AI Team",
    )

    story = [
        p("Urban Green Planning AI", "title"),
        p("บทนำเสนอ Prototype: AI-Powered Urban Tree Planning and Climate Resilience Platform", "subtitle"),
        p(
            "เอกสารนี้เป็นสคริปต์สำหรับนำเสนอระบบต้นแบบที่เชื่อมข้อมูล GIS ในเครื่อง "
            "ให้ผู้ใช้เลือกพื้นที่ศึกษา คำนวณพื้นที่สีเขียวจาก GeoTIFF pixel จริง "
            "และแสดงผลด้าน climate resilience ผ่าน dashboard แบบ interactive",
            "callout",
        ),
        p("เป้าหมายการนำเสนอ", "h1"),
        *bullets(
            [
                "อธิบายปัญหา Urban Heat Island และความจำเป็นของ urban green planning",
                "แสดงให้เห็นว่าระบบเชื่อม local GIS dataset ได้จริง",
                "สาธิตการเลือกพื้นที่ วิเคราะห์ green coverage และดูผลบน dashboard",
                "อธิบายว่าส่วนใดเป็นค่าจริงจาก raster และส่วนใดเป็น estimation model",
                "ชี้ให้เห็น roadmap สำหรับต่อยอดเป็นระบบ GIS/GeoAI ที่สมบูรณ์ขึ้น",
            ]
        ),
        Spacer(1, 0.3 * cm),
        p("One-minute opening script", "h1"),
        p(
            "สวัสดีครับ/ค่ะ วันนี้เราขอนำเสนอ Urban Green Planning AI "
            "ซึ่งเป็นต้นแบบแพลตฟอร์มช่วยวางแผนพื้นที่สีเขียวในเมือง โดยใช้ข้อมูลดาวเทียม "
            "และข้อมูล GIS เพื่อช่วยตอบคำถามว่า พื้นที่ไหนควรปลูกต้นไม้เพิ่ม "
            "พื้นที่ไหนมีความเสี่ยง Urban Heat Island และถ้าปลูกต้นไม้เพิ่มจะเกิดประโยชน์ด้านสิ่งแวดล้อมอย่างไร",
        ),
        p(
            "จุดเด่นของ prototype นี้คือไม่ได้เป็น dashboard mock อย่างเดียว "
            "แต่ backend สามารถ scan local GeoTIFF/Shapefile จากเครื่อง ตรวจ coverage ของ raster "
            "และคำนวณ green coverage จาก pixel จริงได้แล้ว จากนั้นระบบนำผลไปใช้ประเมิน heat risk, "
            "carbon potential, tree recommendation และ scenario simulation",
        ),
        PageBreak(),
    ]

    story.extend(
        section(
            "ปัญหาที่ระบบต้องการแก้",
            [
                "เมืองสมัยใหม่เผชิญปัญหา Urban Heat Island หรือปรากฏการณ์เกาะความร้อนในเมือง "
                "ซึ่งเกิดจากพื้นผิวคอนกรีต ถนน อาคาร และพื้นที่สีเขียวที่ไม่เพียงพอ "
                "ผลกระทบคืออุณหภูมิสูงขึ้น คุณภาพอากาศแย่ลง และความเสี่ยงต่อสุขภาพของประชาชนเพิ่มขึ้น",
                "Urban Green Planning AI ถูกออกแบบเป็น decision-support platform "
                "สำหรับช่วย urban planners วิเคราะห์พื้นที่สีเขียว ประเมินความเสี่ยงความร้อน "
                "และวางแผนการปลูกต้นไม้อย่างมีข้อมูลรองรับ",
            ],
            [
                "Where should we plant trees?",
                "Which areas have insufficient green coverage?",
                "Which areas may suffer from heat risk?",
                "What benefits could planting scenarios provide?",
            ],
        )
    )

    story.extend(
        section(
            "Prototype Pipeline Workflow",
            [
                "workflow ของระบบเริ่มจากข้อมูล GIS ในเครื่อง แล้วไหลผ่าน backend analysis pipeline "
                "ก่อนส่งผลกลับไปยัง dashboard ให้ผู้ใช้เข้าใจได้ภายในเวลาไม่เกินหนึ่งนาที",
            ],
        )
    )

    workflow_rows = [
        ["Step", "Process", "Output"],
        ["1", "Local dataset discovery", "รายการ GeoTIFF/Shapefile/GeoJSON/CSV"],
        ["2", "User selects study area", "Polygon GeoJSON"],
        ["3", "Raster coverage check", "รู้ว่า raster ใดทับพื้นที่ที่เลือก"],
        ["4", "Clip raster pixels", "pixel เฉพาะใน polygon"],
        ["5", "NDVI / vegetation proxy", "Green Cover %, Green Score"],
        ["6", "Derived heat + carbon + trees", "Heat Score, Carbon, Recommended Trees"],
        ["7", "Dashboard visualization", "KPI cards, map layers, scenario chart"],
    ]
    table = Table(workflow_rows, colWidths=[1.3 * cm, 6.1 * cm, 8.5 * cm])
    table.setStyle(
        TableStyle(
            [
                ("FONT", (0, 0), (-1, -1), FONT),
                ("FONT", (0, 0), (-1, 0), FONT_BOLD),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("LEADING", (0, 0), (-1, -1), 12),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dcfce7")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#14532d")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.extend([table, Spacer(1, 0.25 * cm), PageBreak()])

    component_sections = [
        (
            "Frontend / Dashboard",
            [
                "Frontend ใช้ Next.js, TypeScript, TailwindCSS, MapLibre GL, Mapbox GL Draw, Recharts และ Lucide Icons "
                "ทำหน้าที่เป็น dashboard ที่ผู้ใช้โต้ตอบได้จริง",
                "ผู้ใช้สามารถดูแผนที่ ค้นหาเมือง วาดหรือเลือก polygon เปิด/ปิด green และ heat layer "
                "จากนั้นกด Analyze เพื่อเรียก backend API",
            ],
            [
                "แสดง Green Score, Heat Score, Green Cover %, Carbon Potential",
                "แสดง Recommended Trees และ Scenario Simulation",
                "แสดง Analysis Source เพื่อบอกว่าใช้ local-real, local-derived หรือ demo",
            ],
        ),
        (
            "Backend API",
            [
                "Backend ใช้ FastAPI, Pydantic และ Uvicorn ทำหน้าที่รับ polygon จาก frontend "
                "แล้วประมวลผล geospatial analysis และ model estimation",
                "API หลักประกอบด้วย /api/datasets, /api/analysis, /api/recommendations/trees และ /api/simulations",
            ],
            [
                "scan local dataset แบบ recursive โดยไม่ hardcode filename",
                "ส่งผลลัพธ์กลับเป็น JSON ที่ frontend ใช้แสดง dashboard",
                "แยก data_quality เพื่อความโปร่งใสของผลวิเคราะห์",
            ],
        ),
        (
            "Real Raster Green Coverage Analysis",
            [
                "ส่วน GIS หลักใช้ Rasterio, NumPy, Shapely, rasterio.mask และ rasterio.warp "
                "เพื่ออ่าน GeoTIFF จริง ตรวจ CRS/bounds และ clip raster ตาม polygon",
                "เมื่อ raster ทับพื้นที่ที่ user เลือก ระบบจะอ่าน pixel values และคำนวณ vegetation coverage "
                "จาก NDVI หรือ visible-green proxy",
            ],
            [
                "NDVI = (NIR - Red) / (NIR + Red)",
                "threshold ปัจจุบันคือ NDVI > 0.30",
                "ถ้าคำนวณจาก pixel จริงได้ จะคืน data_quality = local-real",
            ],
        ),
        (
            "Heat, Carbon, Tree Recommendation, Simulator",
            [
                "Heat Score ตอนนี้ยังเป็น derived model จาก green coverage ไม่ใช่ thermal/LST measurement จริง "
                "โดยแนวคิดคือพื้นที่สีเขียวน้อยจะมี heat risk สูง",
                "Carbon Potential คำนวณจากจำนวนต้นไม้และค่าเฉลี่ย CO2 absorption ของ tree catalog "
                "ส่วน tree recommendation เป็น rule-based catalog สำหรับ demo",
            ],
            [
                "Recommended species: Yang Na, Pradu, Makha, Inthanin",
                "Scenarios: Do Nothing, Plant 500, Plant 1000, Plant 5000 Trees",
                "ผล simulator เป็น planning estimate สำหรับสื่อสารผลกระทบเบื้องต้น",
            ],
        ),
    ]

    for title, paragraphs, points in component_sections:
        story.extend(section(title, paragraphs, points))

    story.append(PageBreak())

    story.extend(
        section(
            "Demo Script: วิธีสาธิตระบบ",
            [
                "เริ่มจากเปิดหน้าเว็บที่ http://127.0.0.1:3000 หรือ http://localhost:3000 "
                "จากนั้นชี้ให้เห็นว่าระบบ detect local GIS datasets ได้ เช่น 8 local GIS datasets detected",
            ],
            [
                "Step 1: แสดงแผนที่และพื้นที่ polygon ที่เลือก",
                "Step 2: กด Analyze เพื่อส่ง polygon ไป backend",
                "Step 3: อธิบาย Green Cover และ Green Score ว่ามาจาก raster pixel จริงเมื่อขึ้น local-real",
                "Step 4: อธิบาย Heat Score ว่าเป็น derived heat-risk estimate",
                "Step 5: อธิบาย Carbon Potential และ Recommended Trees",
                "Step 6: เลื่อนลงไปยัง Scenario Simulator เพื่ออธิบายผลของการปลูกต้นไม้ 500, 1000, 5000 ต้น",
            ],
        )
    )

    story.extend(
        section(
            "ประเด็นสำคัญที่ควรพูดตอนนำเสนอ",
            [
                "Prototype นี้ควรสื่อสารอย่างตรงไปตรงมาว่า green coverage เริ่มคำนวณจาก GeoTIFF pixel จริงแล้ว "
                "แต่ heat score, carbon และ scenario ยังเป็น estimation model สำหรับ prototype",
            ],
            [
                "จุดแข็ง: เชื่อม local GIS data ได้จริง ไม่ใช่ mock dashboard ทั้งหมด",
                "จุดแข็ง: มี data_quality และ used_datasets เพื่อบอกที่มาของผลวิเคราะห์",
                "ข้อจำกัด: ยังต้องเพิ่ม thermal/LST raster ถ้าต้องการ heat measurement จริง",
                "ข้อจำกัด: ยังต้อง calibrate band mapping และ model coefficients ก่อนใช้เชิงนโยบายจริง",
            ],
        )
    )

    story.extend(
        section(
            "Roadmap การต่อยอด",
            [
                "หลังจาก prototype นี้ ขั้นต่อไปคือทำให้ระบบมีความน่าเชื่อถือเชิงวิชาการและ production มากขึ้น "
                "โดยเพิ่ม dataset coverage logic, real heat analysis และ persistence layer",
            ],
            [
                "เพิ่มจังหวัด/พื้นที่ศึกษาอื่นด้วย dataset ที่มี bounds ครอบคลุมจริง",
                "เพิ่ม province boundary layer เพื่อบอกว่าข้อมูล raster ครอบคลุมจังหวัดใด",
                "เพิ่ม thermal/LST raster สำหรับ surface temperature analysis",
                "บันทึก study area และ analysis results ลง PostGIS",
                "ปรับ recommendation engine ให้ใช้ข้อมูล site-specific เช่น soil, road width, flood risk และ maintenance capacity",
            ],
        )
    )

    story.append(p("Closing Script", "h1"))
    story.append(
        p(
            "สรุปแล้ว Urban Green Planning AI เป็น prototype ที่แสดงให้เห็นว่า urban planning "
            "สามารถใช้ geospatial data และ AI-style decision support ช่วยตัดสินใจได้อย่างเป็นระบบ "
            "โดยระบบสามารถเชื่อม local dataset วิเคราะห์พื้นที่สีเขียวจาก raster จริง "
            "และแปลงผลให้เข้าใจง่ายผ่าน dashboard เพื่อสนับสนุนการวางแผนเมืองที่ยืดหยุ่นต่อสภาพภูมิอากาศมากขึ้น",
            "callout",
        )
    )

    story.append(Spacer(1, 0.2 * cm))
    story.append(p("Q&A Preparation", "h1"))
    qa_rows = [
        ["คำถาม", "คำตอบแนะนำ"],
        [
            "ค่าที่แสดงเป็นค่าจริงไหม?",
            "Green coverage สามารถคำนวณจาก GeoTIFF pixel จริงเมื่อ data_quality เป็น local-real แต่ heat/carbon/scenario ยังเป็น estimation model",
        ],
        [
            "ทำไมบางจังหวัดยังใช้ไม่ได้?",
            "เพราะต้องมี raster bounds ครอบคลุมพื้นที่นั้นก่อน ระบบจึงจะวิเคราะห์ local-real ได้",
        ],
        [
            "ใช้ deployment แบบไหน?",
            "Frontend deploy ได้บน Netlify/Vercel ส่วน backend และ PostGIS ควร deploy แยกบน Render/Railway/Fly.io หรือ Docker server",
        ],
        [
            "พร้อมใช้งานจริงหรือยัง?",
            "พร้อมสำหรับ prototype/demo/research showcase แต่ยังต้อง calibrate model และเพิ่ม dataset ก่อนใช้เชิงนโยบายจริง",
        ],
    ]
    qa_table = Table(qa_rows, colWidths=[4.3 * cm, 11.6 * cm])
    qa_table.setStyle(
        TableStyle(
            [
                ("FONT", (0, 0), (-1, -1), FONT),
                ("FONT", (0, 0), (-1, 0), FONT_BOLD),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("LEADING", (0, 0), (-1, -1), 12),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0f2fe")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#075985")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(qa_table)

    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)


if __name__ == "__main__":
    build()
    print(OUTPUT)
