import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageEnhance, ImageFilter, ImageTk
import pytesseract
import os
import re
import numpy as np
from datetime import datetime

# Configurar Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class OCRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OCR App - Análisis de Facturas, Actas y Boletines")
        self.root.geometry("1200x900")
        
        # Variables
        self.mode = tk.StringVar(value="facturas")
        self.image_paths = []
        self.current_image_index = 0
        self.image_thumbs = []
        self.image_results = {}  # Diccionario para almacenar resultados por imagen
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Frame de controles
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=5)
        
        # Modo de operación
        ttk.Label(control_frame, text="Modo de análisis:").pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(control_frame, text="📊 Facturas", 
                       variable=self.mode, value="facturas").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(control_frame, text="🗳️ Actas", 
                       variable=self.mode, value="actas").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(control_frame, text="📚 Boletines", 
                       variable=self.mode, value="boletines").pack(side=tk.LEFT, padx=5)
        
        # Botones
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="📁 Cargar Imagen", 
                  command=self.load_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📂 Cargar Carpeta", 
                  command=self.load_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="⚡ Procesar Todo", 
                  command=self.process_all_images).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="⚡ Procesar Actual", 
                  command=self.process_current_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🧹 Limpiar", 
                  command=self.clear_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Exportar", 
                  command=self.export_results).pack(side=tk.LEFT, padx=5)
        
        # Frame de contenido principal
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel izquierdo - Galería de imágenes
        left_frame = ttk.LabelFrame(content_frame, text="📷 Galería de Imágenes")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Controles de navegación
        nav_frame = ttk.Frame(left_frame)
        nav_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(nav_frame, text="◀️ Anterior", 
                  command=self.previous_image).pack(side=tk.LEFT, padx=2)
        ttk.Button(nav_frame, text="▶️ Siguiente", 
                  command=self.next_image).pack(side=tk.LEFT, padx=2)
        
        self.nav_label = ttk.Label(nav_frame, text="0/0")
        self.nav_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(nav_frame, text="🗑️ Eliminar Actual", 
                  command=self.delete_current_image).pack(side=tk.RIGHT, padx=2)
        
        # Canvas para miniaturas con scrollbar
        thumb_frame = ttk.Frame(left_frame)
        thumb_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.thumb_canvas = tk.Canvas(thumb_frame, bg='white')
        thumb_scrollbar = ttk.Scrollbar(thumb_frame, orient=tk.VERTICAL, command=self.thumb_canvas.yview)
        self.thumb_canvas.configure(yscrollcommand=thumb_scrollbar.set)
        
        # Frame para las miniaturas dentro del canvas
        self.thumb_container = ttk.Frame(self.thumb_canvas)
        self.thumb_window = self.thumb_canvas.create_window((0, 0), window=self.thumb_container, anchor="nw")
        
        self.thumb_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        thumb_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configurar scroll
        self.thumb_container.bind("<Configure>", self.on_thumb_configure)
        self.thumb_canvas.bind("<Configure>", self.on_canvas_configure)
        
        # Panel derecho - Vista previa y resultados
        right_frame = ttk.Frame(content_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Vista previa grande
        preview_frame = ttk.LabelFrame(right_frame, text="👁️ Vista Previa")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        
        self.image_label = ttk.Label(preview_frame, text="Selecciona una imagen", 
                                   background='lightgray', justify=tk.CENTER)
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Resultados
        result_frame = ttk.LabelFrame(right_frame, text="📊 Resultados")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # Text area con scrollbar
        text_frame = ttk.Frame(result_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.result_text = tk.Text(text_frame, height=15, width=60, font=("Consolas", 9))
        scrollbar = ttk.Scrollbar(text_frame, command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Barra de estado
        self.status_var = tk.StringVar(value="Listo para cargar imágenes")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def on_thumb_configure(self, event):
        """Actualizar scrollregion cuando cambia el tamaño del contenedor"""
        self.thumb_canvas.configure(scrollregion=self.thumb_canvas.bbox("all"))
    
    def on_canvas_configure(self, event):
        """Ajustar el ancho del frame interno al canvas"""
        self.thumb_canvas.itemconfig(self.thumb_window, width=event.width)
    
    def load_image(self):
        """Cargar una sola imagen"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        if file_path:
            self.image_paths = [file_path]
            self.current_image_index = 0
            self.image_results.clear()  # Limpiar resultados anteriores
            self.update_gallery()
            self.show_current_image()
            self.clear_results_text()
            self.status_var.set(f"Imagen cargada: {os.path.basename(file_path)}")
    
    def load_folder(self):
        """Cargar todas las imágenes de una carpeta"""
        folder_path = filedialog.askdirectory(title="Seleccionar carpeta con imágenes")
        if folder_path:
            # Buscar archivos de imagen en la carpeta
            image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
            image_files = []
            
            for file in os.listdir(folder_path):
                if file.lower().endswith(image_extensions):
                    image_files.append(os.path.join(folder_path, file))
            
            if image_files:
                self.image_paths = sorted(image_files)
                self.current_image_index = 0
                self.image_results.clear()  # Limpiar resultados anteriores
                self.update_gallery()
                self.show_current_image()
                self.clear_results_text()
                self.status_var.set(f"Carpeta cargada: {len(image_files)} imágenes encontradas")
            else:
                messagebox.showwarning("Advertencia", "No se encontraron imágenes en la carpeta seleccionada")
    
    def update_gallery(self):
        """Actualizar la galería de miniaturas"""
        # Limpiar miniaturas anteriores
        for widget in self.thumb_container.winfo_children():
            widget.destroy()
        
        self.image_thumbs = []
        
        if not self.image_paths:
            return
        
        # Crear miniaturas para cada imagen
        for i, image_path in enumerate(self.image_paths):
            thumb_frame = ttk.Frame(self.thumb_container, relief="solid", borderwidth=1)
            thumb_frame.pack(fill=tk.X, padx=2, pady=2)
            
            # Resaltar la imagen actualmente seleccionada
            if i == self.current_image_index:
                thumb_frame.configure(style="Selected.TFrame")
            
            # Indicador de procesamiento (color según estado)
            has_result = image_path in self.image_results
            status_color = "green" if has_result else "gray"
            status_indicator = tk.Frame(thumb_frame, width=5, height=40, bg=status_color)
            status_indicator.pack(side=tk.LEFT, fill=tk.Y, padx=(2, 5))
            
            try:
                # Crear miniatura
                image = Image.open(image_path)
                image.thumbnail((80, 80))  # Un poco más pequeña para dejar espacio al indicador
                photo = ImageTk.PhotoImage(image)
                
                # Label para la miniatura
                thumb_label = ttk.Label(thumb_frame, image=photo, cursor="hand2")
                thumb_label.image = photo
                thumb_label.pack(side=tk.LEFT, padx=2, pady=2)
                
                # Info de la imagen
                filename = os.path.basename(image_path)
                if len(filename) > 20:
                    filename = filename[:17] + "..."
                
                status_text = "✅ Procesado" if has_result else "⏳ Pendiente"
                info_text = f"{i+1}. {filename}\n{image.size[0]}x{image.size[1]}\n{status_text}"
                info_label = ttk.Label(thumb_frame, text=info_text, font=("Arial", 7))
                info_label.pack(side=tk.LEFT, padx=5)
                
                # Hacer clickeable
                thumb_label.bind("<Button-1>", lambda e, idx=i: self.select_image(idx))
                info_label.bind("<Button-1>", lambda e, idx=i: self.select_image(idx))
                thumb_frame.bind("<Button-1>", lambda e, idx=i: self.select_image(idx))
                status_indicator.bind("<Button-1>", lambda e, idx=i: self.select_image(idx))
                
                self.image_thumbs.append(thumb_frame)
                
            except Exception as e:
                # Miniatura de error
                error_label = ttk.Label(thumb_frame, text=f"Error\n{os.path.basename(image_path)}", 
                                      foreground="red", font=("Arial", 7))
                error_label.pack(padx=5, pady=5)
        
        self.update_navigation()
    
    def select_image(self, index):
        """Seleccionar una imagen de la galería y mostrar sus resultados"""
        self.current_image_index = index
        self.show_current_image()
        self.show_current_results()
        self.update_gallery()
    
    def show_current_image(self):
        """Mostrar la imagen actual en vista previa grande"""
        if not self.image_paths or self.current_image_index >= len(self.image_paths):
            self.image_label.configure(image='', text="No hay imagen seleccionada")
            return
        
        try:
            image_path = self.image_paths[self.current_image_index]
            image = Image.open(image_path)
            
            # Redimensionar para vista previa (mantener aspecto)
            max_size = (500, 500)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            photo = ImageTk.PhotoImage(image)
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo
            
        except Exception as e:
            self.image_label.configure(image='', text=f"Error cargando imagen: {e}")
    
    def show_current_results(self):
        """Mostrar los resultados de la imagen actual"""
        self.clear_results_text()
        
        if not self.image_paths or self.current_image_index >= len(self.image_paths):
            return
        
        image_path = self.image_paths[self.current_image_index]
        
        # Mostrar información básica de la imagen
        self.result_text.insert(tk.END, f"📄 IMAGEN: {os.path.basename(image_path)}\n")
        self.result_text.insert(tk.END, f"📁 Ruta: {image_path}\n")
        
        try:
            with Image.open(image_path) as img:
                self.result_text.insert(tk.END, f"📏 Tamaño: {img.size[0]}x{img.size[1]} px\n")
        except:
            self.result_text.insert(tk.END, "📏 Tamaño: No disponible\n")
        
        self.result_text.insert(tk.END, "-" * 50 + "\n\n")
        
        # Mostrar resultados si existen
        if image_path in self.image_results:
            resultado = self.image_results[image_path]
            self.result_text.insert(tk.END, "🔍 RESULTADOS DEL PROCESAMIENTO:\n")
            self.result_text.insert(tk.END, "=" * 40 + "\n")
            self.result_text.insert(tk.END, resultado + "\n")
        else:
            self.result_text.insert(tk.END, "ℹ️ Esta imagen no ha sido procesada aún.\n")
            self.result_text.insert(tk.END, "Haz clic en '⚡ Procesar Actual' para analizarla.\n")
    
    def clear_results_text(self):
        """Limpiar solo el área de resultados, no las imágenes"""
        self.result_text.delete(1.0, tk.END)
    
    def previous_image(self):
        """Ir a la imagen anterior"""
        if self.image_paths and self.current_image_index > 0:
            self.current_image_index -= 1
            self.show_current_image()
            self.show_current_results()
            self.update_gallery()
    
    def next_image(self):
        """Ir a la imagen siguiente"""
        if self.image_paths and self.current_image_index < len(self.image_paths) - 1:
            self.current_image_index += 1
            self.show_current_image()
            self.show_current_results()
            self.update_gallery()
    
    def delete_current_image(self):
        """Eliminar la imagen actual de la lista"""
        if self.image_paths and 0 <= self.current_image_index < len(self.image_paths):
            deleted_path = self.image_paths.pop(self.current_image_index)
            
            # Eliminar también sus resultados
            if deleted_path in self.image_results:
                del self.image_results[deleted_path]
            
            if self.current_image_index >= len(self.image_paths) and self.image_paths:
                self.current_image_index = len(self.image_paths) - 1
            
            self.update_gallery()
            self.show_current_image()
            self.show_current_results()
            self.status_var.set(f"Eliminada: {os.path.basename(deleted_path)}")
    
    def update_navigation(self):
        """Actualizar información de navegación"""
        if self.image_paths:
            text = f"{self.current_image_index + 1}/{len(self.image_paths)}"
            self.nav_label.configure(text=text)
        else:
            self.nav_label.configure(text="0/0")
    
    def preprocess_image(self, image_path):
        """Mejorar calidad de imagen para OCR"""
        try:
            image = Image.open(image_path)
            if image.mode != 'L':
                image = image.convert('L')
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.5)
            return image
        except Exception as e:
            return Image.open(image_path)
    
    def extract_text(self, image_path):
        """Extraer texto de la imagen"""
        try:
            processed_image = self.preprocess_image(image_path)
            text = pytesseract.image_to_string(processed_image, lang='spa')
            return text
        except Exception as e:
            return f"Error en OCR: {e}"
    
    def process_current_image(self):
        """Procesar solo la imagen actual"""
        if not self.image_paths:
            messagebox.showwarning("Advertencia", "No hay imágenes cargadas.")
            return
        
        self.process_images([self.current_image_index])
    
    def process_all_images(self):
        """Procesar todas las imágenes"""
        if not self.image_paths:
            messagebox.showwarning("Advertencia", "No hay imágenes cargadas.")
            return
        
        indices = list(range(len(self.image_paths)))
        self.process_images(indices)
    
    def process_images(self, indices):
        """Procesar imágenes específicas y almacenar resultados"""
        self.status_var.set("Procesando imágenes...")
        
        for i in indices:
            if i >= len(self.image_paths):
                continue
            
            image_path = self.image_paths[i]
            self.status_var.set(f"Procesando {i+1}/{len(self.image_paths)}: {os.path.basename(image_path)}")
            
            # Extraer texto
            texto_extraido = self.extract_text(image_path)
            
            # Procesar según el modo
            modo = self.mode.get()
            if modo == "facturas":
                resultado = self.process_invoice(texto_extraido)
            elif modo == "actas":
                resultado = self.process_acta(texto_extraido)
            elif modo == "boletines":
                resultado = self.process_boletin(texto_extraido)
            else:
                resultado = "Modo no reconocido"
            
            # Almacenar resultado
            resultado_completo = f"📖 TEXTO EXTRAÍDO:\n{'-'*40}\n{texto_extraido}\n{'-'*40}\n\n{resultado}"
            self.image_results[image_path] = resultado_completo
            
            # Si es la imagen actual, mostrar resultados
            if i == self.current_image_index:
                self.show_current_results()
            
            # Actualizar gallery para mostrar estado
            self.update_gallery()
            self.root.update()
        
        self.status_var.set("Procesamiento completado")
        messagebox.showinfo("Completado", f"Se procesaron {len(indices)} imágenes")
    
    def extract_numbers(self, text):
        """Extraer números del texto, incluyendo decimales"""
        # Patrón para números con decimales y separadores de miles
        pattern = r'\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?'
        numbers = re.findall(pattern, text)
        
        # Convertir a números flotantes
        result = []
        for num_str in numbers:
            # Reemplazar puntos de miles y coma decimal por formato estándar
            clean_num = num_str.replace('.', '').replace(',', '.')
            try:
                num = float(clean_num)
                # Solo considerar números mayores a 1 (evitar números de página, etc.)
                if num > 1.0:
                    result.append(num)
            except ValueError:
                continue
        
        return result
    
    def process_invoice(self, text):
        """Procesar facturas - verificar sumas"""
        numbers = self.extract_numbers(text)
        
        if len(numbers) < 2:
            return "❌ No se encontraron suficientes números para verificar sumas"
        
        # Ordenar números de mayor a menor (el total suele ser el más grande)
        numbers.sort(reverse=True)
        
        resultado = "📊 ANÁLISIS DE FACTURA\n"
        resultado += "=" * 40 + "\n"
        resultado += f"Números encontrados: {numbers}\n\n"
        
        # Buscar combinaciones que sumen al total
        total = numbers[0]  # Asumir que el número más grande es el total
        subtotales = numbers[1:]
        
        resultado += f"Total identificado: {total:.2f}\n"
        resultado += f"Subtotales a verificar: {subtotales}\n\n"
        
        # Verificar si la suma de algunos números da el total
        encontrado = False
        for i in range(len(subtotales)):
            suma = subtotales[i]
            if abs(suma - total) < 0.01:  # Verificar si un solo número es igual al total
                resultado += f"✅ CORRECTO: Un ítem coincide con el total ({suma:.2f})\n"
                encontrado = True
                break
            
            for j in range(i+1, len(subtotales)):
                suma_parcial = suma + subtotales[j]
                if abs(suma_parcial - total) < 0.01:
                    resultado += f"✅ CORRECTO: {subtotales[i]:.2f} + {subtotales[j]:.2f} = {total:.2f}\n"
                    encontrado = True
                    break
            
            if encontrado:
                break
        
        if not encontrado:
            suma_total = sum(subtotales)
            if abs(suma_total - total) < 0.01:
                resultado += f"✅ CORRECTO: Suma de todos los ítems = {total:.2f}\n"
                encontrado = True
        
        if not encontrado:
            resultado += "❌ No se encontró una combinación que sume exactamente al total\n"
            resultado += f"Suma de subtotales: {sum(subtotales):.2f}\n"
            resultado += f"Diferencia: {abs(total - sum(subtotales)):.2f}\n"
        
        return resultado
    
    def process_acta(self, text):
        """Procesar actas - verificar resultados de votación"""
        numbers = self.extract_numbers(text)
        
        if len(numbers) < 3:
            return "❌ No se encontraron suficientes números para acta de votación"
        
        resultado = "🗳️ ANÁLISIS DE ACTA ELECTORAL\n"
        resultado += "=" * 40 + "\n"
        resultado += f"Números encontrados: {numbers}\n\n"
        
        # En actas, normalmente tenemos: votos válidos, nulos, blancos, total
        numbers.sort(reverse=True)
        total = numbers[0]
        
        resultado += f"Total de votantes: {total:.0f}\n"
        
        # Buscar combinaciones que sumen al total
        otros_numeros = numbers[1:]
        
        encontrado = False
        for i in range(len(otros_numeros)):
            for j in range(i+1, len(otros_numeros)):
                for k in range(j+1, len(otros_numeros)):
                    suma = otros_numeros[i] + otros_numeros[j] + otros_numeros[k]
                    if abs(suma - total) < 1.0:  # Permitir pequeña diferencia por redondeo
                        resultado += f"✅ SUMA CORRECTA:\n"
                        resultado += f"   Válidos: {otros_numeros[i]:.0f}\n"
                        resultado += f"   Nulos: {otros_numeros[j]:.0f}\n"
                        resultado += f"   Blancos: {otros_numeros[k]:.0f}\n"
                        resultado += f"   Total: {suma:.0f}\n"
                        encontrado = True
                        break
                if encontrado:
                    break
            if encontrado:
                break
        
        if not encontrado:
            resultado += "❌ No se pudo verificar la suma de votos\n"
            resultado += f"Suma de números encontrados: {sum(otros_numeros):.0f}\n"
            resultado += f"Total declarado: {total:.0f}\n"
            resultado += f"Diferencia: {abs(total - sum(otros_numeros)):.0f}\n"
        
        return resultado
    
    def process_boletin(self, text):
        """Procesar boletines de notas - verificar promedios"""
        numbers = self.extract_numbers(text)
        
        if len(numbers) < 3:
            return "❌ No se encontraron suficientes números para boletín de notas"
        
        resultado = "📚 ANÁLISIS DE BOLETÍN DE NOTAS\n"
        resultado += "=" * 40 + "\n"
        resultado += f"Números encontrados: {numbers}\n\n"
        
        # Buscar notas (normalmente entre 0 y 20 o 0 y 100)
        notas = [n for n in numbers if n <= 20 or (n <= 100 and n > 20)]
        promedios = [n for n in numbers if n > 10 and n not in notas]
        
        resultado += f"Notas identificadas: {notas}\n"
        resultado += f"Promedios identificados: {promedios}\n\n"
        
        if notas and promedios:
            promedio_calculado = sum(notas) / len(notas)
            promedio_documento = promedios[0]  # Tomar el primer promedio encontrado
            
            resultado += f"Promedio calculado: {promedio_calculado:.2f}\n"
            resultado += f"Promedio en documento: {promedio_documento:.2f}\n"
            
            if abs(promedio_calculado - promedio_documento) < 0.1:
                resultado += "✅ PROMEDIO CORRECTO\n"
            else:
                resultado += "❌ PROMEDIO INCORRECTO\n"
                resultado += f"Diferencia: {abs(promedio_calculado - promedio_documento):.2f}\n"
        else:
            resultado += "ℹ️ No se pudieron identificar suficientes notas y promedios\n"
            resultado += f"Suma de números: {sum(numbers):.2f}\n"
            resultado += f"Cantidad de números: {len(numbers)}\n"
        
        return resultado
    
    def export_results(self):
        """Exportar resultados a archivo de texto"""
        if not self.image_results:
            messagebox.showwarning("Advertencia", "No hay resultados para exportar.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("RESULTADOS DE PROCESAMIENTO OCR\n")
                    f.write("=" * 50 + "\n\n")
                    
                    for i, image_path in enumerate(self.image_paths):
                        if image_path in self.image_results:
                            f.write(f"IMAGEN {i+1}: {os.path.basename(image_path)}\n")
                            f.write("-" * 40 + "\n")
                            f.write(self.image_results[image_path] + "\n\n")
                
                messagebox.showinfo("Éxito", f"Resultados exportados a: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar: {e}")
    
    def clear_results(self):
        """Limpiar completamente la aplicación"""
        self.result_text.delete(1.0, tk.END)
        self.image_label.configure(image='', text="Selecciona una imagen")
        self.image_paths = []
        self.current_image_index = 0
        self.image_results.clear()
        self.update_gallery()
        self.status_var.set("Listo para cargar imágenes")

if __name__ == "__main__":
    root = tk.Tk()
    
    # Estilo para frames seleccionados
    style = ttk.Style()
    style.configure("Selected.TFrame", background="lightblue")
    
    app = OCRApp(root)
    root.mainloop()