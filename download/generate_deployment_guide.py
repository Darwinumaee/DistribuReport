#!/usr/bin/env python3
"""
Generate deployment guide PDF for DistribuReport project.
All content in Spanish. Font: SimHei (base) + Times New Roman (English terms).
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Preformatted
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

# [symbol][symbol][symbol] Font Registration [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
pdfmetrics.registerFont(TTFont('SimHei', '/usr/share/fonts/truetype/chinese/SimHei.ttf'))
pdfmetrics.registerFont(TTFont('Microsoft YaHei', '/usr/share/fonts/truetype/chinese/msyh.ttf'))
pdfmetrics.registerFont(TTFont('Times New Roman', '/usr/share/fonts/truetype/english/Times-New-Roman.ttf'))
pdfmetrics.registerFont(TTFont('SarasaMonoSC', '/usr/share/fonts/truetype/chinese/SarasaMonoSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'))

registerFontFamily('SimHei', normal='SimHei', bold='SimHei')
registerFontFamily('Microsoft YaHei', normal='Microsoft YaHei', bold='Microsoft YaHei')
registerFontFamily('Times New Roman', normal='Times New Roman', bold='Times New Roman')
registerFontFamily('SarasaMonoSC', normal='SarasaMonoSC', bold='SarasaMonoSC')
registerFontFamily('DejaVuSans', normal='DejaVuSans', bold='DejaVuSans')

# [symbol][symbol][symbol] Colors [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
TABLE_HEADER_COLOR = colors.HexColor('#1F4E79')
TABLE_HEADER_TEXT = colors.white
TABLE_ROW_EVEN = colors.white
TABLE_ROW_ODD = colors.HexColor('#F5F5F5')
ACCENT_BLUE = colors.HexColor('#1F4E79')
ACCENT_LIGHT = colors.HexColor('#D6E4F0')
CODE_BG = colors.HexColor('#F0F0F0')
DARK_TEXT = colors.HexColor('#1A1A1A')

# [symbol][symbol][symbol] Styles [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
cover_title_style = ParagraphStyle(
    name='CoverTitle',
    fontName='SimHei',
    fontSize=36,
    leading=44,
    alignment=TA_CENTER,
    textColor=ACCENT_BLUE,
    spaceAfter=12,
)

cover_subtitle_style = ParagraphStyle(
    name='CoverSubtitle',
    fontName='SimHei',
    fontSize=18,
    leading=26,
    alignment=TA_CENTER,
    textColor=DARK_TEXT,
    spaceAfter=12,
)

cover_info_style = ParagraphStyle(
    name='CoverInfo',
    fontName='SimHei',
    fontSize=14,
    leading=22,
    alignment=TA_CENTER,
    textColor=colors.HexColor('#555555'),
    spaceAfter=8,
)

h1_style = ParagraphStyle(
    name='H1',
    fontName='SimHei',
    fontSize=20,
    leading=28,
    alignment=TA_LEFT,
    textColor=ACCENT_BLUE,
    spaceBefore=18,
    spaceAfter=10,
)

h2_style = ParagraphStyle(
    name='H2',
    fontName='SimHei',
    fontSize=14,
    leading=20,
    alignment=TA_LEFT,
    textColor=ACCENT_BLUE,
    spaceBefore=12,
    spaceAfter=6,
)

body_style = ParagraphStyle(
    name='Body',
    fontName='SimHei',
    fontSize=10.5,
    leading=17,
    alignment=TA_LEFT,
    textColor=DARK_TEXT,
    spaceAfter=6,
    wordWrap='CJK',
)

bullet_style = ParagraphStyle(
    name='Bullet',
    fontName='SimHei',
    fontSize=10.5,
    leading=17,
    alignment=TA_LEFT,
    textColor=DARK_TEXT,
    leftIndent=20,
    spaceAfter=4,
    wordWrap='CJK',
)

numbered_style = ParagraphStyle(
    name='Numbered',
    fontName='SimHei',
    fontSize=10.5,
    leading=17,
    alignment=TA_LEFT,
    textColor=DARK_TEXT,
    leftIndent=20,
    spaceAfter=4,
    wordWrap='CJK',
)

sub_bullet_style = ParagraphStyle(
    name='SubBullet',
    fontName='SimHei',
    fontSize=10,
    leading=16,
    alignment=TA_LEFT,
    textColor=colors.HexColor('#444444'),
    leftIndent=40,
    spaceAfter=3,
    wordWrap='CJK',
)

code_style = ParagraphStyle(
    name='Code',
    fontName='SarasaMonoSC',
    fontSize=8.5,
    leading=13,
    alignment=TA_LEFT,
    textColor=colors.HexColor('#2D2D2D'),
    backColor=CODE_BG,
    leftIndent=10,
    rightIndent=10,
    spaceBefore=4,
    spaceAfter=4,
    borderPadding=(6, 6, 6, 6),
)

table_header_style = ParagraphStyle(
    name='TableHeader',
    fontName='SimHei',
    fontSize=10,
    leading=14,
    textColor=colors.white,
    alignment=TA_CENTER,
    wordWrap='CJK',
)

table_cell_style = ParagraphStyle(
    name='TableCell',
    fontName='SimHei',
    fontSize=9.5,
    leading=14,
    textColor=colors.black,
    alignment=TA_LEFT,
    wordWrap='CJK',
)

table_cell_center = ParagraphStyle(
    name='TableCellCenter',
    fontName='SimHei',
    fontSize=9.5,
    leading=14,
    textColor=colors.black,
    alignment=TA_CENTER,
    wordWrap='CJK',
)

caption_style = ParagraphStyle(
    name='Caption',
    fontName='SimHei',
    fontSize=9,
    leading=13,
    alignment=TA_CENTER,
    textColor=colors.HexColor('#666666'),
    spaceBefore=3,
    spaceAfter=6,
)

ascii_style = ParagraphStyle(
    name='ASCII',
    fontName='SarasaMonoSC',
    fontSize=7.5,
    leading=10.5,
    alignment=TA_LEFT,
    textColor=colors.HexColor('#1A1A1A'),
    backColor=CODE_BG,
    leftIndent=10,
    rightIndent=10,
    spaceBefore=6,
    spaceAfter=6,
)

# [symbol][symbol][symbol] Helper Functions [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
def make_table(data, col_widths, num_header_rows=1):
    """Create a styled table with standard color scheme."""
    t = Table(data, colWidths=col_widths)
    style_cmds = [
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]
    # Header rows
    for r in range(num_header_rows):
        style_cmds.append(('BACKGROUND', (0, r), (-1, r), TABLE_HEADER_COLOR))
        style_cmds.append(('TEXTCOLOR', (0, r), (-1, r), TABLE_HEADER_TEXT))
    # Alternating row colors
    for i in range(num_header_rows, len(data)):
        bg = TABLE_ROW_EVEN if (i - num_header_rows) % 2 == 0 else TABLE_ROW_ODD
        style_cmds.append(('BACKGROUND', (0, i), (-1, i), bg))
    t.setStyle(TableStyle(style_cmds))
    return t


def hr_line():
    """Create a horizontal rule as a thin table."""
    t = Table([['']], colWidths=[16*cm])
    t.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, 0), 1, ACCENT_BLUE),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    return t


# [symbol][symbol][symbol] Build Document [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
OUTPUT_PATH = '/home/z/my-project/download/Guia-Despliegue-DistribuReport.pdf'
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

doc = SimpleDocTemplate(
    OUTPUT_PATH,
    pagesize=A4,
    title='Guia-Despliegue-DistribuReport',
    author='Z.ai',
    creator='Z.ai',
    subject='Guia de despliegue del sistema DistribuReport en Vercel + Supabase',
    leftMargin=2*cm,
    rightMargin=2*cm,
    topMargin=2*cm,
    bottomMargin=2*cm,
)

story = []

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# COVER PAGE
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Spacer(1, 100))
story.append(Paragraph('<b>Guia de Despliegue</b>', cover_title_style))
story.append(Spacer(1, 8))
story.append(Paragraph('<b>DistribuReport</b>', ParagraphStyle(
    name='CoverProjectName',
    fontName='SimHei',
    fontSize=44,
    leading=52,
    alignment=TA_CENTER,
    textColor=ACCENT_BLUE,
)))
story.append(Spacer(1, 36))
story.append(hr_line())
story.append(Spacer(1, 24))
story.append(Paragraph('Sistema Distribuido de Reportes en Tiempo Real', cover_subtitle_style))
story.append(Spacer(1, 48))
story.append(Paragraph('Despliegue en Vercel + Supabase', cover_info_style))
story.append(Spacer(1, 60))
story.append(Paragraph('Abril 2026', cover_info_style))
story.append(PageBreak())

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 1: ARQUITECTURA DEL SISTEMA
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>1. Arquitectura del Sistema</b>', h1_style))
story.append(Spacer(1, 6))
story.append(Paragraph(
    'DistribuReport es un sistema distribuido de reportes en tiempo real que utiliza una '
    'arquitectura moderna basada en servicios en la nube. A continuacion se describen los '
    'componentes principales del sistema:',
    body_style
))
story.append(Spacer(1, 6))

components = [
    ('<b>Frontend:</b> Aplicacion Next.js (React) desplegada en Vercel. '
     'Renderiza la interfaz de usuario y maneja la interaccion directa con los usuarios.'),
    ('<b>Backend:</b> Next.js API Routes desplegadas en Vercel. '
     'Procesa las solicitudes REST, valida datos y gestiona la logica de negocio.'),
    ('<b>Base de Datos:</b> Supabase PostgreSQL (distribuida). '
     'Almacena todos los reportes de forma persistente y permite consultas desde cualquier nodo.'),
    ('<b>Realtime:</b> Supabase Realtime basado en WebSocket (pub/sub). '
     'Propaga los cambios en los reportes a todos los nodos conectados instantaneamente.'),
    ('<b>Presence:</b> Supabase Presence para tracking de nodos conectados. '
     'Permite visualizar en tiempo real cuales nodos estan activos en el sistema.'),
]
for comp in components:
    story.append(Paragraph('- ' + comp, bullet_style))

story.append(Spacer(1, 12))
story.append(Paragraph('<b>Diagrama de Arquitectura</b>', h2_style))
story.append(Spacer(1, 6))

ascii_diagram = (
    '+-----------------------------------------------------------+<br/>'
    '|                     VERCEL (Cloud)                        |<br/>'
    '|                                                           |<br/>'
    '|  +-------------------+      +-------------------------+   |<br/>'
    '|  |   Frontend        |      |   API Routes            |   |<br/>'
    '|  |   Next.js/React   |----->|   (REST endpoints)      |   |<br/>'
    '|  +-------------------+      +------------+------------+   |<br/>'
    '|                                         |                 |<br/>'
    '+-----------------------------------------------------------+<br/>'
    '                                          |<br/>'
    '                                          v<br/>'
    '+-----------------------------------------------------------+<br/>'
    '|                   SUPABASE (Cloud)                         |<br/>'
    '|                                                           |<br/>'
    '|  +-------------------+  +------------------+  +---------+ |<br/>'
    '|  |   PostgreSQL      |  |   Realtime       |  | Presence| |<br/>'
    '|  |   (Base de Datos) |  |   (WebSocket     |  | (Nodos  | |<br/>'
    '|  |                   |  |    pub/sub)      |  |  online)| |<br/>'
    '|  +-------------------+  +------------------+  +---------+ |<br/>'
    '+-----------------------------------------------------------+<br/>'
    '                                          |<br/>'
    '                        WebSocket (Realtime) |<br/>'
    '                                          v<br/>'
    '+-----------------------------------------------------------+<br/>'
    '|              NODOS CLIENTES (8 celulares)                  |<br/>'
    '|                                                           |<br/>'
    '|  [Celular 1] [Celular 2] [Celular 3] ... [Celular 8]     |<br/>'
    '+-----------------------------------------------------------+'
)
story.append(Paragraph(ascii_diagram, ascii_style))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 2: REQUISITOS PREVIOS
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>2. Requisitos Previos</b>', h1_style))
story.append(Spacer(1, 6))
story.append(Paragraph(
    'Antes de comenzar con el despliegue, asegurate de contar con los siguientes elementos:',
    body_style
))
story.append(Spacer(1, 6))

reqs_data = [
    [
        Paragraph('<b>Requisito</b>', table_header_style),
        Paragraph('<b>Donde obtenerlo</b>', table_header_style),
        Paragraph('<b>Costo</b>', table_header_style),
    ],
    [
        Paragraph('Cuenta de GitHub', table_cell_style),
        Paragraph('github.com', table_cell_style),
        Paragraph('Gratis', table_cell_center),
    ],
    [
        Paragraph('Cuenta de Supabase', table_cell_style),
        Paragraph('supabase.com', table_cell_style),
        Paragraph('Gratis (plan free)', table_cell_center),
    ],
    [
        Paragraph('Cuenta de Vercel', table_cell_style),
        Paragraph('vercel.com', table_cell_style),
        Paragraph('Gratis (plan hobby)', table_cell_center),
    ],
    [
        Paragraph('Node.js 18+ instalado', table_cell_style),
        Paragraph('nodejs.org', table_cell_style),
        Paragraph('Gratis', table_cell_center),
    ],
]
story.append(Spacer(1, 18))
story.append(make_table(reqs_data, [6*cm, 6*cm, 4*cm]))
story.append(Spacer(1, 6))
story.append(Paragraph('<b>Tabla 1.</b> Requisitos previos para el despliegue', caption_style))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 3: PASO A PASO - SUPABASE
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>3. Paso a Paso - Configuracion de Supabase</b>', h1_style))
story.append(Spacer(1, 6))

steps_s3 = [
    ('Paso 1: Crear cuenta',
     'Ir a <font name="Times New Roman">supabase.com</font> y crear una cuenta nueva usando '
     'tu correo electronico o una cuenta de GitHub.'),
    ('Paso 2: Crear nuevo proyecto',
     'Hacer clic en "New Project". Configurar:<br/>'
     '- <b>Nombre del proyecto:</b> distribureport<br/>'
     '- <b>Password:</b> Elige una contraseña segura (anotala)<br/>'
     '- <b>Region:</b> Selecciona la region mas cercana a tu ubicacion<br/>'
     '- <b>Plan:</b> Free'),
    ('Paso 3: Esperar la inicializacion',
     'El proyecto tardara entre 1 y 2 minutos en inicializarse. Espera hasta que veas '
     'el panel de control del proyecto.'),
    ('Paso 4: Ejecutar el SQL para crear la tabla',
     'Ir al menu lateral izquierdo y hacer clic en "SQL Editor". '
     'Luego pegar y ejecutar el siguiente codigo SQL:'),
]

for title, desc in steps_s3:
    story.append(Paragraph('<b>' + title + '</b>', h2_style))
    story.append(Paragraph(desc, body_style))
    story.append(Spacer(1, 4))

# SQL Code Block
sql_code = (
    'CREATE TABLE reports (<br/>'
    '&nbsp;&nbsp;id TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,<br/>'
    '&nbsp;&nbsp;titulo TEXT NOT NULL,<br/>'
    '&nbsp;&nbsp;descripcion TEXT NOT NULL,<br/>'
    '&nbsp;&nbsp;tipo TEXT NOT NULL,<br/>'
    '&nbsp;&nbsp;usuario TEXT NOT NULL,<br/>'
    '&nbsp;&nbsp;ubicacion TEXT,<br/>'
    '&nbsp;&nbsp;resuelto BOOLEAN DEFAULT FALSE,<br/>'
    '&nbsp;&nbsp;created_at TIMESTAMPTZ DEFAULT NOW(),<br/>'
    '&nbsp;&nbsp;updated_at TIMESTAMPTZ DEFAULT NOW()<br/>'
    ');<br/><br/>'
    '-- Habilitar Realtime en la tabla<br/>'
    'ALTER PUBLICATION supabase_realtime ADD TABLE reports;<br/><br/>'
    '-- Crear indices para consultas rapidas<br/>'
    'CREATE INDEX idx_reports_created_at ON reports(created_at DESC);<br/>'
    'CREATE INDEX idx_reports_tipo ON reports(tipo);<br/>'
    'CREATE INDEX idx_reports_resuelto ON reports(resuelto);'
)
story.append(Paragraph(sql_code, code_style))
story.append(Spacer(1, 10))

# Step 5
story.append(Paragraph('<b>Paso 5: Copiar las credenciales de la API</b>', h2_style))
story.append(Paragraph(
    'Ir a <b>Settings - API</b> y copiar los siguientes valores:',
    body_style
))
story.append(Paragraph('- <b>Project URL</b> -> Este es el valor de NEXT_PUBLIC_SUPABASE_URL', bullet_style))
story.append(Paragraph('- <b>anon public</b> -> Este es el valor de NEXT_PUBLIC_SUPABASE_ANON_KEY', bullet_style))
story.append(Spacer(1, 6))

# Step 6
story.append(Paragraph('<b>Paso 6: Copiar la URL de conexion a la base de datos</b>', h2_style))
story.append(Paragraph(
    'Ir a <b>Settings - Database - Connection string - URI</b> y copiar la URL de conexion.',
    body_style
))
story.append(Paragraph(
    'Reemplazar <font name="Times New Roman">[YOUR-PASSWORD]</font> con la contraseña '
    'que elegiste al crear el proyecto. Esta es tu <b>DATABASE_URL</b>.',
    body_style
))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 4: CONFIGURAR PROYECTO LOCAL
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>4. Paso a Paso - Configurar el Proyecto Local</b>', h1_style))
story.append(Spacer(1, 6))

story.append(Paragraph('<b>Paso 1: Copiar archivo de variables de entorno</b>', h2_style))
story.append(Paragraph(
    'En la raiz del proyecto, copiar el archivo de ejemplo:<br/>'
    '<font name="SarasaMonoSC">cp .env.example .env.local</font>',
    body_style
))
story.append(Spacer(1, 4))

story.append(Paragraph('<b>Paso 2: Llenar las variables de entorno</b>', h2_style))
story.append(Paragraph(
    'Abrir el archivo <font name="SarasaMonoSC">.env.local</font> y completar las 4 variables '
    'con los valores obtenidos de Supabase:',
    body_style
))
story.append(Spacer(1, 6))

env_data = [
    [
        Paragraph('<b>Variable</b>', table_header_style),
        Paragraph('<b>Valor</b>', table_header_style),
        Paragraph('<b>Origen</b>', table_header_style),
    ],
    [
        Paragraph('NEXT_PUBLIC_SUPABASE_URL', table_cell_style),
        Paragraph('https://xxxxx.supabase.co', table_cell_style),
        Paragraph('Settings - API - Project URL', table_cell_style),
    ],
    [
        Paragraph('NEXT_PUBLIC_SUPABASE_ANON_KEY', table_cell_style),
        Paragraph('eyJhbGciOi...', table_cell_style),
        Paragraph('Settings - API - anon public', table_cell_style),
    ],
    [
        Paragraph('DATABASE_URL', table_cell_style),
        Paragraph('postgresql://postgres:[pass]@...', table_cell_style),
        Paragraph('Settings - Database - Connection string', table_cell_style),
    ],
    [
        Paragraph('DIRECT_URL', table_cell_style),
        Paragraph('(igual a DATABASE_URL)', table_cell_style),
        Paragraph('Mismo valor que DATABASE_URL', table_cell_style),
    ],
]
story.append(Spacer(1, 18))
story.append(make_table(env_data, [5*cm, 5.5*cm, 5.5*cm]))
story.append(Spacer(1, 6))
story.append(Paragraph('<b>Tabla 2.</b> Variables de entorno requeridas', caption_style))
story.append(Spacer(1, 12))

story.append(Paragraph('<b>Paso 3: Sincronizar Prisma con Supabase</b>', h2_style))
story.append(Paragraph(
    'Ejecutar el siguiente comando para conectar Prisma con la base de datos de Supabase:<br/>'
    '<font name="SarasaMonoSC">npx prisma db push</font><br/>'
    'Este comando creara la estructura de tablas definida en '
    '<font name="SarasaMonoSC">schema.prisma</font> directamente en Supabase.',
    body_style
))
story.append(Spacer(1, 4))

story.append(Paragraph('<b>Paso 4: Probar localmente</b>', h2_style))
story.append(Paragraph(
    'Ejecutar el servidor de desarrollo:<br/>'
    '<font name="SarasaMonoSC">npm run dev</font><br/>'
    'Abrir el navegador en <font name="Times New Roman">http://localhost:3000</font> '
    'y verificar que la aplicacion carga correctamente.',
    body_style
))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 5: DESPLIEGUE EN VERCEL
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>5. Paso a Paso - Despliegue en Vercel</b>', h1_style))
story.append(Spacer(1, 6))

story.append(Paragraph('<b>Paso 1: Subir el codigo a GitHub</b>', h2_style))
story.append(Paragraph(
    'Crear un nuevo repositorio en GitHub y subir todo el codigo del proyecto:<br/>'
    '<font name="SarasaMonoSC">git init</font><br/>'
    '<font name="SarasaMonoSC">git add .</font><br/>'
    '<font name="SarasaMonoSC">git commit -m "Inicializar DistribuReport"</font><br/>'
    '<font name="SarasaMonoSC">git remote add origin https://github.com/TU_USUARIO/distribureport.git</font><br/>'
    '<font name="SarasaMonoSC">git push -u origin main</font>',
    body_style
))
story.append(Spacer(1, 4))

story.append(Paragraph('<b>Paso 2: Importar el repositorio en Vercel</b>', h2_style))
story.append(Paragraph(
    'Ir a <font name="Times New Roman">vercel.com</font>, iniciar sesion con la cuenta de GitHub, '
    'y hacer clic en "Add New Project". Seleccionar el repositorio de DistribuReport.',
    body_style
))
story.append(Spacer(1, 4))

story.append(Paragraph('<b>Paso 3: Configurar las variables de entorno en Vercel</b>', h2_style))
story.append(Paragraph(
    'En la seccion "Environment Variables" de Vercel, agregar las 4 variables:',
    body_style
))
story.append(Paragraph('- NEXT_PUBLIC_SUPABASE_URL', bullet_style))
story.append(Paragraph('- NEXT_PUBLIC_SUPABASE_ANON_KEY', bullet_style))
story.append(Paragraph('- DATABASE_URL', bullet_style))
story.append(Paragraph('- DIRECT_URL (igual a DATABASE_URL)', bullet_style))
story.append(Spacer(1, 4))

story.append(Paragraph('<b>Paso 4: Ejecutar el deploy</b>', h2_style))
story.append(Paragraph(
    'Hacer clic en "Deploy". Vercel detecta automaticamente que es un proyecto Next.js '
    'y configura todo. El proceso tarda entre 1 y 3 minutos.',
    body_style
))
story.append(Spacer(1, 4))

story.append(Paragraph('<b>Paso 5: Obtener el URL</b>', h2_style))
story.append(Paragraph(
    'Una vez completado el deploy, Vercel te proporciona un URL como:<br/>'
    '<font name="Times New Roman">https://distribureport-xxxxx.vercel.app</font><br/>'
    'Este es el URL que debes compartir con los 8 alumnos para la demostracion.',
    body_style
))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 6: PROBAR CON LOS 8 CELULARES
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>6. Probar con los 8 Celulares</b>', h1_style))
story.append(Spacer(1, 6))
story.append(Paragraph(
    'Para la demostracion en la exposicion, seguir estos pasos con los 8 celulares de los alumnos:',
    body_style
))
story.append(Spacer(1, 6))

test_steps = [
    'Compartir el URL de Vercel con los 8 alumnos (por WhatsApp, correo, etc.)',
    'Cada alumno abre el link en su celular (navegador Chrome recomendado)',
    'Cada uno selecciona su nombre en la aplicacion (Alumno 1, Alumno 2, ..., Alumno 8)',
    'Crear reportes simultaneamente desde diferentes celulares para probar la concurrencia',
    'Verificar que TODOS los celulares vean los cambios en tiempo real (sincronizacion)',
    'Comprobar que el panel de Presence muestra los 8 nodos conectados',
]
for i, step in enumerate(test_steps, 1):
    story.append(Paragraph(str(i) + '. ' + step, numbered_style))

story.append(Spacer(1, 6))
story.append(Paragraph(
    '<b>Consejo:</b> Asegurate de que todos los celulares tengan conexion a Internet estable. '
    'La sincronizacion en tiempo real funciona mediante WebSockets y requiere una conexion activa.',
    body_style
))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 7: CONCEPTOS DEMOSTRADOS
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>7. Conceptos Demostrados en la Exposicion</b>', h1_style))
story.append(Spacer(1, 6))
story.append(Paragraph(
    'La siguiente tabla muestra los conceptos de sistemas distribuidos que se demuestran '
    'con el proyecto DistribuReport:',
    body_style
))

concepts_data = [
    [
        Paragraph('<b>Concepto</b>', table_header_style),
        Paragraph('<b>Como se demuestra</b>', table_header_style),
    ],
    [
        Paragraph('Arquitectura Cliente-Servidor', table_cell_style),
        Paragraph('API REST (Next.js) separada del frontend React', table_cell_style),
    ],
    [
        Paragraph('Base de Datos Distribuida', table_cell_style),
        Paragraph('Supabase PostgreSQL accesible desde cualquier nodo', table_cell_style),
    ],
    [
        Paragraph('Comunicacion en Tiempo Real', table_cell_style),
        Paragraph('Supabase Realtime (WebSocket pub/sub)', table_cell_style),
    ],
    [
        Paragraph('Concurrencia', table_cell_style),
        Paragraph('8 nodos creando reportes simultaneamente', table_cell_style),
    ],
    [
        Paragraph('Consistencia Eventual', table_cell_style),
        Paragraph('Cambios se propagan a todos los nodos', table_cell_style),
    ],
    [
        Paragraph('Escalabilidad', table_cell_style),
        Paragraph('Vercel escala automaticamente, Supabase maneja miles de conexiones', table_cell_style),
    ],
    [
        Paragraph('Presence', table_cell_style),
        Paragraph('Tracking de nodos conectados en tiempo real', table_cell_style),
    ],
]
story.append(Spacer(1, 18))
story.append(make_table(concepts_data, [5.5*cm, 10.5*cm]))
story.append(Spacer(1, 6))
story.append(Paragraph('<b>Tabla 3.</b> Conceptos de sistemas distribuidos demostrados', caption_style))
story.append(Spacer(1, 18))

# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
# SECTION 8: TROUBLESHOOTING
# [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(Paragraph('<b>8. Solucion de Problemas (Troubleshooting)</b>', h1_style))
story.append(Spacer(1, 6))
story.append(Paragraph(
    'A continuacion se presentan los problemas mas comunes y sus soluciones:',
    body_style
))

ts_data = [
    [
        Paragraph('<b>Problema</b>', table_header_style),
        Paragraph('<b>Causa probable</b>', table_header_style),
        Paragraph('<b>Solucion</b>', table_header_style),
    ],
    [
        Paragraph('"supabaseUrl is required"', table_cell_style),
        Paragraph('Variables de entorno no configuradas', table_cell_style),
        Paragraph('Verificar que las variables NEXT_PUBLIC_SUPABASE_URL y NEXT_PUBLIC_SUPABASE_ANON_KEY esten configuradas correctamente en .env.local y en Vercel', table_cell_style),
    ],
    [
        Paragraph('Los reportes no se sincronizan entre nodos', table_cell_style),
        Paragraph('Realtime no habilitado en la tabla', table_cell_style),
        Paragraph('Ejecutar: ALTER PUBLICATION supabase_realtime ADD TABLE reports; en el SQL Editor de Supabase', table_cell_style),
    ],
    [
        Paragraph('Error de conexion a la base de datos', table_cell_style),
        Paragraph('DATABASE_URL incorrecta o password mal escrita', table_cell_style),
        Paragraph('Verificar que la DATABASE_URL tenga la contraseña correcta y que el formato sea: postgresql://postgres:[PASSWORD]@db.xxxxx.supabase.co:5432/postgres', table_cell_style),
    ],
    [
        Paragraph('La aplicacion carga lento en el primer acceso', table_cell_style),
        Paragraph('Cold start de Supabase (proyecto inactivo)', table_cell_style),
        Paragraph('Esperar a que Supabase termine de inicializar. Hacer una primera solicitud manual para activar el servicio. Los accesos posteriores seran rapidos', table_cell_style),
    ],
]
story.append(Spacer(1, 18))
story.append(make_table(ts_data, [4.5*cm, 4*cm, 7.5*cm]))
story.append(Spacer(1, 6))
story.append(Paragraph('<b>Tabla 4.</b> Problemas comunes y sus soluciones', caption_style))
story.append(Spacer(1, 24))

# [symbol][symbol][symbol] Footer note [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
story.append(hr_line())
story.append(Spacer(1, 12))
story.append(Paragraph(
    '<b>Nota final:</b> Este documento es una guia completa para el despliegue del sistema '
    'DistribuReport. Si encuentras algun problema no listado aqui, consulta la documentacion '
    'oficial de <font name="Times New Roman">Vercel</font> y '
    '<font name="Times New Roman">Supabase</font> para obtener ayuda adicional.',
    ParagraphStyle(
        name='FooterNote',
        fontName='SimHei',
        fontSize=9.5,
        leading=15,
        alignment=TA_LEFT,
        textColor=colors.HexColor('#555555'),
        wordWrap='CJK',
    )
))

# [symbol][symbol][symbol] Build [symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol][symbol]
doc.build(story)
print(f"PDF generado exitosamente: {OUTPUT_PATH}")
