from docx import Document
import os

def generar_hoja_ruta_word(doc):
    """
    Llena los campos de la plantilla Hoja de Ruta .docx
    y genera un archivo temporal listo para descargar.
    """
    plantilla_path = os.path.join("app", "static", "plantillas", "hoja_ruta.docx")

    if not os.path.exists(plantilla_path):
        raise FileNotFoundError("❌ No se encontró la plantilla hoja_ruta.docx en /static/plantillas")

    documento = Document(plantilla_path)

    # Obtener división y subdivisión
    division = doc.subdivision.division.nombre if doc.subdivision and doc.subdivision.division else "N/A"
    subdivision = doc.subdivision.nombre if doc.subdivision else "N/A"
    # Obtener instrucciones (lista → texto multilínea)
    instrucciones_texto = ""
    if hasattr(doc, "instrucciones") and doc.instrucciones:
        instrucciones_texto = "\n".join([f"• {inst.nom_inst}" for inst in doc.instrucciones])
    else:
        instrucciones_texto = "No tiene instrucciones"

     # Datos para reemplazar en el Word
    reemplazos = {
        "Fecha:": f"Fecha: {doc.fecha_registro.strftime('%d/%m/%Y') if doc.fecha_registro else ''}",
        "Hora:": f"Hora: {doc.fecha_registro.strftime('%H:%M') if doc.fecha_registro else ''}",
        "Registro NRO.:": f"Registro NRO.: {doc.num_hr or ''}",
        "ASUNTO/REFERENCIA:": f"ASUNTO/REFERENCIA: {doc.asunto or ''}",
        "CITE:": f"CITE: {doc.cite or ''}",
        "DESTINO:": f"DESTINO:" ,
        "DIVISIÓN:": f"- {division}",
        "SUB:": f"- {subdivision}",
        "INSTRUCCIONES:": f"INSTRUCCIONES:\n{instrucciones_texto}"
    }

    # Buscar texto tanto en párrafos como en tablas
    for p in documento.paragraphs:
        for key, value in reemplazos.items():
            if key in p.text:
                p.text = p.text.replace(key, value)

    for table in documento.tables:
        for row in table.rows:
            for cell in row.cells:
                for key, value in reemplazos.items():
                    if key in cell.text:
                        cell.text = cell.text.replace(key, value)

    # Crear carpeta de salida si no existe
    output_dir = os.path.join("app", "static", "output")
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, f"Hoja_Ruta_{doc.num_hr}.docx")
    documento.save(output_path)

    return output_path
