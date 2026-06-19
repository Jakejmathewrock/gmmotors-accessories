import io
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.barcode import qr
from reportlab.lib.units import inch

def generate_invoice_pdf(order):
    """
    Generates a professional PDF invoice for the given order using ReportLab.
    """
    buffer = io.BytesIO()
    
    # Page setup
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom Styles (using dark colors matching the brand)
    brand_blue = colors.HexColor('#0072ff')
    text_dark = colors.HexColor('#111111')
    text_muted = colors.HexColor('#555555')
    light_bg = colors.HexColor('#f8f9fa')
    
    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=brand_blue
    )
    
    header_style = ParagraphStyle(
        'InvoiceHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=14,
        textColor=text_dark
    )
    
    normal_style = ParagraphStyle(
        'InvoiceNormal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=text_dark
    )
    
    muted_style = ParagraphStyle(
        'InvoiceMuted',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=text_muted
    )

    # 1. Header (Logo & Company Info vs Invoice Title)
    company_info = """<b>GM MOTORS ACCESSORIES</b><br/>
    Plot 45, Industrial Auto Zone,<br/>
    Sector 62, Gurgaon, HR - 122001<br/>
    Email: support@gmmotors.com<br/>
    GSTIN: 06AAAAA1111A1Z1
    """
    
    invoice_meta = f"""<b>INVOICE</b><br/><br/>
    <b>Invoice No:</b> {order.order_number}<br/>
    <b>Date:</b> {order.created_at.strftime('%d-%b-%Y')}<br/>
    <b>Payment Method:</b> {order.payment.payment_method if hasattr(order, 'payment') else 'N/A'}<br/>
    <b>Status:</b> PAID
    """
    
    header_data = [
        [Paragraph(company_info, normal_style), Paragraph(invoice_meta, normal_style)]
    ]
    
    header_table = Table(header_data, colWidths=[270, 270])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ALIGN', (1,0), (1,0), 'RIGHT'),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 20))
    
    # 2. Billing Address vs QR Code Section
    billing_info = f"""<b>BILLED TO:</b><br/>
    <b>{order.shipping_name}</b><br/>
    {order.shipping_address}<br/>
    {order.shipping_city}, {order.shipping_state} - {order.shipping_zip_code}<br/>
    Phone: {order.shipping_phone}
    """
    
    # Generate QR code containing Order Verification URL
    qr_data = f"Order: {order.order_number} | Verify: Success | Paid: ₹{order.final_amount}"
    qr_code = qr.QrCodeWidget(qr_data)
    qr_code.barWidth = 70
    qr_code.barHeight = 70
    
    qr_drawing = Drawing(70, 70)
    qr_drawing.add(qr_code)
    
    customer_data = [
        [Paragraph(billing_info, normal_style), qr_drawing]
    ]
    
    customer_table = Table(customer_data, colWidths=[400, 140])
    customer_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,0), (1,0), 'RIGHT'),
    ]))
    
    story.append(customer_table)
    story.append(Spacer(1, 20))
    
    # 3. Itemized Products Table
    items_data = [
        [
            Paragraph('<b>#</b>', header_style),
            Paragraph('<b>Product Details</b>', header_style),
            Paragraph('<b>Price</b>', header_style),
            Paragraph('<b>Qty</b>', header_style),
            Paragraph('<b>Subtotal</b>', header_style)
        ]
    ]
    
    for idx, item in enumerate(order.items.all(), 1):
        items_data.append([
            Paragraph(str(idx), normal_style),
            Paragraph(f"<b>{item.product.name}</b><br/><font color='#555555'>SKU: {item.product.sku}</font>", normal_style),
            Paragraph(f"₹{item.price}", normal_style),
            Paragraph(str(item.quantity), normal_style),
            Paragraph(f"₹{item.subtotal}", normal_style),
        ])
        
    items_table = Table(items_data, colWidths=[30, 290, 80, 50, 90])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), brand_blue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,0), 10),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, light_bg]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
    ]))
    
    # Modify header row text color to white for PDF rendering
    for i in range(5):
        items_data[0][i].style.textColor = colors.white
        
    story.append(items_table)
    story.append(Spacer(1, 15))
    
    # 4. Total Amount Block
    totals_data = [
        [Paragraph('<b>Items Subtotal:</b>', normal_style), Paragraph(f"₹{order.total_amount}", normal_style)],
    ]
    
    if order.discount_amount > 0:
        totals_data.append([Paragraph('<b>Coupon Discount:</b>', normal_style), Paragraph(f"-₹{order.discount_amount}", normal_style)])
        
    totals_data.append([Paragraph('<b>Final Amount Paid:</b>', header_style), Paragraph(f"<b>₹{order.final_amount}</b>", header_style)])
    
    totals_table = Table(totals_data, colWidths=[130, 90])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
        ('PADDING', (0,0), (-1,-1), 4),
        ('LINEABOVE', (0,-1), (-1,-1), 1, brand_blue),
    ]))
    
    # Wrap totals in a container table to push it to the right
    summary_data = [
        ['', totals_table]
    ]
    summary_table = Table(summary_data, colWidths=[320, 220])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (1,0), (1,0), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 30))
    
    # 5. Terms & Signature Block
    footer_text = """Thank you for shopping with GM Motors Accessories!<br/>
    * This is a computer generated invoice and does not require physical signature.<br/>
    * For return policy and warranty support, visit support.gmmotors.com.
    """
    story.append(Paragraph(footer_text, muted_style))
    
    # Build Document
    doc.build(story)
    
    buffer.seek(0)
    return buffer
