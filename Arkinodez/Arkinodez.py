"""
Arkinodez v1.0.0
"""

import base64
import functools
import json
import math
import os
import shutil
import sys
import traceback
import uuid
from datetime import datetime
from io import BytesIO

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk   # messagebox: solo como último recurso
    from tkinter import font as tkfont
except ImportError:
    sys.exit("Arkinodez necesita Tkinter.\n"
             "  Ubuntu/Debian: sudo apt install python3-tk\n"
             "  Fedora:        sudo dnf install python3-tkinter\n"
             "  macOS (brew):  brew install python-tk")

try:
    from PIL import Image, ImageTk, ImageDraw, ImageFont
    PIL_AVAILABLE = True
    _RES = getattr(Image, "Resampling", Image)
    RESAMPLE_FAST = _RES.BILINEAR
    RESAMPLE_HQ = _RES.LANCZOS
except ImportError:
    PIL_AVAILABLE = False
    RESAMPLE_FAST = RESAMPLE_HQ = None

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas as pdfcanvas
    from reportlab.lib import colors
    from reportlab.lib.utils import simpleSplit, ImageReader
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


# Botones del mouse: en macOS el clic derecho es el 2 y el central el 3
IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")
BTN_RIGHT = 2 if IS_MAC else 3
BTN_MIDDLE = 3 if IS_MAC else 2

# macOS (Aqua) ignora los colores de tk.Button: allí se usa un botón plano propio
USE_FLAT_BUTTONS = IS_MAC

# En X11 los patrones de archivo distinguen mayúsculas (foto.PNG); Windows y macOS no
IMAGE_FILE_PATTERNS = "*.png *.jpg *.jpeg *.gif *.bmp"
if not (IS_WIN or IS_MAC):
    IMAGE_FILE_PATTERNS += " " + IMAGE_FILE_PATTERNS.upper()


# =========================================
# SECCIÓN: MARCA
# =========================================
class Brand:
    NAME = "Arkinodez v1.0.0"


# =========================================
# SECCIÓN: TEMA (negro · grises · celeste oscuro, estilo PyLanz)
# =========================================
class Theme:
    # --- Interfaz ---
    BG = "#000000"
    SURFACE = "#121315"
    SURFACE2 = "#1a1b1e"
    HOVER = "#232529"
    BORDER = "#013A01"
    TEXT = "#d9dbde"
    MUTED = "#7c8087"
    DISABLED = "#575b62"
    ACCENT = "#166158"
    ACCENT_HOVER = "#2aa3c7"
    ACCENT_DIM = "#216116"
    ERROR = "#c15ed0"

    # --- Logo (marco estilo HUD) ---
    LOGO_BORDER = "#000000"
    LOGO_GREEN = "#000000"
    LOGO_GREEN_DIM = "#000000"

    # --- Zona de trabajo (lienzo y tarjetas de descripción): se mantiene en blanco ---
    BG_CANVAS = "#FFFFFF"
    SELECTION = "#00FF66"
    CARD_LABEL_FG = "#003300"
    WORK_FONT = "Consolas"
    FONT_CARD = (WORK_FONT, 8)

    # --- Tipografía de la interfaz: se resuelve al crear la ventana (setup_fonts) ---
    FONT_UI = ("Helvetica", 10)
    FONT_UI_BOLD = ("Helvetica", 10, "bold")
    FONT_TITLE = ("Helvetica", 15, "bold")
    FONT_NAME = ("Helvetica", 12, "bold")
    FONT_SECTION = ("Helvetica", 8, "bold")
    FONT_MUTED = ("Helvetica", 9)
    FONT_MONO = ("Courier", 10)

    @classmethod
    def setup_fonts(cls, root):
        """Elige la mejor tipografía disponible en el sistema."""
        available = set(tkfont.families(root))

        def pick(candidates, fallback):
            return next((c for c in candidates if c in available), fallback)

        ui = pick(("Segoe UI", "Inter", "Ubuntu", "Cantarell", "DejaVu Sans"), "Helvetica")
        mono = pick(("Cascadia Mono", "Consolas", "JetBrains Mono", "Ubuntu Mono",
                     "Menlo", "DejaVu Sans Mono", "Liberation Mono"), "Courier")
        cls.FONT_UI = (ui, 10)
        cls.FONT_UI_BOLD = (ui, 10, "bold")
        cls.FONT_TITLE = (ui, 15, "bold")
        cls.FONT_NAME = (ui, 12, "bold")
        cls.FONT_SECTION = (ui, 8, "bold")
        cls.FONT_MUTED = (ui, 9)
        cls.FONT_MONO = (mono, 10)
        # Zona de trabajo: Consolas solo existe en Windows (allí se sigue usando)
        cls.WORK_FONT = pick(("Consolas", "Menlo", "DejaVu Sans Mono", "Liberation Mono",
                              "Courier New"), "Courier")
        cls.FONT_CARD = (cls.WORK_FONT, 8)


# =========================================
# SECCIÓN: CONFIGURACIÓN Y CONSTANTES
# =========================================
def _writable_dir(path):
    """True si la carpeta existe (o se puede crear) y se puede escribir en ella.
    os.access no basta: en Windows siempre dice que sí."""
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".write_test")
        with open(probe, "w", encoding="utf-8") as f:
            f.write("")
        os.remove(probe)
        return True
    except OSError:
        return False


def _resolve_data_folder():
    """Carpeta 'data' de la app. Orden: la que ya está junto al programa, la que ya
    existe en la carpeta de trabajo (donde se guardaba hasta ahora: los datos
    existentes se conservan), una nueva junto al programa y, si ahí no se puede
    escribir (Program Files, /usr, paquete .app), la carpeta de datos del usuario."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(os.path.abspath(sys.executable))
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    beside = os.path.join(base, "data")
    legacy = os.path.abspath("data")

    home = os.path.expanduser("~")
    if IS_WIN:
        user_root = os.environ.get("APPDATA") or home
    elif IS_MAC:
        user_root = os.path.join(home, "Library", "Application Support")
    else:
        user_root = os.environ.get("XDG_DATA_HOME") or os.path.join(home, ".local", "share")
    user_dir = os.path.join(user_root, "Arkinodez", "data")

    candidates = []
    if os.path.isdir(beside):
        candidates.append(beside)
    if os.path.isdir(legacy):
        candidates.append(legacy)
    if ".app/Contents" not in base.replace("\\", "/"):
        candidates.append(beside)
    candidates.append(user_dir)
    return next((c for c in candidates if _writable_dir(c)), beside)


class Config:
    DATA_FOLDER = _resolve_data_folder()
    DEFAULT_JOB_NAME = "Trabajo"
    NODE_RX_DEFAULT = 65
    NODE_RY_DEFAULT = 24
    NODE_RX_MIN = 60
    NODE_RX_MAX = 220
    IMG_MAX_W = 160
    IMG_MAX_H = 120
    LOGO_PATH = os.path.join("assets", "icons", "logo1.jpeg")
    LOGO_MAX_W = 170                        # logo de la barra superior (proporción intacta)
    LOGO_MAX_H = 48
    ICON_MAX_PX = 256                       # icono de ventanas (proporción intacta)

    MAX_NAME_LEN = 80
    MAX_IMAGE_BYTES = 25 * 1024 * 1024      # 25 MB
    IMG_SOURCE_MAX_PX = 2048                # se reduce al subir
    DRAG_THRESHOLD = 3                      # px antes de considerar "arrastre"
    HIT_TOLERANCE_PX = 8                    # tolerancia de clic en líneas
    DESC_WRAP = 200

    # Tópicos entre el mismo par de nodos: el 1.º va recto; los demás se curvan
    # alternando arriba/abajo.
    TOPIC_CURVE_RATIO = 0.115       # altura del arco = ratio * distancia entre nodos
    TOPIC_CURVE_MIN = 35            # altura mínima del 1.er nivel de arco (px mundo)
    TOPIC_CURVE_MAX = 90            # altura máxima del 1.er nivel de arco (px mundo)
    TOPIC_CURVE_STEPS = 28          # segmentos con los que se dibuja cada arco

    EXPORT_MAX_PX = 2400
    EXPORT_MARGIN = 40
    ERROR_LOG = os.path.join(DATA_FOLDER, "error.log")


# =========================================
# SECCIÓN: UTILIDADES
# =========================================
class Utils:
    @staticmethod
    def generate_id(prefix="el"):
        return f"{prefix}-{uuid.uuid4().hex[:12]}"

    @staticmethod
    def get_next_sequential_name(base_name, elements):
        prefix = base_name if base_name.endswith('_') else base_name + '_'
        used_numbers = set()
        for el in elements:
            name = el.get('name', '')
            if name and name.startswith(prefix):
                num_str = name[len(prefix):]
                try:
                    used_numbers.add(int(num_str))
                except ValueError:
                    pass
        next_num = 1
        while next_num in used_numbers:
            next_num += 1
        return f"{prefix}{next_num}"

    @staticmethod
    def now_iso():
        return datetime.now().isoformat()

    @staticmethod
    def to_float(value, default=0.0):
        try:
            result = float(value)
            if math.isnan(result) or math.isinf(result):
                return default
            return result
        except (TypeError, ValueError):
            return default

    @staticmethod
    def resolve_path(relative):
        """Ruta de un recurso. Se busca donde siempre (carpeta de trabajo) y,
        si no está, junto al script o al ejecutable empaquetado: el logo ya no
        desaparece si la app se abre desde otra carpeta."""
        bases = (os.getcwd(),
                 os.path.dirname(os.path.abspath(__file__)),
                 getattr(sys, "_MEIPASS", None))
        for base in bases:
            if base:
                candidate = os.path.join(base, relative)
                if os.path.exists(candidate):
                    return candidate
        return relative

    @staticmethod
    def load_logo(max_w=None, max_h=None):
        """PhotoImage del logo (o None). Con max_w/max_h se ajusta a ese
        recuadro conservando la proporción."""
        logo_path = Utils.resolve_path(Config.LOGO_PATH)
        if not PIL_AVAILABLE or not os.path.exists(logo_path):
            return None
        try:
            img = Image.open(logo_path).convert("RGB")
            if max_w and max_h:
                ratio = min(max_w / img.width, max_h / img.height)
                size = (max(1, round(img.width * ratio)), max(1, round(img.height * ratio)))
                img = img.resize(size, RESAMPLE_HQ)
            return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"No se pudo cargar el logo: {e}")
            return None

    _icon_photo = None
    _icon_tried = False

    @staticmethod
    def get_icon_photo():
        """Icono de ventana: se carga UNA vez y se comparte (antes se leía el
        archivo del logo desde disco por cada ventana que se abría)."""
        if not Utils._icon_tried:
            Utils._icon_tried = True
            Utils._icon_photo = Utils.load_logo(Config.ICON_MAX_PX, Config.ICON_MAX_PX)
        return Utils._icon_photo

    @staticmethod
    def set_window_icon(window, default=False):
        """Asigna el logo como icono. Con default=True (ventana principal) pasa a
        ser el icono por defecto de toda ventana que se cree después."""
        photo = Utils.get_icon_photo()
        if photo is None:
            return
        try:
            window.iconphoto(default, photo)
            window._icon_ref = photo
        except tk.TclError as e:
            print(f"No se pudo asignar el icono: {e}")

    @staticmethod
    def dark_titlebar(window):
        """Barra de título oscura en Windows (sin efecto en otros sistemas)."""
        if not IS_WIN:
            return
        try:
            import ctypes
            window.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
            value = ctypes.c_int(1)
            for attr in (20, 19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(
                        hwnd, attr, ctypes.byref(value), ctypes.sizeof(value)) == 0:
                    break
        except Exception:
            pass

    @staticmethod
    def write_error_log(text):
        try:
            os.makedirs(Config.DATA_FOLDER, exist_ok=True)
            with open(Config.ERROR_LOG, "a", encoding="utf-8") as f:
                f.write(f"[{Utils.now_iso()}]\n{text}\n")
        except OSError:
            pass

    @staticmethod
    def sanitize_job(job, fallback_name="Sin nombre"):
        """Normaliza un trabajo cargado de disco para que ningún clic
        se tope con datos faltantes o corruptos (KeyError, None, etc.)."""
        if not isinstance(job, dict):
            return None
        job.setdefault('name', fallback_name)
        if not isinstance(job['name'], str) or not job['name'].strip():
            job['name'] = fallback_name

        clean, seen = [], set()
        for el in job.get('elements') or []:
            if not isinstance(el, dict) or el.get('type') not in ('node', 'topic', 'image'):
                continue
            if not el.get('id') or el['id'] in seen:
                el['id'] = Utils.generate_id(el['type'])
            seen.add(el['id'])
            if el['type'] in ('node', 'image'):
                el['x'] = Utils.to_float(el.get('x'))
                el['y'] = Utils.to_float(el.get('y'))
            if el['type'] == 'node':
                el['rx'] = max(1.0, Utils.to_float(el.get('rx'), Config.NODE_RX_DEFAULT))
                el['ry'] = max(1.0, Utils.to_float(el.get('ry'), Config.NODE_RY_DEFAULT))
            clean.append(el)

        # Un tópico sin sus dos nodos no se puede ver ni seleccionar: se descarta
        node_ids = {e['id'] for e in clean if e['type'] == 'node'}
        job['elements'] = [
            e for e in clean
            if e['type'] != 'topic' or (e.get('fromId') in node_ids and e.get('toId') in node_ids)
        ]
        return job

    @staticmethod
    def build_description_entries(job):
        """Orden y numeración visual de las descripciones. Lo usan el panel
        lateral y el PDF (antes estaba duplicado)."""
        elements = job.get('elements', [])
        processed, ordered = set(), []
        for el in elements:
            if el['id'] in processed:
                continue
            ordered.append(el)
            processed.add(el['id'])
            if el['type'] == 'node':
                for t in elements:
                    if (t['type'] == 'topic' and t.get('fromId') == el['id']
                            and t['id'] not in processed):
                        ordered.append(t)
                        processed.add(t['id'])

        counters = {'node': 1, 'topic': 1, 'image': 1}
        labels = {'node': 'NODO', 'topic': 'TOPICO', 'image': 'IMAGEN'}
        entries = []
        for el in ordered:
            kind = el['type']
            short_id = str(counters[kind])
            counters[kind] += 1
            rows = []
            if kind == 'node':
                rows.append(("Tipo:", el.get('nodeType', 'Publicador')))
            rows.append(("Nombre:", el.get('name', '')))
            rows.append(("Desc:", el.get('desc', '')))
            entries.append({'el': el, 'label': labels[kind], 'short_id': short_id, 'rows': rows})
        return entries

    @staticmethod
    @functools.lru_cache(maxsize=16)
    def get_pil_font(size, bold=True):
        if not PIL_AVAILABLE:
            return None
        names = (["consolab.ttf", "DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf",
                  "arialbd.ttf", "Arial Bold.ttf"]
                 if bold else
                 ["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf",
                  "arial.ttf", "Arial.ttf"])
        for name in names:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


# =========================================
# SECCIÓN: DECORADORES
# =========================================
def guarded(method):
    """Evita reentradas: mientras un diálogo/exportación está abierto, los
    clics repetidos sobre botones o atajos se ignoran en lugar de apilarse."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        if self._busy:
            return None
        self._busy = True
        try:
            return method(self, *args, **kwargs)
        finally:
            self._busy = False
    return wrapper


# =========================================
# SECCIÓN: DATA SERVICE (Persistencia)
# =========================================
class DataService:
    def __init__(self):
        self.jobs = []
        self.current_job_id = None
        self.current_job_folder = None
        os.makedirs(Config.DATA_FOLDER, exist_ok=True)

    def init(self):
        self.load_jobs_metadata()

    # ---------- E/S atómica ----------
    @staticmethod
    def _atomic_write_bytes(path, data):
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)

    @staticmethod
    def _atomic_write_json(path, data):
        payload = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
        DataService._atomic_write_bytes(path, payload)

    # ---------- Metadata ----------
    def _scan_jobs(self):
        jobs, seen_ids = [], set()
        try:
            folders = sorted(os.listdir(Config.DATA_FOLDER))
        except OSError as e:
            print(f"Error listando trabajos: {e}")
            return jobs

        for folder_name in folders:
            folder_path = os.path.join(Config.DATA_FOLDER, folder_name)
            json_path = os.path.join(folder_path, f"{folder_name}.json")
            if not (os.path.isdir(folder_path) and os.path.exists(json_path)):
                continue
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    job_data = json.load(f)
            except (OSError, ValueError) as e:
                # Un JSON dañado ya no impide cargar el resto de trabajos
                print(f"Trabajo ilegible '{folder_name}': {e}")
                continue
            if not isinstance(job_data, dict):
                continue

            job_id = job_data.get('id') or folder_name
            if job_id in seen_ids:
                job_id = folder_name
            seen_ids.add(job_id)
            name = job_data.get('name')
            jobs.append({
                'id': job_id,
                'folder_name': folder_name,
                'name': name if isinstance(name, str) and name.strip() else 'Sin nombre',
                'createdAt': job_data.get('createdAt', ''),
                'updatedAt': job_data.get('updatedAt', ''),
                'elements_count': len(job_data.get('elements') or [])
            })
        return jobs

    def refresh_jobs(self):
        self.jobs = self._scan_jobs()
        self.jobs.sort(key=lambda x: x['name'].lower())
        if self.jobs and not any(j['id'] == self.current_job_id for j in self.jobs):
            self.current_job_id = self.jobs[0]['id']
            self.current_job_folder = self.jobs[0]['folder_name']

    def load_jobs_metadata(self):
        self.refresh_jobs()
        if not self.jobs:
            self.create_new_job_folder("Trabajo 1")

    def get_next_folder_name(self):
        i = 1
        while True:
            folder_name = f"trabajo_{i}"
            if not os.path.exists(os.path.join(Config.DATA_FOLDER, folder_name)):
                return folder_name
            i += 1

    def create_new_job_folder(self, name):
        name = (name or "").strip() or Config.DEFAULT_JOB_NAME
        folder_name = self.get_next_folder_name()
        folder_path = os.path.join(Config.DATA_FOLDER, folder_name)
        os.makedirs(os.path.join(folder_path, "imagenes"), exist_ok=True)

        new_job = {
            'id': Utils.generate_id('job'),
            'name': name[:Config.MAX_NAME_LEN],
            'createdAt': Utils.now_iso(),
            'updatedAt': Utils.now_iso(),
            'elements': []
        }
        self._atomic_write_json(os.path.join(folder_path, f"{folder_name}.json"), new_job)
        self.refresh_jobs()
        return new_job['id']

    def load_job_data(self, job_id):
        job_meta = next((j for j in self.jobs if j['id'] == job_id), None)
        if not job_meta:
            return None

        folder_name = job_meta['folder_name']
        json_path = os.path.join(Config.DATA_FOLDER, folder_name, f"{folder_name}.json")

        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                job_data = json.load(f)
            job_data = Utils.sanitize_job(job_data, job_meta['name'])
            if job_data is None:
                return None

            img_folder = os.path.join(Config.DATA_FOLDER, folder_name, "imagenes")
            for el in job_data['elements']:
                if el['type'] != 'image':
                    continue
                file_name = el.get('file_name') or f"{el['id']}.png"
                el['file_name'] = file_name
                img_path = os.path.join(img_folder, file_name)
                if os.path.exists(img_path):
                    with open(img_path, "rb") as img_file:
                        b64 = base64.b64encode(img_file.read()).decode('utf-8')
                    el['dataUrl'] = f"data:image/png;base64,{b64}"

            self.current_job_id = job_id
            self.current_job_folder = folder_name
            return job_data
        except Exception as e:
            print(f"Error cargando datos del trabajo: {e}")
            return None

    def save_current_job(self, job_data):
        """Guarda el trabajo actual. Devuelve True si se escribió en disco."""
        if not self.current_job_folder or not job_data:
            return False

        folder_path = os.path.join(Config.DATA_FOLDER, self.current_job_folder)
        # Si la carpeta fue eliminada, NO se vuelve a crear (evita trabajos "fantasma")
        if not os.path.isdir(folder_path):
            return False
        img_folder = os.path.join(folder_path, "imagenes")
        os.makedirs(img_folder, exist_ok=True)

        elements_to_save, referenced = [], set()
        for el in job_data.get('elements', []):
            item = {k: v for k, v in el.items() if k != 'dataUrl'}
            if el.get('type') == 'image':
                file_name = el.get('file_name') or f"{el['id']}.png"
                item['file_name'] = file_name
                referenced.add(file_name)
                img_path = os.path.join(img_folder, file_name)
                data_url = el.get('dataUrl')
                # Solo se escribe la imagen si aún no existe en disco
                # (antes se reescribían TODAS las imágenes en cada clic)
                if data_url and not os.path.exists(img_path):
                    b64 = data_url.split(',', 1)[1] if ',' in data_url else data_url
                    self._atomic_write_bytes(img_path, base64.b64decode(b64))
            elements_to_save.append(item)

        job_to_save = {k: v for k, v in job_data.items() if k != 'elements'}
        job_to_save['elements'] = elements_to_save
        job_to_save['updatedAt'] = Utils.now_iso()

        json_path = os.path.join(folder_path, f"{self.current_job_folder}.json")
        self._atomic_write_json(json_path, job_to_save)

        for j in self.jobs:
            if j['id'] == self.current_job_id:
                j['updatedAt'] = job_to_save['updatedAt']
                j['elements_count'] = len(elements_to_save)
                j['name'] = job_to_save.get('name', j['name'])
                break
        self.jobs.sort(key=lambda x: x['name'].lower())

        self._cleanup_orphan_images(img_folder, referenced)
        return True

    def _cleanup_orphan_images(self, img_folder, referenced):
        """Borra imágenes de elementos que ya fueron eliminados."""
        try:
            for file_name in os.listdir(img_folder):
                if file_name.endswith(".png") and file_name not in referenced:
                    try:
                        os.remove(os.path.join(img_folder, file_name))
                    except OSError:
                        pass
        except OSError:
            pass

    def get_next_image_name(self, job_folder_name):
        img_folder = os.path.join(Config.DATA_FOLDER, job_folder_name, "imagenes")
        i = 1
        while True:
            file_name = f"{job_folder_name}_imagen_{i}.png"
            if not os.path.exists(os.path.join(img_folder, file_name)):
                return file_name
            i += 1

    def delete_job(self, job_id):
        job_meta = next((j for j in self.jobs if j['id'] == job_id), None)
        if not job_meta:
            return
        if job_id == self.current_job_id:
            # Se suelta el trabajo actual ANTES de borrar: ningún guardado
            # posterior puede volver a crear su carpeta.
            self.current_job_id = None
            self.current_job_folder = None
        folder_path = os.path.join(Config.DATA_FOLDER, job_meta['folder_name'])
        try:
            if os.path.exists(folder_path):
                shutil.rmtree(folder_path)
        finally:
            self.refresh_jobs()


# =========================================
# SECCIÓN: MOTOR DE DIBUJO (Canvas Tkinter)
# =========================================
class CanvasEngine:
    def __init__(self, canvas_widget, app_instance):
        self.canvas = canvas_widget
        self.app = app_instance
        self.loaded_images_cache = {}
        self._failed_images = set()
        self._draw_pending = False
        self.transform = {'x': 0, 'y': 0, 'scale': 1, 'minScale': 0.2, 'maxScale': 3}

    @property
    def selected_id(self):
        """Única fuente de verdad: la selección vive en la app."""
        return self.app.selected_id

    # ---------- Control de vista / caché ----------
    def reset_view(self):
        self.transform.update({'x': 0, 'y': 0, 'scale': 1})

    def clear_image_cache(self):
        self.loaded_images_cache.clear()
        self._failed_images.clear()

    def drop_image_cache(self, ids):
        for i in ids:
            self.loaded_images_cache.pop(i, None)
            self._failed_images.discard(i)

    def request_draw(self):
        """Agrupa muchos pedidos de redibujo (mouse move, rueda) en uno solo."""
        if self._draw_pending:
            return
        self._draw_pending = True
        self.canvas.after_idle(self._draw_now)

    def _draw_now(self):
        self._draw_pending = False
        try:
            self.draw()
        except tk.TclError:
            pass  # el canvas ya no existe (ventana cerrándose)

    # ---------- Geometría ----------
    @staticmethod
    def _node_radii(node):
        rx = max(1.0, Utils.to_float(node.get('rx'), Config.NODE_RX_DEFAULT))
        ry = max(1.0, Utils.to_float(node.get('ry'), Config.NODE_RY_DEFAULT))
        return rx, ry

    @staticmethod
    def _arrow_points(x1, y1, x2, y2, size=8):
        angle = math.atan2(y2 - y1, x2 - x1)
        return [
            x2, y2,
            x2 - size * math.cos(angle - math.pi / 6), y2 - size * math.sin(angle - math.pi / 6),
            x2 - size * math.cos(angle + math.pi / 6), y2 - size * math.sin(angle + math.pi / 6),
        ]

    def draw_arrow(self, x1, y1, x2, y2, color="#000000"):
        self.canvas.create_polygon(*self._arrow_points(x1, y1, x2, y2), fill=color, outline="")

    def border_point(self, node, target_x, target_y):
        """Punto del borde de la elipse en la dirección del objetivo
        (antes usaba el ángulo paramétrico y la línea no apuntaba al centro)."""
        rx, ry = self._node_radii(node)
        dx = target_x - node['x']
        dy = target_y - node['y']
        if dx == 0 and dy == 0:
            return {'x': node['x'], 'y': node['y']}
        k = 1.0 / math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
        return {'x': node['x'] + dx * k, 'y': node['y'] + dy * k}

    # ---------- Geometría de tópicos (fuente única: dibujo, clic y exportación) ----------
    @staticmethod
    def _curve_level(index):
        """0 -> recto; 1 -> arco arriba; 2 -> arco abajo; 3 -> arriba (más afuera)..."""
        if index == 0:
            return 0
        return (index + 1) // 2 if index % 2 == 1 else -(index // 2)

    def _topic_geometry(self, fn, tn, level):
        """Puntos (en coordenadas de mundo) de un tópico fn -> tn.
        level 0 = recta entre bordes; level != 0 = arco (Bézier cuadrática).
        La dirección canónica del par es izquierda -> derecha, así el nivel +1
        queda SIEMPRE arriba y el -1 abajo, sin importar hacia dónde apunte cada tópico."""
        dx, dy = tn['x'] - fn['x'], tn['y'] - fn['y']
        dist = math.hypot(dx, dy)

        if level == 0 or dist < 1e-6:
            p1 = self.border_point(fn, tn['x'], tn['y'])
            p2 = self.border_point(tn, fn['x'], fn['y'])
            p1, p2 = (p1['x'], p1['y']), (p2['x'], p2['y'])
            return {'points': [p1, p2], 'ctrl': None, 'tip_from': p1, 'tip': p2,
                    'label': ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2),
                    'label_dir': (0.0, -1.0)}

        ux, uy = dx / dist, dy / dist
        if ux < 0 or (ux == 0 and uy < 0):
            ux, uy = -ux, -uy
        nx, ny = uy, -ux                       # normal: "arriba" cuando va de izquierda a derecha
        sign = 1 if level > 0 else -1
        step = max(Config.TOPIC_CURVE_MIN,
                   min(Config.TOPIC_CURVE_MAX, dist * Config.TOPIC_CURVE_RATIO))
        off = 2 * abs(level) * step * sign     # el punto de control está al doble de la altura del arco
        cx = (fn['x'] + tn['x']) / 2 + nx * off
        cy = (fn['y'] + tn['y']) / 2 + ny * off

        # Los extremos salen del borde de cada elipse hacia el punto de control
        p1 = self.border_point(fn, cx, cy)
        p2 = self.border_point(tn, cx, cy)
        p1, p2 = (p1['x'], p1['y']), (p2['x'], p2['y'])

        n = max(4, Config.TOPIC_CURVE_STEPS)
        pts = []
        for i in range(n + 1):
            t = i / n
            a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
            pts.append((a * p1[0] + b * cx + c * p2[0], a * p1[1] + b * cy + c * p2[1]))
        apex = (0.25 * p1[0] + 0.5 * cx + 0.25 * p2[0], 0.25 * p1[1] + 0.5 * cy + 0.25 * p2[1])
        return {'points': pts, 'ctrl': (cx, cy), 'tip_from': (cx, cy), 'tip': p2,
                'label': apex, 'label_dir': (nx * sign, ny * sign)}

    def topic_geometries(self, elements):
        """Lista [(topic, geom)] en el orden de los elementos. Los tópicos que unen
        el mismo par de nodos (en cualquier sentido) se reparten: recto, arriba, abajo..."""
        by_id = {el['id']: el for el in elements}
        result = []

        # Agrupamos y ordenamos por nombre para que el primero siempre sea el recto
        # y los demás sigan un orden visual consistente (topic_1, topic_2, ...)
        topics_by_pair = {}
        for topic in elements:
            if topic['type'] != 'topic':
                continue
            fn, tn = by_id.get(topic.get('fromId')), by_id.get(topic.get('toId'))
            if not fn or not tn or fn['type'] != 'node' or tn['type'] != 'node':
                continue
            key = frozenset((fn['id'], tn['id']))
            topics_by_pair.setdefault(key, []).append((topic, fn, tn))

        for key, group in topics_by_pair.items():
            group.sort(key=lambda x: x[0].get('name', ''))
            for idx, (topic, fn, tn) in enumerate(group):
                level = self._curve_level(idx)
                result.append((topic, self._topic_geometry(fn, tn, level)))
        return result

    @staticmethod
    def _label_point(geom, anchor, straight_gap, curved_gap):
        """Centro de la etiqueta: sobre la recta (como antes) o fuera del arco."""
        gap = curved_gap if geom['ctrl'] else straight_gap
        return anchor[0] + geom['label_dir'][0] * gap, anchor[1] + geom['label_dir'][1] * gap

    def to_screen(self, x, y):
        return (x * self.transform['scale'] + self.transform['x'],
                y * self.transform['scale'] + self.transform['y'])

    def to_world(self, sx, sy):
        return ((sx - self.transform['x']) / self.transform['scale'],
                (sy - self.transform['y']) / self.transform['scale'])

    # ---------- Imágenes ----------
    def ensure_image_cache(self, img_data):
        if not PIL_AVAILABLE:
            return None
        img_id = img_data['id']
        cache = self.loaded_images_cache.get(img_id)
        if cache:
            return cache
        if img_id in self._failed_images:
            return None

        b64 = img_data.get('dataUrl', '')
        if not b64:
            self._failed_images.add(img_id)
            return None
        try:
            if ',' in b64:
                b64 = b64.split(',', 1)[1]
            pil_img = Image.open(BytesIO(base64.b64decode(b64)))
            pil_img.load()
            pil_img = pil_img.convert("RGBA")
            w, h = pil_img.size
            ratio = min(Config.IMG_MAX_W / w, Config.IMG_MAX_H / h)
            base_w = max(1, int(w * ratio))
            base_h = max(1, int(h * ratio))

            # La fuente se reduce al zoom máximo: ahorra memoria y acelera el zoom
            max_scale = self.transform['maxScale']
            src_w, src_h = int(base_w * max_scale) + 1, int(base_h * max_scale) + 1
            if w > src_w or h > src_h:
                pil_img = pil_img.resize((src_w, src_h), RESAMPLE_HQ)

            cache = {'pil_img': pil_img, 'base_w': base_w, 'base_h': base_h,
                     'scale_key': None, 'photo': None, 'scaled_w': base_w, 'scaled_h': base_h}
            self.loaded_images_cache[img_id] = cache
            return cache
        except Exception as e:
            print(f"Error cargando imagen: {e}")
            self._failed_images.add(img_id)   # no reintentar (ni imprimir) en cada redibujo
            return None

    def _update_photo(self, cache, scale):
        key = round(scale, 3)
        if cache['scale_key'] != key or cache['photo'] is None:
            sw = max(1, int(cache['base_w'] * scale))
            sh = max(1, int(cache['base_h'] * scale))
            resized = cache['pil_img'].resize((sw, sh), RESAMPLE_FAST)
            cache['photo'] = ImageTk.PhotoImage(resized)
            cache['scale_key'] = key
            cache['scaled_w'] = sw
            cache['scaled_h'] = sh

    def image_size(self, img_data):
        cache = self.ensure_image_cache(img_data)
        if cache:
            return cache['base_w'], cache['base_h']
        return Config.IMG_MAX_W, Config.IMG_MAX_H

    # ---------- Dibujo ----------
    def draw(self):
        c = self.canvas
        c.delete("all")
        job = self.app.current_job_data
        if not job:
            return

        t = self.transform
        scale = t['scale']
        elements = job['elements']
        sel = self.selected_id
        family = Theme.WORK_FONT
        font_bold = (family, max(6, int(round(10 * scale))), "bold")

        for topic, geom in self.topic_geometries(elements):
            pts = [self.to_screen(x, y) for x, y in geom['points']]
            tip_from = self.to_screen(*geom['tip_from'])
            tip = self.to_screen(*geom['tip'])

            is_sel = (sel == topic['id'])
            color = Theme.SELECTION if is_sel else "#000000"
            # smooth=True da un acabado perfecto a las curvas de Bezier en el Canvas
            c.create_line(*[v for p in pts for v in p], fill=color, width=2 if is_sel else 1, smooth=True)
            self.draw_arrow(tip_from[0], tip_from[1], tip[0], tip[1], color)

            lx, ly = self._label_point(geom, self.to_screen(*geom['label']),
                                       8, 6 + 6 * scale)
            c.create_text(lx, ly, text=topic.get('name', '/topic'),
                          fill=color, font=font_bold)

        for img_data in elements:
            if img_data['type'] != 'image':
                continue
            sx, sy = self.to_screen(img_data['x'], img_data['y'])
            cache = self.ensure_image_cache(img_data)
            if cache:
                self._update_photo(cache, scale)
                c.create_image(sx, sy, anchor='nw', image=cache['photo'])
                w, h = cache['scaled_w'], cache['scaled_h']
            else:
                # Imagen ausente o ilegible: se dibuja un marcador (antes era invisible
                # pero seguía siendo "clicable")
                w, h = Config.IMG_MAX_W * scale, Config.IMG_MAX_H * scale
                c.create_rectangle(sx, sy, sx + w, sy + h, fill="#F5F5F5",
                                   outline="#999999", dash=(4, 3))
                c.create_text(sx + w / 2, sy + h / 2, text="Imagen no disponible",
                              fill="#888888", font=(family, max(6, int(round(8 * scale)))))

            is_sel = (sel == img_data['id'])
            c.create_rectangle(sx, sy, sx + w, sy + h,
                               outline=Theme.SELECTION if is_sel else "#000000",
                               width=2 if is_sel else 1)

        for node in elements:
            if node['type'] != 'node':
                continue
            sx, sy = self.to_screen(node['x'], node['y'])
            rx, ry = self._node_radii(node)
            rx, ry = rx * scale, ry * scale
            is_sel = (sel == node['id'])
            c.create_oval(sx - rx, sy - ry, sx + rx, sy + ry, fill="#ffffff",
                          outline=Theme.SELECTION if is_sel else "#000000",
                          width=2 if is_sel else 1)
            c.create_text(sx, sy, text=node.get('name', 'Nodo'), fill="#000000", font=font_bold)

    # ---------- Detección de clic ----------
    def get_node_at(self, x, y):
        job = self.app.current_job_data
        if not job:
            return None
        for el in reversed(job['elements']):
            if el['type'] != 'node':
                continue
            rx, ry = self._node_radii(el)
            dx, dy = x - el['x'], y - el['y']
            if (dx * dx) / (rx * rx) + (dy * dy) / (ry * ry) <= 1:
                return el
        return None

    @staticmethod
    def _dist_point_segment(px, py, ax, ay, bx, by):
        abx, aby = bx - ax, by - ay
        len2 = abx * abx + aby * aby
        if len2 == 0:
            return math.hypot(px - ax, py - ay)
        t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / len2))
        return math.hypot(px - (ax + t * abx), py - (ay + t * aby))

    def get_connection_at(self, x, y):
        """Ahora se puede hacer clic sobre toda la línea (no solo su punto medio)
        y la zona de clic coincide con lo que realmente se dibuja."""
        job = self.app.current_job_data
        if not job:
            return None
        scale = max(self.transform['scale'], 0.01)
        tol = Config.HIT_TOLERANCE_PX / scale
        for topic, geom in reversed(self.topic_geometries(job['elements'])):
            pts = geom['points']
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                if self._dist_point_segment(x, y, ax, ay, bx, by) <= tol:
                    return topic
            lx, ly = self._label_point(geom, geom['label'], 8 / scale, (6 + 6 * scale) / scale)
            if math.hypot(x - lx, y - ly) <= 2.5 * tol:
                return topic   # zona de la etiqueta
        return None

    def get_image_at(self, x, y):
        job = self.app.current_job_data
        if not job:
            return None
        for el in reversed(job['elements']):
            if el['type'] != 'image':
                continue
            img_w, img_h = self.image_size(el)
            if el['x'] <= x <= el['x'] + img_w and el['y'] <= y <= el['y'] + img_h:
                return el
        return None

    # ---------- Render para exportar ----------
    def content_bbox(self):
        job = self.app.current_job_data
        if not job:
            return None
        xs0, ys0, xs1, ys1 = [], [], [], []
        for el in job['elements']:
            if el['type'] == 'node':
                rx, ry = self._node_radii(el)
                xs0.append(el['x'] - rx); xs1.append(el['x'] + rx)
                ys0.append(el['y'] - ry); ys1.append(el['y'] + ry)
            elif el['type'] == 'image':
                w, h = self.image_size(el)
                xs0.append(el['x']); xs1.append(el['x'] + w)
                ys0.append(el['y']); ys1.append(el['y'] + h)
        # Los arcos y sus etiquetas pueden sobresalir de los nodos
        for topic, geom in self.topic_geometries(job['elements']):
            for px, py in geom['points']:
                xs0.append(px); xs1.append(px); ys0.append(py); ys1.append(py)
            lx, ly = self._label_point(geom, geom['label'], 10, 12)
            half_w = 4 * len(topic.get('name', ''))
            xs0.append(lx - half_w); xs1.append(lx + half_w)
            ys0.append(ly - 9); ys1.append(ly + 9)
        if not xs0:
            return None
        return min(xs0), min(ys0), max(xs1), max(ys1)

    @staticmethod
    def _pil_text_centered(draw, xy, text, font):
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        draw.text((xy[0] - (right - left) / 2 - left, xy[1] - (bottom - top) / 2 - top),
                  text, font=font, fill="#000000")

    def render_to_pil(self, max_px=Config.EXPORT_MAX_PX, margin=Config.EXPORT_MARGIN):
        """Imagen de TODO el diagrama (no solo de lo visible en pantalla).
        La usan 'Descargar imagen' y 'Descargar PDF' (antes eran dos copias)."""
        if not PIL_AVAILABLE:
            return None
        bbox = self.content_bbox()
        job = self.app.current_job_data
        if not bbox or not job:
            return None

        x0, y0, x1, y1 = bbox
        x0, y0, x1, y1 = x0 - margin, y0 - margin, x1 + margin, y1 + margin
        w, h = x1 - x0, y1 - y0
        scale = min(2.0, max_px / max(w, h))
        out_w, out_h = max(1, int(math.ceil(w * scale))), max(1, int(math.ceil(h * scale)))

        img = Image.new("RGB", (out_w, out_h), "#FFFFFF")
        draw = ImageDraw.Draw(img)
        font = Utils.get_pil_font(max(8, int(11 * scale)))
        line_w = 2 if scale >= 1.5 else 1
        elements = job['elements']

        def tp(x, y):
            return ((x - x0) * scale, (y - y0) * scale)

        for topic, geom in self.topic_geometries(elements):
            pts = [tp(x, y) for x, y in geom['points']]
            tf, tt = tp(*geom['tip_from']), tp(*geom['tip'])
            draw.line(pts, fill="#000000", width=line_w, joint="curve")
            draw.polygon(self._arrow_points(tf[0], tf[1], tt[0], tt[1], 8 * scale), fill="#000000")
            self._pil_text_centered(draw,
                                    self._label_point(geom, tp(*geom['label']), 10 * scale, 12 * scale),
                                    topic.get('name', ''), font)

        for img_data in elements:
            if img_data['type'] != 'image':
                continue
            sx, sy = tp(img_data['x'], img_data['y'])
            bw, bh = self.image_size(img_data)
            cache = self.ensure_image_cache(img_data)
            if cache:
                resized = cache['pil_img'].resize(
                    (max(1, int(bw * scale)), max(1, int(bh * scale))), RESAMPLE_HQ)
                img.paste(resized, (int(sx), int(sy)), resized)   # respeta transparencia
            draw.rectangle([sx, sy, sx + bw * scale, sy + bh * scale],
                           outline="#000000", width=line_w)

        for node in elements:
            if node['type'] != 'node':
                continue
            sx, sy = tp(node['x'], node['y'])
            rx, ry = self._node_radii(node)
            rx, ry = rx * scale, ry * scale
            draw.ellipse([sx - rx, sy - ry, sx + rx, sy + ry], fill="#FFFFFF",
                         outline="#000000", width=line_w)
            self._pil_text_centered(draw, (sx, sy), node.get('name', ''), font)

        return img


# =========================================
# SECCIÓN: EXPORTADOR PDF
# =========================================
class PdfExporter:
    MARGIN = 40
    BOTTOM = 40
    COL1_W = 80
    PAD = 5
    ROW_H = 14
    CELL_PAD_Y = 5
    FONT = "Helvetica"
    FONT_B = "Helvetica-Bold"
    SIZE = 10

    @staticmethod
    def _clean(text):
        text = "" if text is None else str(text)
        text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ")
        # Helvetica solo soporta Latin-1/CP1252: caracteres raros -> '?'
        return text.encode("cp1252", "replace").decode("cp1252")

    @classmethod
    def _wrap(cls, text, width):
        """Devuelve [(linea, justificar)]. La última línea de cada párrafo
        no se justifica (antes se estiraba la línea previa a un salto)."""
        result = []
        for para in cls._clean(text).split("\n"):
            lines = simpleSplit(para, cls.FONT, cls.SIZE, width) or [""]
            for i, line in enumerate(lines):
                result.append((line, i < len(lines) - 1))
        return result

    @classmethod
    def build(cls, path, job_name, diagram_img, entries):
        c = pdfcanvas.Canvas(path, pagesize=letter)
        width, height = letter
        M = cls.MARGIN
        table_w = width - M * 2
        col2_w = table_w - cls.COL1_W
        text_w = col2_w - cls.PAD * 2
        state = {'y': height - M}

        def new_page():
            c.showPage()
            c.setFont(cls.FONT_B, 16)
            c.drawString(M, height - M, "DESCRIPCIONES (Continuación)")
            state['y'] = height - M - 40

        # --- 1. Diagrama ---
        if diagram_img is not None:
            iw, ih = diagram_img.size
            ratio = min((width - 2 * M) / iw, (height - 2 * M - 60) / ih)
            dw, dh = iw * ratio, ih * ratio
            buf = BytesIO()
            diagram_img.save(buf, format="PNG")
            buf.seek(0)
            c.drawImage(ImageReader(buf), M, state['y'] - dh, width=dw, height=dh)
            state['y'] -= dh + 30
        else:
            state['y'] -= 20

        # --- 2. Título y tablas ---
        if state['y'] < 100:
            c.showPage()
            state['y'] = height - M
        c.setFont(cls.FONT_B, 16)
        c.drawString(M, state['y'], cls._clean(f"DESCRIPCIONES - {job_name}"))
        state['y'] -= 40

        fresh_page_body = height - M - cls.BOTTOM - 80
        min_first = 30 + cls.ROW_H + 2 * cls.CELL_PAD_Y

        for entry in entries:
            title = f"{entry['label']}: {entry['short_id']}"
            rows = [(k, cls._wrap(v, text_w)) for k, v in entry['rows']]
            total = sum(len(w) * cls.ROW_H + 2 * cls.CELL_PAD_Y for _, w in rows) + 30

            # Mantener la tabla junta si cabe en una página; si no, partirla por filas
            if state['y'] - total < cls.BOTTOM and (
                    total <= fresh_page_body or state['y'] - min_first < cls.BOTTOM):
                new_page()

            c.setFont(cls.FONT_B, 12)
            c.drawString(M, state['y'], cls._clean(title))
            state['y'] -= 10

            for key, wrapped in rows:
                idx, first = 0, True
                while idx < len(wrapped):
                    avail = int((state['y'] - cls.BOTTOM - 2 * cls.CELL_PAD_Y) // cls.ROW_H)
                    if avail < 1:
                        new_page()          # una descripción larga ya no se sale de la hoja
                        continue
                    chunk = wrapped[idx: idx + avail]
                    row_h = len(chunk) * cls.ROW_H + 2 * cls.CELL_PAD_Y
                    y = state['y']

                    c.setFillColor(colors.HexColor("#F0F0F0"))
                    c.rect(M, y - row_h, cls.COL1_W, row_h, fill=1, stroke=1)
                    c.setFillColor(colors.white)
                    c.rect(M + cls.COL1_W, y - row_h, col2_w, row_h, fill=1, stroke=1)

                    c.setFillColor(colors.black)
                    c.setFont(cls.FONT, cls.SIZE)
                    if first:
                        c.drawString(M + cls.PAD, y - cls.CELL_PAD_Y - 10, cls._clean(key))

                    for i, (line, justify) in enumerate(chunk):
                        line_y = y - cls.CELL_PAD_Y - 10 - i * cls.ROW_H
                        x = M + cls.COL1_W + cls.PAD
                        words = line.split()
                        if justify and len(words) > 1:
                            words_w = sum(c.stringWidth(w, cls.FONT, cls.SIZE) for w in words)
                            space = (text_w - words_w) / (len(words) - 1)
                            normal = c.stringWidth(" ", cls.FONT, cls.SIZE)
                            if 0 < space <= normal * 4:
                                for j, word in enumerate(words):
                                    c.drawString(x, line_y, word)
                                    x += c.stringWidth(word, cls.FONT, cls.SIZE) + space
                                continue
                        c.drawString(x, line_y, line)

                    state['y'] -= row_h
                    idx += len(chunk)
                    first = False
            state['y'] -= 15

        c.save()


# =========================================
# SECCIÓN: COMPONENTES DE INTERFAZ
# =========================================
BUTTON_VARIANTS = {
    # variante: (fondo, fondo al pasar el mouse, texto, borde, tipografía)
    "ghost": ("SURFACE2", "HOVER", "TEXT", "BORDER", "FONT_UI"),
    "accent": ("ACCENT", "ACCENT_HOVER", "#ffffff", "ACCENT", "FONT_UI_BOLD"),
    "danger": ("SURFACE2", "HOVER", "ERROR", "BORDER", "FONT_UI"),
}


class FlatButton(tk.Label):
    """Botón plano basado en Label, con la misma interfaz que usa la app (configure,
    invoke, foco con Tab, espacio). Solo se usa en macOS, donde tk.Button ignora
    los colores y dejaría texto claro sobre fondo claro."""

    def __init__(self, parent, text, command, **options):
        options.setdefault("takefocus", True)
        super().__init__(parent, text=text, **options)
        self._command = command
        self.bind("<ButtonPress-1>", lambda e: self.configure(bg=self.cget("activebackground")))
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<space>", lambda e: self.invoke())

    def _on_release(self, event):
        # Solo se activa si se suelta el mouse dentro del botón (como tk.Button)
        if 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.invoke()

    def invoke(self):
        if self._command is not None:
            return self._command()
        return None


def create_button(parent, text, command, variant="ghost"):
    """Botón plano con el estilo de la app. Guarda sus colores base/hover en el
    propio botón para poder restaurarlos al salir el mouse (y al cambiar de modo)."""
    def resolve(name):
        return getattr(Theme, name, name)

    bg, hover, fg, border, font = (resolve(v) for v in BUTTON_VARIANTS[variant])
    button_class = FlatButton if USE_FLAT_BUTTONS else tk.Button
    btn = button_class(parent, text=text, command=command,
                       bg=bg, fg=fg, activebackground=hover, activeforeground=fg,
                       font=font, relief=tk.FLAT, bd=0,
                       highlightthickness=1, highlightbackground=border,
                       highlightcolor=Theme.ACCENT_HOVER,       # aro visible al navegar con Tab
                       padx=14, pady=5)
    btn.base_bg = bg
    btn.hover_bg = hover
    btn.bind("<Enter>", lambda e: btn.configure(bg=btn.hover_bg))
    btn.bind("<Leave>", lambda e: btn.configure(bg=btn.base_bg))
    return btn


def create_field_label(parent, text, fg=None):
    """Etiqueta de campo (mayúsculas pequeñas) compartida por todas las ventanas."""
    lbl = tk.Label(parent, text=text, bg=Theme.BG, fg=fg or Theme.MUTED,
                   font=Theme.FONT_SECTION)
    lbl.pack(anchor=tk.W, pady=(8, 5))
    return lbl


def create_entry(parent, variable):
    """Campo de texto de una línea con el estilo de la app."""
    entry = tk.Entry(parent, textvariable=variable, bg=Theme.SURFACE, fg=Theme.TEXT,
                     insertbackground=Theme.TEXT, font=Theme.FONT_UI, relief=tk.FLAT, bd=0,
                     selectbackground=Theme.ACCENT_DIM, selectforeground="#ffffff",
                     highlightthickness=1, highlightbackground=Theme.BORDER,
                     highlightcolor=Theme.ACCENT)
    entry.pack(fill=tk.X, ipady=6)
    return entry


# =========================================
# SECCIÓN: VENTANAS SECUNDARIAS (misma identidad que la ventana principal)
# =========================================
class ThemedWindow(tk.Toplevel):
    """Base de TODA ventana secundaria: fondo negro, logo como icono, barra de
    título oscura, centrada sobre su ventana padre y modal. Al cerrarse devuelve
    el control a la ventana que lo tenía (p. ej. una confirmación abierta desde
    el modal de edición ya no deja a éste sin bloqueo modal)."""

    _open_windows = []

    def __init__(self, parent, title, width, height=None, resizable=False):
        parent = parent.winfo_toplevel() if parent is not None else tk._default_root
        super().__init__(parent)
        self.withdraw()                      # evita parpadeo mientras se construye
        self._parent = parent
        self._width, self._height = width, height
        self._closing = False                # evita doble guardado / doble cierre
        self._destroyed = False
        self._prev_grab = None
        self._default = None                 # botón que activa Enter
        self.result = None

        self.title(title)
        self.configure(bg=Theme.BG)
        self.resizable(resizable, resizable)
        if height is not None:
            self.geometry(f"{width}x{height}")
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.bind("<Escape>", lambda e: self.destroy())
        Utils.set_window_icon(self)
        ThemedWindow._open_windows.append(self)

    # ---------- Registro de ventanas abiertas ----------
    @classmethod
    def _alive(cls):
        alive = []
        for w in cls._open_windows:
            try:
                if w.winfo_exists():
                    alive.append(w)
            except tk.TclError:
                pass
        cls._open_windows = alive
        return alive

    @classmethod
    def any_open(cls):
        return bool(cls._alive())

    @classmethod
    def raise_last(cls):
        alive = cls._alive()
        if alive:
            try:
                alive[-1].lift()
                alive[-1].focus_set()
            except tk.TclError:
                pass

    # ---------- Mostrar / cerrar ----------
    def present(self, focus=None):
        """Centra, aplica la barra oscura, muestra la ventana y toma el foco modal."""
        if self._height is None:             # alto automático según el contenido
            self.update_idletasks()
            self._height = self.winfo_reqheight()
        self._center_on_parent()
        Utils.dark_titlebar(self)
        self.deiconify()
        self._safe_grab()
        if focus is not None:
            try:
                focus.focus_set()
            except tk.TclError:
                pass

    def _center_on_parent(self):
        try:
            self.update_idletasks()
            w, h, p = self._width, self._height, self._parent
            if p.winfo_viewable():
                x = p.winfo_rootx() + (p.winfo_width() - w) // 2
                y = p.winfo_rooty() + (p.winfo_height() - h) // 3
            else:                            # padre minimizado: centrar en pantalla
                x = (self.winfo_screenwidth() - w) // 2
                y = (self.winfo_screenheight() - h) // 3
            self.geometry(f"{w}x{h}+{max(0, x)}+{max(0, y)}")
        except tk.TclError:
            pass

    def _safe_grab(self):
        # grab_set() falla en algunos sistemas si la ventana aún no es visible
        try:
            self._prev_grab = self.grab_current()
        except (tk.TclError, KeyError):
            self._prev_grab = None
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass

    def destroy(self):
        if getattr(self, "_destroyed", False):
            return
        self._destroyed = True
        if self in ThemedWindow._open_windows:
            ThemedWindow._open_windows.remove(self)
        prev = getattr(self, "_prev_grab", None)
        try:
            self.grab_release()
        except tk.TclError:
            pass
        super().destroy()
        if prev is not None:                 # el modal anterior recupera el bloqueo
            try:
                if prev.winfo_exists():
                    prev.grab_set()
            except tk.TclError:
                pass

    # ---------- Utilidades para las subclases ----------
    def _finish(self, value=None):
        if self._closing:
            return
        self._closing = True
        self.result = value
        self.destroy()

    def _bind_return(self):
        self.bind("<Return>", self._on_return)

    def _on_return(self, event=None):
        """Enter activa el botón enfocado y, si no hay ninguno, el principal."""
        try:
            widget = self.focus_get()
        except (KeyError, tk.TclError):
            widget = None
        target = widget if isinstance(widget, (tk.Button, FlatButton)) else self._default
        if target is not None:
            target.invoke()
        return "break"


class MessageDialog(ThemedWindow):
    """Aviso o confirmación con el estilo de la app (reemplaza a messagebox)."""
    WIDTH = 420
    KINDS = {
        "info": ("INFORMACIÓN", Theme.MUTED),
        "warning": ("AVISO", Theme.ERROR),
        "error": ("ERROR", Theme.ERROR),
        "question": ("CONFIRMAR", Theme.MUTED),
    }

    def __init__(self, parent, title, message, kind="info",
                 yes_text="Sí", no_text="No", danger=False):
        super().__init__(parent, title, self.WIDTH)
        self.result = False
        tag, color = self.KINDS.get(kind, self.KINDS["info"])

        frame = tk.Frame(self, bg=Theme.BG, padx=20, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)
        create_field_label(frame, tag, color)
        tk.Label(frame, text=str(message), bg=Theme.BG, fg=Theme.TEXT, font=Theme.FONT_UI,
                 justify=tk.LEFT, anchor="w", wraplength=self.WIDTH - 40
                 ).pack(fill=tk.X, pady=(0, 18))

        btn_frame = tk.Frame(frame, bg=Theme.BG)
        btn_frame.pack(fill=tk.X)
        if kind == "question":
            yes_btn = create_button(btn_frame, yes_text, lambda: self._finish(True),
                                    "danger" if danger else "accent")
            yes_btn.pack(side=tk.RIGHT)
            no_btn = create_button(btn_frame, no_text, lambda: self._finish(False), "ghost")
            no_btn.pack(side=tk.RIGHT, padx=(0, 8))
            # En acciones destructivas, Enter NO confirma por accidente
            self._default = no_btn if danger else yes_btn
        else:
            self._default = create_button(btn_frame, "Aceptar", lambda: self._finish(True), "accent")
            self._default.pack(side=tk.RIGHT)

        self._bind_return()
        self.present(focus=self._default)


class PromptDialog(ThemedWindow):
    """Pide un texto con el estilo de la app (reemplaza a simpledialog.askstring)."""
    WIDTH = 420

    def __init__(self, parent, title, prompt, initialvalue=""):
        super().__init__(parent, title, self.WIDTH)
        self.result = None

        frame = tk.Frame(self, bg=Theme.BG, padx=20, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)
        create_field_label(frame, str(prompt).rstrip(": ").upper())
        self.var = tk.StringVar(value=initialvalue or "")
        self.entry = create_entry(frame, self.var)

        btn_frame = tk.Frame(frame, bg=Theme.BG)
        btn_frame.pack(fill=tk.X, pady=(18, 0))
        self._default = create_button(btn_frame, "Aceptar",
                                      lambda: self._finish(self.var.get()), "accent")
        self._default.pack(side=tk.RIGHT)
        create_button(btn_frame, "Cancelar", lambda: self._finish(None),
                      "ghost").pack(side=tk.RIGHT, padx=(0, 8))

        self._bind_return()
        self.present(focus=self.entry)
        self.entry.select_range(0, tk.END)
        self.entry.icursor(tk.END)


class Dialogs:
    """Punto único para avisos, confirmaciones y entradas de texto. Misma firma
    que messagebox/simpledialog (título, mensaje, parent=...), así que el resto
    del código no cambia de forma."""

    @staticmethod
    def _run(dialog_cls, parent, default, *args, **kwargs):
        dlg = None
        try:
            dlg = dialog_cls(parent, *args, **kwargs)
            dlg.wait_window()
            return dlg.result
        except tk.TclError:
            if dlg is not None:
                try:
                    dlg.destroy()
                except tk.TclError:
                    pass
            return default

    @staticmethod
    def info(title, message, parent=None):
        Dialogs._run(MessageDialog, parent, None, title, message, "info")

    @staticmethod
    def warning(title, message, parent=None):
        Dialogs._run(MessageDialog, parent, None, title, message, "warning")

    @staticmethod
    def error(title, message, parent=None):
        Dialogs._run(MessageDialog, parent, None, title, message, "error")

    @staticmethod
    def confirm(title, message, parent=None, yes_text="Sí", no_text="No", danger=False):
        return bool(Dialogs._run(MessageDialog, parent, False, title, message, "question",
                                 yes_text=yes_text, no_text=no_text, danger=danger))

    @staticmethod
    def ask_string(title, prompt, initialvalue="", parent=None):
        return Dialogs._run(PromptDialog, parent, None, title, prompt, initialvalue=initialvalue)


# =========================================
# SECCIÓN: MODAL DE EDICIÓN
# =========================================
class EditModal(ThemedWindow):
    WIDTH, HEIGHT = 400, 420

    def __init__(self, parent, item, on_save, on_delete):
        super().__init__(parent, "Editar Elemento", self.WIDTH, self.HEIGHT, resizable=True)
        self.item = item
        self.on_save = on_save
        self.on_delete = on_delete
        self.title(self._get_title())

        frame = tk.Frame(self, bg=Theme.BG, padx=20, pady=16)
        frame.pack(fill=tk.BOTH, expand=True)

        self._field_label(frame, "NOMBRE / IDENTIFICADOR")
        self.name_var = tk.StringVar(value=item.get('name', ''))
        self.name_entry = self._field_entry(frame, self.name_var)

        if self.item['type'] == 'node':
            self._field_label(frame, "TIPO DE NODO")
            self.node_type_var = tk.StringVar(value=item.get('nodeType', 'Publicador'))
            self._field_entry(frame, self.node_type_var)

        self._field_label(frame, "DESCRIPCIÓN TÉCNICA")
        self.desc_text = tk.Text(frame, height=5, bg=Theme.SURFACE, fg=Theme.TEXT,
                                 insertbackground=Theme.TEXT, font=Theme.FONT_MONO,
                                 relief=tk.FLAT, bd=0, wrap=tk.WORD, undo=True,
                                 padx=10, pady=8,
                                 selectbackground=Theme.ACCENT_DIM, selectforeground="#ffffff",
                                 highlightthickness=1, highlightbackground=Theme.BORDER,
                                 highlightcolor=Theme.ACCENT)
        self.desc_text.pack(fill=tk.BOTH, expand=True, pady=(0, 14))
        self.desc_text.insert("1.0", item.get('desc', ''))

        btn_frame = tk.Frame(frame, bg=Theme.BG)
        btn_frame.pack(fill=tk.X)
        create_button(btn_frame, "Eliminar", self._delete, "danger").pack(side=tk.LEFT)
        create_button(btn_frame, "Guardar", self._save, "accent").pack(side=tk.RIGHT)

        self.bind("<Control-Return>", lambda e: self._save())
        if IS_MAC:
            self.bind("<Command-Return>", lambda e: self._save())

        self.present(focus=self.name_entry)
        self.name_entry.select_range(0, tk.END)

    @staticmethod
    def _field_label(parent, text):
        create_field_label(parent, text)

    def _field_entry(self, parent, variable):
        entry = create_entry(parent, variable)
        entry.bind("<Return>", lambda e: self._save())
        return entry

    def _get_title(self):
        titles = {'node': 'Editar Nodo ROS', 'topic': 'Editar Tópico ROS', 'image': 'Editar Imagen'}
        return titles.get(self.item['type'], 'Editar Elemento')

    def _save(self):
        if self._closing:
            return
        self._closing = True
        node_type = self.node_type_var.get().strip() if self.item['type'] == 'node' else None
        name = self.name_var.get()
        desc = self.desc_text.get("1.0", tk.END).strip()
        self.destroy()
        self.on_save(name, desc, node_type)

    def _delete(self):
        if self._closing:
            return
        if not Dialogs.confirm("Confirmar", "¿Eliminar este elemento?", parent=self, danger=True):
            return
        self._closing = True
        self.destroy()
        self.on_delete()


# =========================================
# SECCIÓN: APLICACIÓN PRINCIPAL
# =========================================
class ArkinodezApp:
    def __init__(self, root):
        self.root = root
        self._busy = False                   # usado por @guarded
        self._modal = None
        self._error_dialog_open = False
        self._save_notified = False
        self._last_save_error = ""
        self._render_pending = False
        self._logo_photo = None              # referencia: Tk descarta imágenes sin dueño
        self.current_view = "editor"

        self.root.title(Brand.NAME)
        self.root.geometry("1200x750")
        self._apply_theme()
        self.root.report_callback_exception = self._report_callback_exception
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        Utils.set_window_icon(self.root, default=True)

        self.data = DataService()
        self.current_job_data = None

        self.current_mode = "select"
        self.selected_id = None
        self.is_dragging = False
        self.drag_moved = False
        self.drag_origin = (0, 0)
        self.drag_offset = {'x': 0, 'y': 0}
        self.connection_start_id = None
        self.temp_image_coords = {'x': 0, 'y': 0}
        self.is_panning = False
        self.pan_button = None
        self.pan_start = {'x': 0, 'y': 0}
        self.desc_cards = {}
        self._styled_id = None

        self._build_ui()
        self.canvas_engine = CanvasEngine(self.canvas, self)
        self.data.init()
        self._bind_events()
        self.set_mode("select")
        self._open_initial_job()

    def _open_initial_job(self):
        # Si un trabajo está dañado se prueba con el siguiente en vez de quedar vacío
        for meta in list(self.data.jobs):
            if self.load_job(meta['id'], silent=True):
                return
        self.render()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------
    def _apply_theme(self):
        """Fondo, tipografías y estilos ttk (barra de desplazamiento fina)."""
        self.root.configure(bg=Theme.BG)
        Theme.setup_fonts(self.root)

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.layout("Thin.Vertical.TScrollbar", [
            ("Vertical.Scrollbar.trough", {
                "sticky": "ns",
                "children": [("Vertical.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
        style.configure("Thin.Vertical.TScrollbar", background=Theme.HOVER,
                        troughcolor=Theme.SURFACE, bordercolor=Theme.SURFACE,
                        lightcolor=Theme.HOVER, darkcolor=Theme.HOVER, gripcount=0, width=8)
        style.map("Thin.Vertical.TScrollbar", background=[("active", Theme.DISABLED)],
                  lightcolor=[("active", Theme.DISABLED)], darkcolor=[("active", Theme.DISABLED)])

        Utils.dark_titlebar(self.root)

    @staticmethod
    def _hline(parent):
        tk.Frame(parent, height=1, bg=Theme.BORDER).pack(fill=tk.X)

    def _build_ui(self):
        self._build_topbar()
        self._hline(self.root)

        self.main_container = tk.Frame(self.root, bg=Theme.BG)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        self._build_editor_view()
        self._build_jobs_view()

    def _build_topbar(self):
        """Tres columnas: botones a la izquierda, logo centrado y 'Mis Trabajos'
        a la derecha. Las columnas laterales son iguales (uniform) para que el
        logo quede exactamente en el centro."""
        bar = tk.Frame(self.root, bg=Theme.BG, pady=10, padx=14)
        bar.pack(fill=tk.X)
        bar.columnconfigure(0, weight=1, uniform="side")
        bar.columnconfigure(2, weight=1, uniform="side")

        left = tk.Frame(bar, bg=Theme.BG)
        left.grid(row=0, column=0, sticky="w")
        self._create_btn(left, "+ Nuevo trabajo", self.create_new_job)
        self._create_btn(left, "Abrir Trabajo", self.show_my_jobs)
        self._create_btn(left, "Guardar en Mis Trabajos", self.save_job, color=Theme.ACCENT)

        self._build_logo(bar)

        right = tk.Frame(bar, bg=Theme.BG)
        right.grid(row=0, column=2, sticky="e")
        self._create_btn(right, "Mis Trabajos", self.show_my_jobs)

    def _build_logo(self, parent):
        """Logo centrado (columna 1 de la barra) dentro de un marco HUD:
        borde propio, línea interior en verde tenue y esquinas en verde."""
        self._logo_photo = Utils.load_logo(Config.LOGO_MAX_W, Config.LOGO_MAX_H)
        if self._logo_photo is None:
            return
        pad = 9
        w = self._logo_photo.width() + 2 * pad
        h = self._logo_photo.height() + 2 * pad
        hud = tk.Canvas(parent, width=w, height=h, bg=Theme.BG, bd=0,
                        highlightthickness=1, highlightbackground=Theme.LOGO_BORDER)
        hud.grid(row=0, column=1, padx=18)
        hud.create_image(w // 2, h // 2, image=self._logo_photo)

        hud.create_rectangle(4, 4, w - 5, h - 5, outline=Theme.LOGO_GREEN_DIM)
        size = 12
        for x, y, dx, dy in ((1, 1, 1, 1), (w - 2, 1, -1, 1),
                             (1, h - 2, 1, -1), (w - 2, h - 2, -1, -1)):
            hud.create_line(x, y, x + dx * size, y, fill=Theme.LOGO_GREEN, width=2)
            hud.create_line(x, y, x, y + dy * size, fill=Theme.LOGO_GREEN, width=2)

    # ---------- Vista de edición ----------
    def _build_editor_view(self):
        self.view_editor = tk.Frame(self.main_container, bg=Theme.BG)
        self.view_editor.pack(fill=tk.BOTH, expand=True)

        self._build_edit_toolbar()
        self._hline(self.view_editor)

        split = tk.Frame(self.view_editor, bg=Theme.BG)
        split.pack(fill=tk.BOTH, expand=True)
        self._build_canvas_panel(split)
        tk.Frame(split, width=1, bg=Theme.BORDER).pack(side=tk.LEFT, fill=tk.Y)
        self._build_desc_panel(split)

    def _build_edit_toolbar(self):
        bar = tk.Frame(self.view_editor, bg=Theme.BG, pady=8, padx=14)
        bar.pack(fill=tk.X)

        self.mode_buttons = {}
        for text, mode in [("+ Nodo", "add-node"), ("+ Tópico", "add-topic"),
                           ("+ Imagen", "add-image"), ("Seleccionar", "select")]:
            self.mode_buttons[mode] = self._create_btn(
                bar, text, lambda m=mode: self.set_mode(m))

        self._create_btn(bar, "Eliminar", self.delete_selected, color=Theme.ERROR, padx=15)
        self._create_btn(bar, "Limpiar", self.clear_canvas, color=Theme.ERROR)

    def _build_canvas_panel(self, split):
        panel = tk.Frame(split, bg=Theme.BG)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        header = tk.Frame(panel, bg=Theme.BG, pady=8, padx=14)
        header.pack(fill=tk.X)

        self.job_name_label = tk.Label(header, text=Config.DEFAULT_JOB_NAME, bg=Theme.BG,
                                       fg=Theme.TEXT, font=Theme.FONT_NAME, cursor="hand2")
        self.job_name_label.pack(side=tk.LEFT)
        self.job_name_label.bind("<Button-1>", lambda e: self.edit_job_name())

        tk.Label(header, text="(clic para renombrar)", bg=Theme.BG, fg=Theme.MUTED,
                 font=Theme.FONT_MUTED).pack(side=tk.LEFT, padx=(10, 0))
        self._create_btn(header, "Descargar imagen", self.export_canvas_image, side=tk.RIGHT)

        self._hline(panel)

        # Zona de trabajo: el lienzo conserva su fondo blanco
        self.canvas = tk.Canvas(panel, bg=Theme.BG_CANVAS, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def _build_desc_panel(self, split):
        self.desc_panel = tk.Frame(split, width=340, bg=Theme.SURFACE)
        self.desc_panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.desc_panel.pack_propagate(False)

        header = tk.Frame(self.desc_panel, bg=Theme.BG)
        header.pack(fill=tk.X)
        tk.Label(header, text="DESCRIPCIONES", bg=Theme.BG, fg=Theme.MUTED,
                 font=Theme.FONT_SECTION).pack(side=tk.LEFT, padx=14, pady=12)
        self._create_btn(header, "Descargar PDF", self.export_pdf, side=tk.RIGHT, padx=10,
                         color=Theme.ACCENT)
        self._hline(self.desc_panel)

        scroll_frame = tk.Frame(self.desc_panel, bg=Theme.SURFACE)
        scroll_frame.pack(fill=tk.BOTH, expand=True)

        self.desc_canvas = tk.Canvas(scroll_frame, bg=Theme.SURFACE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", style="Thin.Vertical.TScrollbar",
                                  command=self.desc_canvas.yview)

        # Las tarjetas de descripción (zona de trabajo) conservan su fondo blanco
        self.desc_inner = tk.Frame(self.desc_canvas, bg=Theme.SURFACE)
        self.desc_inner.bind("<Configure>",
                             lambda e: self.desc_canvas.configure(
                                 scrollregion=self.desc_canvas.bbox("all")))
        self.desc_canvas_window = self.desc_canvas.create_window((0, 0), window=self.desc_inner,
                                                                 anchor="nw")
        self.desc_canvas.bind('<Configure>',
                              lambda e: self.desc_canvas.itemconfig(self.desc_canvas_window,
                                                                    width=e.width))

        self.desc_canvas.configure(yscrollcommand=scrollbar.set)
        self.desc_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # ---------- Vista de trabajos ----------
    def _build_jobs_view(self):
        self.view_jobs = tk.Frame(self.main_container, bg=Theme.BG)

        header = tk.Frame(self.view_jobs, bg=Theme.BG)
        header.pack(fill=tk.X, padx=18, pady=18)
        tk.Label(header, text="Mis Trabajos", bg=Theme.BG, fg=Theme.TEXT,
                 font=Theme.FONT_TITLE).pack(side=tk.LEFT)
        self._create_btn(header, "← Volver al Editor", self.show_editor, side=tk.RIGHT)

        self.jobs_list_frame = tk.Frame(self.view_jobs, bg=Theme.BG)
        self.jobs_list_frame.pack(fill=tk.BOTH, expand=True, padx=18, pady=(0, 10))

    def _create_btn(self, parent, text, command, side=tk.LEFT, color=Theme.TEXT, padx=3):
        """Crea y empaqueta un botón. `color` elige la variante: ACCENT -> acción
        principal, ERROR -> acción destructiva, otro -> botón neutro."""
        variant = {Theme.ACCENT: "accent", Theme.ERROR: "danger"}.get(color, "ghost")
        btn = create_button(parent, text, command, variant)
        btn.pack(side=side, padx=padx)
        return btn

    # ------------------------------------------------------------------
    # Eventos globales y manejo de errores
    # ------------------------------------------------------------------
    def _bind_events(self):
        c = self.canvas
        c.bind("<ButtonPress-1>", self.on_mouse_down)
        c.bind("<B1-Motion>", self.on_mouse_drag)
        c.bind("<ButtonRelease-1>", self.on_mouse_up)
        c.bind(f"<ButtonPress-{BTN_MIDDLE}>", self.on_pan_start)
        c.bind(f"<B{BTN_MIDDLE}-Motion>", self.on_pan_move)
        c.bind(f"<ButtonRelease-{BTN_MIDDLE}>", self.on_pan_end)
        c.bind(f"<ButtonPress-{BTN_RIGHT}>", self.on_right_click)
        c.bind("<Motion>", self.on_mouse_move)
        c.bind("<MouseWheel>", self.on_zoom)
        c.bind("<Button-4>", lambda e: self.on_zoom_linux(e, 1))
        c.bind("<Button-5>", lambda e: self.on_zoom_linux(e, -1))

        # Rueda del panel de descripciones: UN solo binding permanente que decide
        # por la posición del puntero (antes se activaba/desactivaba con Enter/Leave
        # y se perdía al pasar sobre las etiquetas hijas).
        self.root.bind_all("<MouseWheel>", self._on_global_wheel, add="+")
        self.root.bind_all("<Button-4>", self._on_global_wheel, add="+")
        self.root.bind_all("<Button-5>", self._on_global_wheel, add="+")

        self.root.bind("<Delete>", self.on_key_delete)
        self.root.bind("<Escape>", self.on_key_escape)
        self.root.bind("<Control-s>", lambda e: self.save_job(quiet=True))
        if IS_MAC:
            self.root.bind("<Command-s>", lambda e: self.save_job(quiet=True))
            self.root.bind("<BackSpace>", self.on_key_delete)
            self.root.createcommand("::tk::mac::Quit", self.on_close)

    def _report_callback_exception(self, exc, val, tb):
        """Cualquier error dentro de un clic/atajo termina aquí: se registra, se
        limpia el estado transitorio (arrastre, paneo, conexión) y la app sigue."""
        text = "".join(traceback.format_exception(exc, val, tb))
        print(text, file=sys.stderr)
        Utils.write_error_log(text)
        try:
            self._reset_transient_state()
        except Exception:
            pass
        if self._error_dialog_open:
            return
        self._error_dialog_open = True
        message = (f"La acción no se pudo completar:\n{val}\n\n"
                   f"Los detalles quedaron en {Config.ERROR_LOG}")
        try:
            Dialogs.error("Error inesperado", message, parent=self.root)
        except Exception:
            try:   # último recurso: si el diálogo propio falla, el aviso nativo
                messagebox.showerror("Error inesperado", message)
            except Exception:
                pass
        finally:
            self._error_dialog_open = False

    def _reset_transient_state(self):
        self.is_dragging = False
        self.drag_moved = False
        self.is_panning = False
        self.pan_button = None
        self.connection_start_id = None
        try:
            self.canvas.delete("preview")
            self.canvas.configure(cursor=self._mode_cursor())
        except tk.TclError:
            pass

    def _mode_cursor(self):
        return "crosshair" if self.current_mode != "select" else ""

    def _modal_alive(self):
        """True si hay CUALQUIER ventana secundaria abierta (edición, aviso,
        confirmación o entrada de texto): el lienzo ignora clics mientras tanto."""
        if ThemedWindow.any_open():
            return True
        try:
            return self._modal is not None and bool(self._modal.winfo_exists())
        except tk.TclError:
            return False

    def _focus_in_text_input(self):
        try:
            return isinstance(self.root.focus_get(), (tk.Entry, tk.Text))
        except (KeyError, tk.TclError):
            return False

    def on_key_delete(self, event=None):
        if (self.current_view == "editor" and not self._modal_alive()
                and not self._focus_in_text_input()):
            self.delete_selected()

    def on_key_escape(self, event=None):
        if self._modal_alive():
            return
        self._reset_transient_state()
        self.set_mode("select")
        self.canvas_engine.request_draw()

    def on_close(self):
        self.autosave(notify=False)
        self.root.destroy()

    # ------------------------------------------------------------------
    # Rueda del mouse
    # ------------------------------------------------------------------
    @staticmethod
    def _is_descendant(widget, ancestor):
        while widget is not None:
            if widget == ancestor:
                return True
            widget = getattr(widget, "master", None)
        return False

    def _on_global_wheel(self, event):
        try:
            widget = self.root.winfo_containing(event.x_root, event.y_root)
        except (KeyError, tk.TclError):
            return
        if widget is None or not self._is_descendant(widget, self.desc_panel):
            return
        if getattr(event, "num", 0) == 4 or getattr(event, "delta", 0) > 0:
            self.desc_canvas.yview_scroll(-1, "units")
        elif getattr(event, "num", 0) == 5 or getattr(event, "delta", 0) < 0:
            self.desc_canvas.yview_scroll(1, "units")

    def on_zoom(self, event):
        if event.delta == 0:
            return
        self._apply_zoom(event.x, event.y, 1.1 if event.delta > 0 else 1 / 1.1)

    def on_zoom_linux(self, event, direction):
        self._apply_zoom(event.x, event.y, 1.1 if direction > 0 else 1 / 1.1)

    def _apply_zoom(self, mx, my, delta):
        if not self.current_job_data:
            return
        t = self.canvas_engine.transform
        new_scale = min(max(t['minScale'], t['scale'] * delta), t['maxScale'])
        wx, wy = self.canvas_engine.to_world(mx, my)
        t['scale'] = new_scale
        t['x'] = mx - wx * new_scale
        t['y'] = my - wy * new_scale
        self.canvas_engine.request_draw()

    # ------------------------------------------------------------------
    # Modos, paneo y mouse
    # ------------------------------------------------------------------
    def set_mode(self, mode):
        self.current_mode = mode
        self.connection_start_id = None
        for m, btn in self.mode_buttons.items():
            if m == mode:
                btn.base_bg = btn.hover_bg = Theme.ACCENT_DIM
                btn.configure(bg=Theme.ACCENT_DIM, fg="#ffffff", activebackground=Theme.ACCENT_DIM,
                              activeforeground="#ffffff", highlightbackground=Theme.ACCENT)
            else:
                btn.base_bg, btn.hover_bg = Theme.SURFACE2, Theme.HOVER
                btn.configure(bg=Theme.SURFACE2, fg=Theme.TEXT, activebackground=Theme.HOVER,
                              activeforeground=Theme.TEXT, highlightbackground=Theme.BORDER)
        self.canvas.delete("preview")
        self.canvas.configure(cursor=self._mode_cursor())

    def _begin_pan(self, event, button):
        self.is_panning = True
        self.pan_button = button
        t = self.canvas_engine.transform
        self.pan_start = {'x': event.x - t['x'], 'y': event.y - t['y']}
        self.canvas.configure(cursor="fleur")

    def _pan_to(self, event):
        t = self.canvas_engine.transform
        t['x'] = event.x - self.pan_start['x']
        t['y'] = event.y - self.pan_start['y']
        self.canvas_engine.request_draw()

    def _end_pan(self):
        self.is_panning = False
        self.pan_button = None
        self.canvas.configure(cursor=self._mode_cursor())

    def on_pan_start(self, event):
        if self._busy or self._modal_alive():
            return
        self._begin_pan(event, BTN_MIDDLE)

    def on_pan_move(self, event):
        if self.is_panning:
            self._pan_to(event)

    def on_pan_end(self, event):
        if self.is_panning and self.pan_button == BTN_MIDDLE:
            self._end_pan()

    def on_mouse_move(self, event):
        """Línea guía mientras se conecta un tópico (solo visual)."""
        if self.current_mode != "add-topic" or not self.connection_start_id or not self.current_job_data:
            return
        start = next((e for e in self.current_job_data['elements']
                      if e['id'] == self.connection_start_id), None)
        self.canvas.delete("preview")
        if not start:
            self.connection_start_id = None
            return
        sx, sy = self.canvas_engine.to_screen(start['x'], start['y'])
        self.canvas.create_line(sx, sy, event.x, event.y, fill=Theme.SELECTION,
                                dash=(4, 3), width=2, tags="preview")

    def on_mouse_down(self, event):
        self.canvas.focus_set()
        if self._busy or self._modal_alive():
            return
        # Se limpia cualquier arrastre "colgado" (p. ej. si se perdió un ButtonRelease)
        self.is_dragging = False
        self.drag_moved = False
        if self.is_panning and self.pan_button == 1:
            self._end_pan()
        if self.is_panning or not self.current_job_data:
            return

        wx, wy = self.canvas_engine.to_world(event.x, event.y)
        mode = self.current_mode
        if mode == "add-node":
            self._add_node(wx, wy)
        elif mode == "add-topic":
            self._handle_topic_click(wx, wy)
        elif mode == "add-image":
            self.temp_image_coords = {'x': wx, 'y': wy}
            self.upload_image()
        else:
            self._handle_select_click(event, wx, wy)

    def _add_node(self, wx, wy):
        job = self.current_job_data
        new_id = Utils.generate_id('el')
        new_name = Utils.get_next_sequential_name('/nodo_', job['elements'])
        job['elements'].append({
            'id': new_id, 'type': 'node', 'x': wx, 'y': wy,
            'rx': Config.NODE_RX_DEFAULT, 'ry': Config.NODE_RY_DEFAULT,
            'name': new_name, 'nodeType': 'Publicador',
            'desc': 'Nuevo nodo ROS', 'createdAt': Utils.now_iso()
        })
        self.autosave()
        self.selected_id = new_id
        self.set_mode("select")
        self.render()

    def _handle_topic_click(self, wx, wy):
        job = self.current_job_data
        node = self.canvas_engine.get_node_at(wx, wy)
        if not node:
            return

        if not self.connection_start_id:
            self.connection_start_id = node['id']
            self.selected_id = node['id']
            self.refresh_selection(scroll_to_card=True)
            return

        start_id = self.connection_start_id
        self.connection_start_id = None
        start = next((e for e in job['elements'] if e['id'] == start_id), None)
        if start and start_id != node['id']:
            # Se permiten varios tópicos entre los mismos 2 nodos (en cualquier sentido):
            # el motor de dibujo los reparte en recta + arcos arriba/abajo.
            new_id = Utils.generate_id('topic')
            new_name = Utils.get_next_sequential_name('/topic_', job['elements'])
            job['elements'].append({
                'id': new_id, 'type': 'topic',
                'fromId': start_id, 'toId': node['id'],
                'name': new_name, 'desc': 'Tópico de enlace',
                'createdAt': Utils.now_iso()
            })
            self.autosave()
            self.selected_id = new_id
        self.render()

    def _handle_select_click(self, event, wx, wy):
        engine = self.canvas_engine
        target = (engine.get_node_at(wx, wy)
                  or engine.get_connection_at(wx, wy)
                  or engine.get_image_at(wx, wy))

        if target:
            self.selected_id = target['id']
            if target['type'] in ('node', 'image'):
                self.is_dragging = True
                self.drag_moved = False
                self.drag_origin = (event.x, event.y)
                self.drag_offset = {'x': wx - target['x'], 'y': wy - target['y']}
        else:
            self.selected_id = None
            self._begin_pan(event, 1)    # arrastrar en vacío = mover la vista
        self.refresh_selection(scroll_to_card=True)

    def on_mouse_drag(self, event):
        if self.is_panning and self.pan_button == 1:
            self._pan_to(event)
            return
        if not self.is_dragging or not self.selected_id or not self.current_job_data:
            return

        if not self.drag_moved:
            dx = event.x - self.drag_origin[0]
            dy = event.y - self.drag_origin[1]
            if math.hypot(dx, dy) < Config.DRAG_THRESHOLD:
                return          # un clic con micro-temblor ya no mueve el elemento
            self.drag_moved = True

        el = next((e for e in self.current_job_data['elements'] if e['id'] == self.selected_id), None)
        if not el:
            self.is_dragging = False
            return
        wx, wy = self.canvas_engine.to_world(event.x, event.y)
        if el['type'] in ('node', 'image'):
            el['x'] = wx - self.drag_offset['x']
            el['y'] = wy - self.drag_offset['y']
            self.canvas_engine.request_draw()

    def on_mouse_up(self, event):
        was_dragging, moved = self.is_dragging, self.drag_moved
        self.is_dragging = False
        self.drag_moved = False
        if self.is_panning and self.pan_button == 1:
            self._end_pan()
        if was_dragging and moved:
            self.autosave()     # solo se guarda si realmente hubo movimiento

    def on_right_click(self, event):
        if self._busy or self._modal_alive() or not self.current_job_data:
            return
        self._reset_transient_state()
        wx, wy = self.canvas_engine.to_world(event.x, event.y)
        engine = self.canvas_engine
        target = (engine.get_node_at(wx, wy)
                  or engine.get_connection_at(wx, wy)
                  or engine.get_image_at(wx, wy))
        if target:
            self.selected_id = target['id']
            self.refresh_selection(scroll_to_card=True)
            self.open_edit_modal(target)

    # ------------------------------------------------------------------
    # Selección y edición
    # ------------------------------------------------------------------
    def open_edit_modal(self, item):
        if self._modal_alive():
            ThemedWindow.raise_last()
            return

        def on_save(name, desc, node_type):
            job = self.current_job_data
            if not job:
                return
            el = next((e for e in job['elements'] if e['id'] == item['id']), None)
            if not el:
                return      # el elemento ya fue eliminado mientras el modal estaba abierto
            name = (name or "").strip()[:Config.MAX_NAME_LEN]
            el['name'] = name or ('/nodo' if el['type'] == 'node' else '/topic')
            el['desc'] = desc
            if el['type'] == 'node':
                el['nodeType'] = node_type or 'Publicador'
                el['rx'] = min(Config.NODE_RX_MAX,
                               max(Config.NODE_RX_MIN, len(el['name']) * 4 + 20))
            self.autosave()
            self.render()

        def on_delete():
            self._delete_item(item)

        self._modal = EditModal(self.root, item, on_save, on_delete)

    def _delete_item(self, item):
        job = self.current_job_data
        if not job:
            return
        if item['type'] == 'node':
            removed = {e['id'] for e in job['elements']
                       if e['id'] == item['id'] or
                       (e['type'] == 'topic' and (e.get('fromId') == item['id'] or e.get('toId') == item['id']))}
        else:
            removed = {item['id']}
        job['elements'] = [e for e in job['elements'] if e['id'] not in removed]
        self.canvas_engine.drop_image_cache(removed)
        if self.selected_id in removed:
            self.selected_id = None
        if self.connection_start_id in removed:
            self.connection_start_id = None
        self.autosave()
        self.render()

    @guarded
    def delete_selected(self):
        if not self.selected_id or not self.current_job_data:
            return
        if not Dialogs.confirm("Confirmar", "¿Eliminar el elemento seleccionado?",
                               parent=self.root, danger=True):
            return
        el = next((e for e in self.current_job_data['elements'] if e['id'] == self.selected_id), None)
        if el:
            self._delete_item(el)

    @guarded
    def clear_canvas(self):
        if not self.current_job_data:
            return
        if not Dialogs.confirm("Confirmar", "¿Vaciar todo el lienzo?",
                               parent=self.root, danger=True):
            return
        self.current_job_data['elements'] = []
        self.selected_id = None
        self.connection_start_id = None
        self.canvas_engine.clear_image_cache()
        self.autosave()
        self.render()

    @guarded
    def upload_image(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Seleccionar imagen",
            filetypes=[("Imágenes", IMAGE_FILE_PATTERNS)]
        )
        if not path:
            self.set_mode("select")
            return

        job = self.current_job_data
        if not job:
            return
        try:
            if os.path.getsize(path) > Config.MAX_IMAGE_BYTES:
                Dialogs.warning("Imagen muy grande",
                                "La imagen supera los 25 MB. Elige una más pequeña.",
                                parent=self.root)
                return

            if PIL_AVAILABLE:
                # Se normaliza a PNG real: antes un .jpg se guardaba con extensión .png
                with Image.open(path) as im:
                    im.load()
                    im = im.convert("RGBA")
                    im.thumbnail((Config.IMG_SOURCE_MAX_PX, Config.IMG_SOURCE_MAX_PX))
                    buf = BytesIO()
                    im.save(buf, format="PNG")
                    img_bytes = buf.getvalue()
            else:
                with open(path, 'rb') as f:
                    img_bytes = f.read()

            data_url = f"data:image/png;base64,{base64.b64encode(img_bytes).decode('utf-8')}"
            img_id = Utils.generate_id('img')
            file_name = self.data.get_next_image_name(self.data.current_job_folder)

            job['elements'].append({
                'id': img_id, 'type': 'image',
                'x': self.temp_image_coords['x'] - Config.IMG_MAX_W / 2,
                'y': self.temp_image_coords['y'] - Config.IMG_MAX_H / 2,
                'name': 'Imagen', 'desc': '', 'dataUrl': data_url,
                'file_name': file_name,
                'createdAt': Utils.now_iso()
            })

            self.autosave()
            self.selected_id = img_id
            self.set_mode("select")
            self.render()
        except Exception as e:
            Dialogs.error("Error", f"Error al cargar la imagen:\n{e}", parent=self.root)

    # ------------------------------------------------------------------
    # Render
    # ------------------------------------------------------------------
    def render(self):
        if self.current_view == "editor":
            if self.current_job_data:
                self.job_name_label.configure(text=self.current_job_data.get('name', 'Sin nombre'))
            self.canvas_engine.draw()
            self.render_descriptions()
        else:
            self.render_job_list()

    def schedule_render(self):
        """Render diferido: útil cuando el clic vino de un widget que se va a destruir."""
        if self._render_pending:
            return
        self._render_pending = True

        def _run():
            self._render_pending = False
            self.render()
        self.root.after_idle(_run)

    def render_descriptions(self):
        try:
            top = self.desc_canvas.yview()[0]
        except tk.TclError:
            top = 0.0

        for w in self.desc_inner.winfo_children():
            w.destroy()
        self.desc_cards = {}

        job = self.current_job_data
        if not job:
            return

        for entry in Utils.build_description_entries(job):
            self._build_desc_card(entry)

        self._styled_id = self.selected_id
        self.desc_inner.update_idletasks()
        self.desc_canvas.configure(scrollregion=self.desc_canvas.bbox("all"))
        self.desc_canvas.yview_moveto(top)       # el panel ya no "salta" al inicio

    def _card_colors(self, selected):
        return (("#E8F5E9", Theme.SELECTION, 2) if selected
                else ("#FFFFFF", "#CCCCCC", 1))

    def _build_desc_card(self, entry):
        el = entry['el']
        bg, border_color, thickness = self._card_colors(el['id'] == self.selected_id)

        card = tk.Frame(self.desc_inner, bg=bg, relief=tk.SOLID, bd=1,
                        highlightbackground=border_color, highlightthickness=thickness)
        card.pack(fill=tk.X, padx=8, pady=6)

        rows = [(f"{entry['label']}:", entry['short_id'])] + entry['rows']
        value_labels = []
        for i, (k, v) in enumerate(rows):
            tk.Label(card, text=k, bg="#E0E0E0", fg=Theme.CARD_LABEL_FG, anchor="w",
                     font=Theme.FONT_CARD, width=8, relief=tk.SOLID, bd=1
                     ).grid(row=i, column=0, sticky="nsew")
            lbl_v = tk.Label(card, text=str(v), bg=bg, fg="#000000", anchor="nw",
                             font=Theme.FONT_CARD, wraplength=Config.DESC_WRAP, justify=tk.LEFT,
                             relief=tk.SOLID, bd=1, padx=4, pady=2)
            lbl_v.grid(row=i, column=1, sticky="nsew")
            value_labels.append(lbl_v)

        card.columnconfigure(0, weight=0, minsize=80)
        card.columnconfigure(1, weight=1)

        self.desc_cards[el['id']] = {'card': card, 'values': value_labels}

        handler = lambda e, eid=el['id']: self.select_element(eid)
        card.bind("<Button-1>", handler, add="+")
        for child in card.winfo_children():
            child.bind("<Button-1>", handler, add="+")

    def _style_card(self, el_id, selected):
        refs = self.desc_cards.get(el_id)
        if not refs:
            return
        try:
            bg, border_color, thickness = self._card_colors(selected)
            refs['card'].configure(bg=bg, highlightbackground=border_color, highlightthickness=thickness)
            for lbl in refs['values']:
                lbl.configure(bg=bg)
        except tk.TclError:
            pass

    def _scroll_card_into_view(self, el_id):
        refs = self.desc_cards.get(el_id)
        if not refs:
            return
        try:
            self.desc_inner.update_idletasks()
            total = max(1, self.desc_inner.winfo_height())
            view_h = self.desc_canvas.winfo_height()
            top = self.desc_canvas.yview()[0] * total
            card_top = refs['card'].winfo_y()
            card_bottom = card_top + refs['card'].winfo_height()
            if card_top < top:
                self.desc_canvas.yview_moveto(card_top / total)
            elif card_bottom > top + view_h:
                self.desc_canvas.yview_moveto(max(0, card_bottom - view_h) / total)
        except tk.TclError:
            pass

    def refresh_selection(self, scroll_to_card=False):
        """Cambio de selección SIN reconstruir el panel: no se destruyen los
        widgets que recibieron el clic y el scroll no se pierde."""
        for eid in {self._styled_id, self.selected_id}:
            if eid:
                self._style_card(eid, eid == self.selected_id)
        self._styled_id = self.selected_id
        self.canvas_engine.request_draw()
        if scroll_to_card and self.selected_id:
            self._scroll_card_into_view(self.selected_id)

    def select_element(self, el_id):
        self.selected_id = el_id
        self.refresh_selection()

    # ------------------------------------------------------------------
    # Exportación
    # ------------------------------------------------------------------
    @guarded
    def export_canvas_image(self):
        if not PIL_AVAILABLE:
            Dialogs.error("Error", "Se requiere Pillow para exportar imágenes.", parent=self.root)
            return
        if not self.current_job_data:
            return

        img = self.canvas_engine.render_to_pil()
        if img is None:
            Dialogs.info("Lienzo vacío", "No hay nodos ni imágenes para exportar.", parent=self.root)
            return

        path = filedialog.asksaveasfilename(
            parent=self.root,
            defaultextension=".png",
            filetypes=[("Imagen PNG", "*.png")],
            initialfile="diagrama_nodos.png"
        )
        if not path:
            return
        try:
            img.save(path, "PNG")
            Dialogs.info("Exportado", f"Imagen guardada en:\n{path}", parent=self.root)
        except Exception as e:
            Dialogs.error("Error", f"Error al exportar imagen:\n{e}", parent=self.root)

    @guarded
    def export_pdf(self):
        if not REPORTLAB_AVAILABLE or not PIL_AVAILABLE:
            Dialogs.error("Error", "Se requiere 'reportlab' y 'Pillow'.\n\npip install reportlab Pillow",
                          parent=self.root)
            return
        if not self.current_job_data:
            return

        path = filedialog.asksaveasfilename(
            parent=self.root,
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf")],
            initialfile="descripciones.pdf"
        )
        if not path:
            return

        try:
            diagram = self.canvas_engine.render_to_pil()   # puede ser None si no hay elementos
            entries = Utils.build_description_entries(self.current_job_data)
            PdfExporter.build(path, self.current_job_data.get('name', ''), diagram, entries)
            Dialogs.info("Exportado", f"PDF guardado en:\n{path}", parent=self.root)
        except Exception as e:
            Dialogs.error("Error", f"Error al exportar PDF:\n{e}", parent=self.root)

    # ------------------------------------------------------------------
    # Vistas y trabajos
    # ------------------------------------------------------------------
    def show_my_jobs(self):
        self._reset_transient_state()
        self.view_editor.pack_forget()
        self.view_jobs.pack(fill=tk.BOTH, expand=True)
        self.current_view = "jobs"
        self.render_job_list()

    def show_editor(self):
        self.view_jobs.pack_forget()
        self.view_editor.pack(fill=tk.BOTH, expand=True)
        self.current_view = "editor"
        self.render()

    def render_job_list(self):
        for w in self.jobs_list_frame.winfo_children():
            w.destroy()

        for job in self.data.jobs:
            is_current = (job['id'] == self.data.current_job_id)
            bg = Theme.SURFACE2 if is_current else Theme.SURFACE
            frame = tk.Frame(self.jobs_list_frame, bg=bg, highlightthickness=1,
                             highlightbackground=Theme.ACCENT if is_current else Theme.BORDER)
            frame.pack(fill=tk.X, pady=5)

            info = tk.Frame(frame, bg=bg)
            info.pack(side=tk.LEFT, padx=16, pady=12)
            tk.Label(info, text=job['name'], font=Theme.FONT_UI_BOLD, fg=Theme.TEXT,
                     bg=bg).pack(anchor="w")
            try:
                updated = datetime.fromisoformat(job['updatedAt']).strftime("%Y-%m-%d %H:%M")
            except Exception:
                updated = job.get('updatedAt', '')
            tk.Label(info, text=f"Elementos: {job.get('elements_count', 0)} | Actualizado: {updated}",
                     font=Theme.FONT_MUTED, fg=Theme.MUTED, bg=bg).pack(anchor="w")

            self._create_btn(frame, "Eliminar",
                             lambda jid=job['id']: self.delete_job_by_id(jid),
                             side=tk.RIGHT, padx=(5, 16), color=Theme.ERROR)
            self._create_btn(frame, "Abrir", lambda jid=job['id']: self.load_job(jid),
                             side=tk.RIGHT, padx=5)

    def load_job(self, job_id, show=True, silent=False):
        """Carga un trabajo. Devuelve True si se pudo cargar."""
        if self.current_job_data:
            self.autosave()

        job_data = self.data.load_job_data(job_id)
        if not job_data:
            if not silent:
                Dialogs.error("Error", "No se pudo cargar el trabajo.", parent=self.root)
            return False

        self.current_job_data = job_data
        self._reset_transient_state()
        self.selected_id = None
        self._styled_id = None
        self.canvas_engine.clear_image_cache()
        self.canvas_engine.reset_view()       # el zoom/posición del trabajo anterior no aplica

        if show:
            self.show_editor()
        else:
            self.render()
        return True

    @guarded
    def create_new_job(self):
        name = Dialogs.ask_string("Nuevo Trabajo", "Nombre del nuevo trabajo:",
                                  initialvalue=f"Trabajo {len(self.data.jobs) + 1}",
                                  parent=self.root)
        if not name or not name.strip():
            return
        try:
            self.autosave()
            new_job_id = self.data.create_new_job_folder(name)
        except OSError as e:
            Dialogs.error("Error", f"No se pudo crear el trabajo:\n{e}", parent=self.root)
            return
        self.load_job(new_job_id)

    @guarded
    def delete_job_by_id(self, job_id):
        if len(self.data.jobs) <= 1:
            Dialogs.warning("Aviso", "No se puede eliminar el único trabajo.", parent=self.root)
            return
        job_meta = next((j for j in self.data.jobs if j['id'] == job_id), None)
        if not job_meta:
            return
        if not Dialogs.confirm("Confirmar",
                               f"¿Eliminar el trabajo '{job_meta['name']}' permanentemente?",
                               parent=self.root, danger=True):
            return

        was_current = (job_id == self.data.current_job_id)
        if was_current:
            # Se suelta antes de borrar: nada puede volver a guardarlo
            self.current_job_data = None
            self.selected_id = None
            self.canvas_engine.clear_image_cache()

        try:
            self.data.delete_job(job_id)
        except OSError as e:
            Dialogs.error("Error", f"No se pudo eliminar por completo:\n{e}", parent=self.root)

        if was_current:
            stay_in_list = (self.current_view != "editor")
            for meta in list(self.data.jobs):
                if self.load_job(meta['id'], show=not stay_in_list, silent=True):
                    break
            else:
                self.schedule_render()
        else:
            self.schedule_render()

    @guarded
    def edit_job_name(self):
        if not self.current_job_data:
            return
        current_name = self.current_job_data.get('name', '')
        new_name = Dialogs.ask_string("Renombrar Trabajo",
                                      "Nuevo nombre del trabajo:",
                                      initialvalue=current_name,
                                      parent=self.root)
        if not new_name:
            return
        new_name = new_name.strip()[:Config.MAX_NAME_LEN]
        if not new_name or new_name == current_name:
            return
        self.current_job_data['name'] = new_name
        self.autosave()
        self.render()
        Dialogs.info("Renombrado", f"Trabajo renombrado a:\n{new_name}", parent=self.root)

    # ------------------------------------------------------------------
    # Guardado
    # ------------------------------------------------------------------
    def autosave(self, notify=True):
        """Guarda el trabajo actual sin lanzar excepciones hacia un clic.
        Si falla, avisa UNA vez (no un cuadro por cada clic)."""
        if not self.current_job_data:
            return False
        try:
            ok = self.data.save_current_job(self.current_job_data)
        except Exception as e:
            self._last_save_error = str(e)
            Utils.write_error_log(traceback.format_exc())
            if notify and not self._save_notified:
                self._save_notified = True
                try:
                    Dialogs.warning("Aviso", f"No se pudo guardar automáticamente:\n{e}",
                                    parent=self.root)
                except Exception:
                    pass
            return False
        if ok:
            self._save_notified = False
            self._last_save_error = ""
        return ok

    @guarded
    def save_job(self, quiet=False):
        if not self.current_job_data:
            return
        ok = self.autosave(notify=False)
        if quiet:
            return
        if ok:
            Dialogs.info("Guardado", "Trabajo guardado correctamente.", parent=self.root)
        else:
            Dialogs.error("Error", f"No se pudo guardar el trabajo.\n{self._last_save_error}",
                          parent=self.root)


if __name__ == "__main__":
    root = tk.Tk()
    app = ArkinodezApp(root)
    root.mainloop()
