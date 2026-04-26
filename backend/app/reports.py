import io
from datetime import date, datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# Configurar matplotlib para usar el backend 'Agg' (no interactivo)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from . import models, crud

def make_bar_chart(data, title):
    """Genera un gráfico de barras y devuelve un buffer con la imagen."""
    plt.figure(figsize=(6, 4))
    nombres = [d['nombre'][:15] for d in data]
    valores = [d['total_vendido'] for d in data]
    plt.bar(nombres, valores, color='#2E7D32')
    plt.title(title)
    plt.xticks(rotation=45)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return buf

def make_pie_chart(data, title):
    """Genera un gráfico de pastel y devuelve un buffer con la imagen."""
    plt.figure(figsize=(6, 4))
    nombres = [d['nombre'] for d in data]
    valores = [d['total'] for d in data]
    plt.pie(valores, labels=nombres, autopct='%1.1f%%', colors=['#2E7D32', '#FF7043', '#F9A825', '#64B5F6', '#9575CD'])
    plt.title(title)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return buf

def generar_reporte_operacional(db: Session, buffer, fecha_inicio: date, fecha_fin: date):
    """Genera el reporte operacional estándar."""
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    story.append(Paragraph("Bhet Florestería - Reporte Operacional", styles['Heading1']))
    story.append(Paragraph(f"Período: {fecha_inicio} al {fecha_fin}", styles['Normal']))
    story.append(Spacer(1, 12))

    pedidos = db.query(models.Pedido).filter(
        func.date(models.Pedido.fecha_pedido) >= fecha_inicio,
        func.date(models.Pedido.fecha_pedido) <= fecha_fin
    ).order_by(models.Pedido.fecha_pedido).all()

    if not pedidos:
        story.append(Paragraph("No hay pedidos en este rango.", styles['Normal']))
    else:
        for pedido in pedidos:
            story.append(Paragraph(f"Pedido #{pedido.id} - {pedido.fecha_pedido.strftime('%d/%m/%Y')} - Total: S/ {pedido.total:.2f}", styles['Heading3']))
            data = [["Producto", "Cantidad", "P.Unitario"]]
            for det in pedido.detalles:
                data.append([det.producto.nombre, str(det.cantidad), f"S/ {det.precio_unitario:.2f}"])
            t = Table(data, colWidths=[2.5*inch, 1*inch, 1*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ]))
            story.append(t)
            story.append(Spacer(1, 6))
    
    doc.build(story)

def generar_reporte_abastecimiento(db: Session, buffer):
    """Genera un reporte de los productos que necesitan reabastecimiento."""
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Estilo personalizado para el título
    title_style = ParagraphStyle(
        'ReorderTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor("#D32F2F"), # Rojo para alerta
        alignment=1,
        spaceAfter=20
    )
    
    story.append(Paragraph("REPORTE DE REABASTECIMIENTO DE INVENTARIO", title_style))
    story.append(Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 15))
    story.append(Paragraph("El siguiente listado contiene los productos cuyo stock actual es menor o igual al stock mínimo configurado.", styles['Normal']))
    story.append(Spacer(1, 15))

    # Consultar productos bajo stock
    productos_bajo_stock = db.query(models.Producto).filter(
        models.Producto.estado == 1,
        models.Producto.stock <= models.Producto.stock_minimo
    ).all()

    if not productos_bajo_stock:
        story.append(Paragraph("No se encontraron productos que requieran reabastecimiento inmediato.", styles['Heading3']))
    else:
        data = [["SKU", "Producto", "Stock Actual", "Stock Mínimo", "Sugerencia Compra"]]
        for p in productos_bajo_stock:
            sugerencia = max(p.stock_minimo * 2 - p.stock, 10) # Sugerencia simple
            data.append([
                p.sku, 
                p.nombre[:30], 
                str(p.stock), 
                str(p.stock_minimo), 
                f"+{sugerencia} und"
            ])
        
        t = Table(data, colWidths=[1.2*inch, 2.8*inch, 1*inch, 1*inch, 1.2*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#D32F2F")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white])
        ]))
        story.append(t)
    
    story.append(Spacer(1, 30))
    
    # Estilo para la firma
    firma_style = ParagraphStyle(
        'Firma',
        parent=styles['Normal'],
        alignment=1 # Center
    )
    
    story.append(Paragraph("__________________________", firma_style))
    story.append(Paragraph("Firma del Responsable de Almacén", firma_style))
    
    doc.build(story)

def generar_reporte_gestion(db: Session, buffer, config: dict = None):
    """Genera el reporte de gestión ejecutivo con gráficos y análisis de rentabilidad."""
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor("#2E7D32"),
        alignment=1, # Center
        spaceAfter=20
    )
    
    story = []
    
    if config is None:
        config = {"incluir_rentabilidad": True, "incluir_pareto": True, "incluir_comparativa": True}

    # Encabezado
    story.append(Paragraph("Bhet Florestería", title_style))
    story.append(Paragraph("REPORTE DE GESTIÓN ESTRATÉGICA", styles['Heading2']))
    story.append(Paragraph(f"Fecha de emisión: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 30))

    kpis = crud.get_kpis(db)
    
    # 1. Resumen Ejecutivo
    story.append(Paragraph("1. Resumen Ejecutivo de Ventas", styles['Heading2']))
    fin_data = [
        ["Indicador", "Valor Actual"],
        ["Ventas Totales del Día", f"S/ {kpis.ventas_dia:.2f}"],
        ["Ingresos Acumulados", f"S/ {kpis.ingresos_totales:.2f}"],
        ["Ticket Promedio por Pedido", f"S/ {kpis.ticket_promedio:.2f}"],
    ]
    t_fin = Table(fin_data, colWidths=[3.5*inch, 2*inch])
    t_fin.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2E7D32")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#E0E0E0")),
    ]))
    story.append(t_fin)
    story.append(Spacer(1, 20))

    # 2. Análisis de Rentabilidad
    if config.get("incluir_rentabilidad"):
        story.append(Paragraph("2. Análisis de Rentabilidad de Productos", styles['Heading2']))
        # Cambiamos para mostrar los últimos 15 productos añadidos
        prods = db.query(models.Producto).filter(models.Producto.estado == 1)\
                  .order_by(models.Producto.id.desc()).limit(15).all()
        if prods:
            rent_data = [["SKU", "Producto", "Costo", "Venta", "Margen %"]]
            for p in prods:
                # Asegurar que los valores sean numéricos
                p_venta = float(p.precio_venta) if p.precio_venta else 0.0
                p_compra = float(p.precio_compra) if p.precio_compra else 0.0
                margen = ((p_venta - p_compra) / p_venta) * 100 if p_venta > 0 else 0
                rent_data.append([p.sku, p.nombre[:20], f"S/ {p_compra:.2f}", f"S/ {p_venta:.2f}", f"{margen:.1f}%"])
            
            t_rent = Table(rent_data, colWidths=[1*inch, 2.5*inch, 1*inch, 1*inch, 1*inch])
            t_rent.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#F5F5F5")),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('ALIGN', (2,1), (-1,-1), 'RIGHT'),
            ]))
            story.append(t_rent)
        else:
            story.append(Paragraph("No hay productos registrados para el análisis.", styles['Normal']))
        story.append(Spacer(1, 20))

    # 3. Visualización de Tendencias
    if config.get("incluir_pareto"):
        story.append(PageBreak())
        story.append(Paragraph("3. Visualización de Tendencias", styles['Heading2']))
        story.append(Spacer(1, 10))
        
        # Top 5 Productos
        top_prod = db.query(
            models.Producto.nombre,
            func.sum(models.DetallePedido.cantidad).label("total")
        ).select_from(models.Producto)\
         .join(models.DetallePedido, models.DetallePedido.producto_id == models.Producto.id)\
         .group_by(models.Producto.nombre)\
         .order_by(func.sum(models.DetallePedido.cantidad).desc())\
         .limit(5).all()
        
        if top_prod:
            data_chart = [{"nombre": p[0], "total_vendido": int(p[1])} for p in top_prod]
            img_bar = make_bar_chart(data_chart, "Volumen de Ventas por Producto")
            story.append(Image(img_bar, width=5*inch, height=3.5*inch))
            story.append(Spacer(1, 20))
        
        # Ventas por Categoría
        cat_ventas = db.query(
            models.Categoria.nombre,
            func.sum(models.DetallePedido.cantidad * models.DetallePedido.precio_unitario).label("total")
        ).select_from(models.Categoria)\
         .join(models.Producto, models.Producto.categoria_id == models.Categoria.id)\
         .join(models.DetallePedido, models.DetallePedido.producto_id == models.Producto.id)\
         .group_by(models.Categoria.nombre).all()
        
        if cat_ventas:
            data_pie = [{"nombre": c[0], "total": float(c[1])} for c in cat_ventas]
            img_pie = make_pie_chart(data_pie, "Distribución de Ingresos por Categoría")
            story.append(Image(img_pie, width=5*inch, height=3.5*inch))
        else:
            story.append(Paragraph("No hay datos suficientes para generar gráficos de ventas.", styles['Normal']))

    # 4. Estado Operativo
    if config.get("incluir_comparativa"):
        story.append(Spacer(1, 20))
        story.append(Paragraph("4. Resumen Operativo", styles['Heading2']))
        inv_data = [
            ["Estado Crítico", "Valor"],
            ["Productos con Bajo Stock", str(kpis.productos_bajo_stock)],
            ["Pedidos Pendientes de Entrega", str(kpis.pedidos_pendientes)],
        ]
        t_inv = Table(inv_data, colWidths=[3.5*inch, 2*inch])
        t_inv.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#FF7043")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#E0E0E0")),
        ]))
        story.append(t_inv)

    doc.build(story)
