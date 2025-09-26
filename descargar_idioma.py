import urllib.request
import os
import shutil

def descargar_idioma_espanol():
    print("=== DESCARGANDO IDIOMA ESPAÑOL PARA TESSERACT ===\n")
    
    # URL del idioma español
    url = "https://github.com/tesseract-ocr/tessdata/raw/main/spa.traineddata"
    
    # Rutas posibles de tessdata
    rutas_tessdata = [
        r"C:\Program Files\Tesseract-OCR\tessdata",
        r"C:\Program Files (x86)\Tesseract-OCR\tessdata",
    ]
    
    # Encontrar la ruta correcta
    ruta_tessdata = None
    for ruta in rutas_tessdata:
        if os.path.exists(os.path.dirname(ruta)):
            ruta_tessdata = ruta
            # Crear carpeta tessdata si no existe
            os.makedirs(ruta, exist_ok=True)
            break
    
    if not ruta_tessdata:
        print("❌ No se encontró Tesseract instalado")
        return False
    
    ruta_archivo = os.path.join(ruta_tessdata, "spa.traineddata")
    
    try:
        print(f"📥 Descargando español a: {ruta_archivo}")
        urllib.request.urlretrieve(url, ruta_archivo)
        
        if os.path.exists(ruta_archivo):
            print("✅ Idioma español instalado correctamente")
            print("🗣️ Ahora puedes usar lang='spa' en tu código")
            return True
        else:
            print("❌ Error en la descarga")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Solución manual: Descarga spa.traineddata de GitHub")
        return False

if __name__ == "__main__":
    descargar_idioma_espanol()