from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import landscape
from reportlab.pdfbase.pdfmetrics import stringWidth
from flask import current_app
import os

def generar_hoja_ruta_pdf(doc):
    """
    Genera un PDF listo para imprimir en impresora térmica 80mm.
    Envuelve texto largo (por ejemplo Asunto) automáticamente.
    """

    # Ruta absoluta
    output_dir = os.path.join(current_app.root_path, "static", "output")
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, f"Hoja_Ruta_{doc.num_hr}.pdf")

    # Tamaño ticket 80mm (ancho) x alto estimado (ajustable)
    ticket_width = 100 * mm
    ticket_height = 150 * mm  # puedes aumentar si necesitas más altura

    c = canvas.Canvas(pdf_path, pagesize=(ticket_width, ticket_height))

    # Fuente y tamaños
    font_name = "Helvetica"
    font_size = 9
    c.setFont(font_name, font_size)

    # Márgenes y posición inicial
    margin_left = 8  # mm ~ convertido a puntos automáticamente por using mm unit earlier
    x = margin_left
    y = ticket_height - (10 * mm / 2)  # dejar un poco de espacio superior

    # Ancho disponible para texto (en puntos)
    printable_width = ticket_width - (margin_left * 2)

    # Helper: envolver texto según ancho disponible
    def wrap_text(text, max_width, font_name, font_size):
        """Devuelve lista de líneas envueltas según max_width (en puntos)."""
        if not text:
            return ['']
        words = str(text).split()
        lines = []
        current = ""
        for w in words:
            if current == "":
                trial = w
            else:
                trial = current + " " + w
            # medir trial
            trial_width = stringWidth(trial, font_name, font_size)
            if trial_width <= max_width:
                current = trial
            else:
                # current es una linea completa
                if current:
                    lines.append(current)
                # w puede ser más largo que max_width por sí solo; en ese caso forzamos corte
                if stringWidth(w, font_name, font_size) > max_width:
                    # cortar la palabra por caracteres
                    part = ""
                    for ch in w:
                        if stringWidth(part + ch, font_name, font_size) <= max_width:
                            part += ch
                        else:
                            lines.append(part)
                            part = ch
                    if part:
                        current = part
                    else:
                        current = ""
                else:
                    current = w
        if current:
            lines.append(current)
        return lines

    # Helper: escribe una lista de líneas y actualiza y
    def write_lines(lines, leading=12, indent=0):
        nonlocal y
        for ln in lines:
            c.drawString(x+indent, y, ln)
            y -= leading
        # añadir pequeño espacio después del bloque
        y -= (leading // 2)

    # Encabezado (centrado aproximado)
    write_lines([""], leading=4)
    c.setFont(font_name, font_size + 1)  # encabezado un punto más grande
    header = f"HOJA DE TRAMITE N° {doc.num_hr}"

    # centrar manual (opcional)
    header_w = stringWidth(header, font_name, font_size + 1)
    c.drawString((ticket_width - header_w) / 2, y, header)
    y -= 14
    c.setFont(font_name, font_size)

    # Línea separadora
    c.drawString(x, y, "-" * 90)
    y -= 16

    # Fecha y Hora
    fecha = f"Fecha: {doc.fecha_registro.strftime('%d/%m/%Y') if doc.fecha_registro else ''}"
    #hora = f"Hora: {doc.fecha_registro.strftime('%H:%M') if doc.fecha_registro else ''}"
    c.drawString(x+10, y, fecha)
    y -= 12
    #c.drawString(x+10, y, hora)
    #y -= 14

    # Remitente
    #remitente_lines = wrap_text(f"Remitente: {doc.remitente or ''}", printable_width, font_name, font_size)
    #write_lines(remitente_lines)

    # CITE
    cite_lines = wrap_text(f"   CITE: {doc.cite or ''}", printable_width, font_name, font_size)
    write_lines(cite_lines, indent=10)

    # ASUNTO (campo que daba problemas)
    asunto_text = f"        Asunto: {doc.asunto or ''}"
    asunto_lines = wrap_text(asunto_text, printable_width, font_name, font_size)
    write_lines(asunto_lines, indent=10)

    # División y Subdivisión
    division = doc.subdivision.division.nombre if doc.subdivision and doc.subdivision.division else "N/A"
    subdivision = doc.subdivision.nombre if doc.subdivision else "N/A"
    destino_text = f"Destino: {division} - {subdivision}"
    destino_lines = wrap_text(
        destino_text,
        printable_width - 15,
        font_name,
        font_size
    )
    write_lines(destino_lines, indent=10)


    # Separador
    c.drawString(x, y, "-" * 90)
    y -= 10

    # Instrucciones (cada instrucción en su línea envuelta)
    c.drawString(x+10, y, "INSTRUCCIONES:")
    y -= 12
    if doc.instrucciones:
        for inst in doc.instrucciones:
            inst_text = inst.nom_inst
            inst_lines = wrap_text(
                inst_text,
                printable_width - 25,
                font_name,
                font_size
            )

            # Primera línea con bullet
            c.drawString(x + 15, y, f"• {inst_lines[0]}")
            y -= 10

            # Líneas siguientes alineadas con el texto (no con el bullet)
            for ln in inst_lines[1:]:
                c.drawString(x + 25, y, ln)
                y -= 10

            y -= 2  # espacio entre instrucciones
    else:
        write_lines(
            ["No tiene instrucciones asignadas."],
            leading=10,
            indent=10
        )


    # Separador final
    c.drawString(x, y, "-" * 90)
    y -= 16

    # Firmas
    write_lines([""], leading=14)
    write_lines([""], leading=14)
    write_lines([
    "                    ",
    "           JEFE DEL DEPARTAMANETO IV ADMINISTRATIVA"
    ], leading=14)
    # Si y se salió por abajo (demasiado contenido), se podría:
    # - aumentar ticket_height y regenerar
    # - o crear otra página: c.showPage() y seguir (para rollos largos normalmente no se usa multipágina)

    c.save()
    return pdf_path