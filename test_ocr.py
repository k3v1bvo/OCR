import pytesseract
from PIL import Image
import os

# Configurar Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def test_basico():
    print("=== TEST OCR BÁSICO ===\n")
    
    # Crear una imagen de prueba simple (texto blanco sobre fondo negro)
    from PIL import Image, ImageDraw, ImageFont
    
    # Crear imagen de prueba
    img = Image.new('RGB', (400, 200), color='black')
    d = ImageDraw.Draw(img)
    
    # Texto de prueba
    texto_prueba = "Factura Test\nTotal: 150.50\nItem1: 50.25\nItem2: 100.25"
    d.text((10, 10), texto_prueba, fill='white')
    
    # Guardar imagen de prueba
    img.save('images/test_basico.jpg')
    print("✅ Imagen de prueba creada: images/test_basico.jpg")
    
    # Probar OCR
    try:
        texto_extraido = pytesseract.image_to_string(img, lang='spa')
        print("✅ OCR funciona correctamente")
        print("\nTexto extraído:")
        print("-" * 40)
        print(texto_extraido)
        print("-" * 40)
        
        return True
    except Exception as e:
        print(f"❌ Error en OCR: {e}")
        return False

if __name__ == "__main__":
    test_basico()