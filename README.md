<div align="center">

<table border="0" cellpadding="0" cellspacing="0" style="border-collapse: collapse; border: 1px solid #00ff41;">
  <tr>
    <td align="center" valign="middle" bgcolor="#000000" style="border: none; padding: 0; background-color: #000000;">
      <a href="assets/banners/z1_portada.svg">
        <img src="assets/banners/z1_portada.svg" height="175" alt="Arkinodez Matrix Banner" style="display: block; border: none;" />
      </a>
    </td>
    <td align="center" valign="middle" bgcolor="#000000" style="border: none; padding: 0; background-color: #000000;">
      <a href="assets/icons/logo1.jpeg">
        <img src="assets/icons/logo1.jpeg" height="175" alt="Arkinodez Logo" style="display: block; border: none;" />
      </a>
    </td>
  </tr>
</table>

<br />

![Python](https://img.shields.io/badge/Python-3.x-14532d?style=for-the-badge&logo=python&logoColor=9ca3af&labelColor=000000)
![Plataformas](https://img.shields.io/badge/Plataformas-Windows%20%7C%20Linux-4b5563?style=for-the-badge&labelColor=000000)
![Interfaz](https://img.shields.io/badge/Interfaz-Tkinter-166534?style=for-the-badge&labelColor=000000)
![Versión](https://img.shields.io/badge/Versión-1.0.0-14532d?style=for-the-badge&labelColor=000000)

**Editor visual de arquitecturas basadas en nodos y tópicos.**

Una herramienta de escritorio para diseñar, organizar y documentar estructuras de sistemas inspirados en ROS mediante un lienzo interactivo.

</div>

---

# ARKÍNODEZ

Arkínodez es una aplicación de escritorio desarrollada en Python para la creación y visualización de arquitecturas basadas en nodos y tópicos sobre un lienzo interactivo.

Permite representar conexiones entre nodos, incorporar imágenes de referencia, organizar elementos y documentar cada componente mediante descripciones individuales.

Su enfoque está orientado al diseño conceptual, la planificación y la documentación de arquitecturas de sistemas robóticos.

**Claridad estructural. Organización técnica. Diseño visual.**

Arkínodez no implementa comunicación ROS real ni ejecuta nodos: funciona como una herramienta de representación y documentación visual.

<!-- IMAGEN: Vista general de Arkínodez. Reemplaza el src por tu captura (.png) -->
<p align="center">
  <img src="assets/screenshots/scr1.png" width="80%" alt="Vista general de Arkínodez" />
</p>

## Contenido

- [Características](#características)
- [Interfaz de usuario](#interfaz-de-usuario)
- [Descargas](#descargas)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Uso](#uso)
- [Herramientas de edición](#herramientas-de-edición)
- [Gestión de trabajos](#gestión-de-trabajos)
- [Archivos generados](#archivos-generados)
- [Exportación](#exportación)
- [Compatibilidad](#compatibilidad)
- [Seguridad y confiabilidad](#seguridad-y-confiabilidad)
- [Arquitectura](#arquitectura)
- [Limitaciones](#limitaciones)
- [Buenas prácticas](#buenas-prácticas)

## Características

- **Editor visual:** Construcción de arquitecturas mediante un lienzo interactivo.
- **Nodos:** Creación, selección, desplazamiento y edición de nodos.
- **Tópicos:** Conexión visual entre nodos mediante líneas direccionales.
- **Conexiones múltiples:** Permite representar varios tópicos entre un mismo par de nodos utilizando curvas independientes.
- **Imágenes:** Incorporación de imágenes de referencia dentro del lienzo.
- **Edición contextual:** Modificación y eliminación de elementos mediante clic derecho.
- **Zoom y desplazamiento:** Navegación por el lienzo mediante controles del mouse.
- **Panel descriptivo:** Visualización organizada de las propiedades y descripciones de cada elemento.
- **Gestión de trabajos:** Creación, apertura, renombrado y eliminación de proyectos.
- **Guardado automático:** Conservación de los cambios realizados durante la edición.
- **Persistencia JSON:** Almacenamiento de la estructura de los trabajos en archivos JSON.
- **Exportación PNG:** Generación de imágenes completas de los diagramas.
- **Exportación PDF:** Generación de documentos con el diagrama y las descripciones de sus elementos.
- **Interfaz multiplataforma:** Adaptaciones para Windows, Linux y determinados comportamientos de macOS.
- **Diseño técnico:** Interfaz oscura con un área de trabajo blanca para facilitar la lectura de los diagramas.

## Interfaz de usuario

Arkínodez organiza su entorno de trabajo en dos áreas principales:

| Área | Función |
|---|---|
| Lienzo interactivo | Creación, organización y visualización de arquitecturas. |
| Panel descriptivo | Consulta de nombres, tipos y descripciones de los elementos. |

La interfaz permite trabajar con los elementos gráficos y sus descripciones de manera sincronizada, manteniendo una única referencia de selección.

## Descargas

Arkínodez **v1.0.0** está disponible como aplicación lista para usar. Con estos paquetes no necesitas clonar el repositorio ni instalar Python.

| Sistema | Paquete | Recomendado para | Tamaño | Enlace |
|---|---|---|---|---|
| Windows (x64) | Instalador | Uso habitual en el equipo. | 16,7 MB | [Descargar](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/Arkinodez-1.0.0-windows-setup.exe) |
| Windows (x64) | Portable | Ejecutar sin instalar. | 21,5 MB | [Descargar](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/Arkinodez-1.0.0-windows-portable.exe) |
| Ubuntu / Debian (x86_64) | `.deb` | Instalación integrada al sistema. | 27,4 MB | [Descargar](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/arkinodez_1.0.0_amd64.deb) |
| Linux (x86_64) | `.tar.gz` | Ejecutar sin instalar. | 37,5 MB | [Descargar](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/Arkinodez-1.0.0-linux-x86_64.tar.gz) |

**Arquitectura:** Arquitectura: los paquetes listos para usar están compilados para equipos de 64 bits (x64, también llamado x86_64 o amd64). Esto no limita el uso de Arkínodez: es de código abierto, así que en otras arquitecturas, como 32 bits o ARM, puedes probar a ejecutarlo o compilarlo desde el código fuente. También puedes modificarlo y apoyarte en una inteligencia artificial para adaptarlo a tus necesidades.

### Windows (x64)

[![Instalador](https://img.shields.io/badge/Descargar-Instalador-0b2e59?style=for-the-badge&labelColor=000000)](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/Arkinodez-1.0.0-windows-setup.exe) [![Portable](https://img.shields.io/badge/Descargar-Portable-4b5563?style=for-the-badge&labelColor=000000)](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/Arkinodez-1.0.0-windows-portable.exe)

**Opción A: instalador**

1. Descarga `Arkinodez-1.0.0-windows-setup.exe`.
2. Abre la carpeta **Descargas** y haz doble clic en el archivo.
3. Sigue los pasos del asistente de instalación.
4. Abre **Arkínodez** desde el menú Inicio.

**Opción B: versión portable**

1. Descarga `Arkinodez-1.0.0-windows-portable.exe`.
2. Muévelo a una carpeta donde tengas permisos de escritura.
3. Haz doble clic para ejecutarlo.

**Nota:** Si Windows SmartScreen muestra una advertencia, verifica la integridad del archivo y después selecciona **Más información → Ejecutar de todas formas**.

<!-- IMAGEN: Instalación en Windows. Reemplaza el src por tu captura (.png) 
<p align="center">
  <img src="assets/screenshots/instalacion_windows.svg" width="80%" alt="Instalación en Windows" />
</p> -->

### Ubuntu / Debian (x86_64)

[![Paquete DEB](https://img.shields.io/badge/Descargar-Paquete%20DEB-0b2e59?style=for-the-badge&labelColor=000000)](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/arkinodez_1.0.0_amd64.deb)

1. Descarga `arkinodez_1.0.0_amd64.deb`.
2. Abre una terminal y accede a la carpeta de descargas (puede llamarse `Descargas` o `Downloads`):

```bash
cd ~/Descargas
```

3. Instala el paquete:

```bash
sudo apt install ./arkinodez_1.0.0_amd64.deb
```

4. Abre **Arkínodez** desde el menú de aplicaciones o ejecuta:

```bash
arkinodez
```

### Linux (x86_64, versión comprimida)

[![TAR.GZ](https://img.shields.io/badge/Descargar-TAR.GZ-4b5563?style=for-the-badge&labelColor=000000)](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/Arkinodez-1.0.0-linux-x86_64.tar.gz)

1. Descarga `Arkinodez-1.0.0-linux-x86_64.tar.gz`.
2. Abre una terminal en la carpeta de descargas.
3. Extrae el contenido:

```bash
tar -xzf Arkinodez-1.0.0-linux-x86_64.tar.gz
```

4. Ejecuta la aplicación:

```bash
cd Arkinodez
./Arkinodez
```

**Nota:** Conserva la carpeta `_internal/` junto al ejecutable.

<!-- IMAGEN: Arkínodez en Linux. Reemplaza el src por tu captura (.png)
<p align="center">
  <img src="assets/screenshots/ejecucion_linux.svg" width="80%" alt="Arkínodez en Linux" />
</p> -->

### Verificar la descarga (opcional)

Descarga [`SHA256SUMS.txt`](https://github.com/zavomeda/Arkinodez/releases/download/v1.0.0/SHA256SUMS.txt) en la misma carpeta que el paquete.

**Linux**

```bash
sha256sum -c SHA256SUMS.txt --ignore-missing
```

**Windows (PowerShell)**

```powershell
Get-FileHash .\Arkinodez-1.0.0-windows-setup.exe -Algorithm SHA256
```

Compara el resultado con la línea correspondiente de `SHA256SUMS.txt`. Para la versión portable, cambia el nombre del archivo en el comando.

## Requisitos

Los siguientes requisitos aplican a la ejecución desde el código fuente.

### Requisitos mínimos

| Componente | Requisito |
|---|---|
| Python | Python 3 |
| Sistema operativo | Windows o Linux |
| Interfaz gráfica | Tkinter |
| Almacenamiento | Permisos de escritura en el directorio de datos |
| Arquitectura | Un único archivo principal de Python |

La versión mínima exacta de Python no está fijada en el código fuente.

### Dependencias

Arkínodez utiliza principalmente la biblioteca estándar de Python.

**Dependencia obligatoria**

| Biblioteca | Función |
|---|---|
| Tkinter | Interfaz gráfica, ventanas, controles y lienzo. |

**Dependencias opcionales**

| Biblioteca | Función |
|---|---|
| Pillow | Procesamiento, visualización y exportación de imágenes. |
| ReportLab | Generación de documentos PDF. |

### Instalación de dependencias

**Windows**

Tkinter normalmente viene incluido en las instalaciones oficiales de Python.

```bash
python -m pip install Pillow reportlab
```

**Ubuntu / Debian**

```bash
sudo apt update
sudo apt install python3-tk
```

```bash
python3 -m pip install Pillow reportlab
```

**Fedora**

```bash
sudo dnf install python3-tkinter
```

```bash
python3 -m pip install Pillow reportlab
```

**Nota:** Pillow y ReportLab no son obligatorios para iniciar las funciones básicas del editor. Algunas operaciones de imágenes y PDF requieren estas bibliotecas.

## Instalación

Además de los paquetes de [Descargas](#descargas), Arkínodez puede ejecutarse directamente desde su código fuente.

Clona el repositorio:

```bash
git clone https://github.com/zavomeda/Arkinodez.git
```

Accede al directorio:

```bash
cd Arkinodez
```

Ejecuta la aplicación:

**Windows**

```bash
python Arkinodez.py
```

**Linux**

```bash
python3 Arkinodez.py
```

La estructura recomendada del proyecto es:

```text
Arkinodez/
│
├── Arkinodez.py
│
├── assets/
│   └── icons/
│       └── logo1.jpeg
│
└── data/
    └── (se genera automáticamente)
```

El nombre del archivo principal debe coincidir con el utilizado en los comandos de ejecución.

## Uso

### 1. Crear una arquitectura

Al iniciar Arkínodez, puedes crear un nuevo trabajo y acceder al editor visual.

Las herramientas principales permiten:

1. **+ Nodo:** Inserta un nodo en la posición seleccionada del lienzo.
2. **+ Tópico:** Permite seleccionar dos nodos para establecer una conexión visual.
3. **+ Imagen:** Incorpora una imagen de referencia al diagrama.
4. **Seleccionar:** Permite seleccionar y desplazar elementos.
5. **Eliminar:** Elimina el elemento seleccionado.
6. **Limpiar:** Vacía el lienzo después de confirmar la operación.

### 2. Editar elementos

El clic derecho sobre un nodo, tópico o imagen permite acceder a su ventana de edición.

Se pueden modificar los nombres y las descripciones de los elementos, así como las propiedades disponibles para cada tipo.

### 3. Organizar el diagrama

El lienzo permite:

- Arrastrar nodos e imágenes.
- Seleccionar conexiones y elementos.
- Desplazar la vista arrastrando sobre espacios vacíos.
- Utilizar el botón central del mouse para desplazar el lienzo.
- Acercar y alejar la vista mediante la rueda del mouse.
- Visualizar múltiples conexiones entre los mismos nodos mediante curvas independientes.

### 4. Consultar descripciones

El panel lateral organiza los elementos del trabajo y presenta sus datos de manera estructurada.

La selección de un elemento en el lienzo se refleja en su correspondiente tarjeta descriptiva.

## Herramientas de edición

| Herramienta | Descripción |
|---|---|
| Nodos | Representación gráfica de componentes del sistema. |
| Tópicos | Conexiones direccionales entre nodos. |
| Imágenes | Recursos gráficos incorporados al diagrama. |
| Selección | Identificación y edición de elementos. |
| Zoom | Modificación de la escala visual. |
| Paneo | Desplazamiento del área de trabajo. |
| Descripciones | Documentación individual de los componentes. |

### Conexiones múltiples

Arkínodez permite representar varios tópicos entre un mismo par de nodos sin superponer todas las conexiones.

Su distribución visual sigue este comportamiento:

- Primer tópico: conexión recta.
- Segundo tópico: curva superior.
- Tercer tópico: curva inferior.
- Conexiones adicionales: alternancia de curvas superiores e inferiores.

Esta distribución facilita la lectura de arquitecturas con múltiples relaciones entre componentes.

<!-- IMAGEN: Editor de nodos y tópicos. Reemplaza el src por tu captura (.png) -->
<p align="center">
  <img src="assets/screenshots/scr2.png" width="80%" alt="Editor de nodos y tópicos" />
</p>

## Gestión de trabajos

Arkínodez incorpora un sistema de administración de trabajos independientes.

Cada trabajo dispone de:

- Identificador único.
- Nombre personalizado.
- Fecha de creación.
- Fecha de actualización.
- Elementos asociados.
- Directorio propio para almacenar imágenes.

Las operaciones disponibles incluyen:

- Crear nuevos trabajos.
- Abrir trabajos existentes.
- Renombrar trabajos.
- Eliminar trabajos.
- Guardar automáticamente los cambios.

## Archivos generados

Arkínodez utiliza archivos JSON para conservar la estructura de cada trabajo y archivos PNG para almacenar las imágenes incorporadas.

Los datos se organizan dentro de la carpeta `data/`, que se crea automáticamente durante la ejecución.

Ejemplo de organización:

```text
Arkinodez/
│
├── Arkinodez.py
│
├── assets/
│   └── icons/
│       └── logo1.jpeg
│
└── data/
    │
    ├── trabajo_1/
    │   ├── trabajo_1.json
    │   └── imagenes/
    │       ├── trabajo_1_imagen_1.png
    │       └── trabajo_1_imagen_2.png
    │
    └── trabajo_2/
        ├── trabajo_2.json
        └── imagenes/
```

La ubicación definitiva de `data/` se determina automáticamente según las rutas disponibles y los permisos de escritura del sistema operativo.

| Archivo o directorio | Función |
|---|---|
| `data/` | Almacenamiento general de los trabajos. |
| `trabajo_N/` | Directorio independiente de cada trabajo. |
| `trabajo_N.json` | Estructura, propiedades y datos del trabajo. |
| `imagenes/` | Recursos gráficos asociados al trabajo. |
| `error.log` | Registro de errores de ejecución. |

## Exportación

Arkínodez incorpora herramientas para generar documentación y recursos gráficos a partir del trabajo actual.

### Exportación PNG

Permite generar una imagen del diagrama completo, independientemente de la zona visible del lienzo.

Características:

- Fondo blanco.
- Conservación de nodos y conexiones.
- Inclusión de imágenes incorporadas.
- Márgenes automáticos.
- Ajuste de resolución para la exportación.

Formato generado: `.png`.

**Requisito:** Pillow.

<!-- IMAGEN: Ejemplo de exportación PNG / PDF. Reemplaza el src por tu captura (.png) -->
<p align="center">
  <img src="assets/screenshots/scr3.png" width="80%" alt="Ejemplo de exportación PNG / PDF" />
</p>

### Exportación PDF

Genera un documento que integra:

- Nombre del trabajo.
- Representación gráfica del diagrama.
- Identificación de los elementos.
- Descripciones de nodos, tópicos e imágenes.
- Organización de la información en páginas.

Formato generado: `.pdf`.

**Requisitos:** Pillow y ReportLab.

<!-- IMAGEN: Ejemplo de exportación PNG / PDF. Reemplaza el src por tu captura (.png) -->
<p align="center">
  <img src="assets/screenshots/scr4.png" width="80%" alt="Ejemplo de exportación PNG / PDF" />
</p>

<p align="center">
  <img src="assets/screenshots/scr5.png" width="80%" alt="Ejemplo de exportación PNG / PDF" />
</p>

## Compatibilidad

Arkínodez incorpora adaptaciones para distintos sistemas operativos, procurando mantener un comportamiento coherente de la interfaz y sus operaciones.

| Característica | Windows | Linux |
|---|:---:|:---:|
| Interfaz Tkinter | Sí | Sí |
| Creación de nodos | Sí | Sí |
| Conexiones visuales | Sí | Sí |
| Gestión de imágenes | Sí | Sí |
| Persistencia JSON | Sí | Sí |
| Exportación PNG | Sí* | Sí* |
| Exportación PDF | Sí* | Sí* |
| Zoom y desplazamiento | Sí | Sí |
| Adaptación de mouse | Sí | Sí |

*Las funciones de exportación dependen de las bibliotecas opcionales correspondientes.*

**Integración con Windows**

- Adaptación de la barra de título oscura.
- Compatibilidad con las convenciones de rutas de Windows.
- Identificación del entorno de ejecución empaquetado.
- Adaptación de eventos del mouse.

**Integración con Linux**

- Compatibilidad con las convenciones de rutas del sistema.
- Detección de permisos de escritura.
- Adaptación de eventos de la rueda del mouse.
- Reconocimiento de patrones de archivos que distinguen mayúsculas y minúsculas.

**macOS:** El código incluye adaptaciones específicas para eventos del mouse, botones y ventanas. Su compatibilidad integral no se establece como objetivo de esta versión.

## Seguridad y confiabilidad

Arkínodez incorpora mecanismos destinados a proteger la integridad de los trabajos y mantener un comportamiento estable durante la edición.

Entre ellos:

1. **Guardado atómico:** Utiliza archivos temporales, `flush()`, `os.fsync()` y `os.replace()` para reducir el riesgo de corrupción de archivos JSON.
2. **Validación de datos:** Normaliza los trabajos cargados y comprueba la integridad básica de sus elementos.
3. **Identificadores únicos:** Utiliza UUID para identificar elementos y trabajos.
4. **Protección de operaciones:** Evita la ejecución simultánea de determinadas acciones mediante un mecanismo de control de reentrada.
5. **Estado de selección centralizado:** Mantiene una única fuente de referencia para la selección de elementos.
6. **Redibujado optimizado:** Agrupa solicitudes de actualización del lienzo para reducir operaciones innecesarias.
7. **Gestión de imágenes:** Utiliza caché para reducir el procesamiento repetitivo de recursos gráficos.
8. **Registro de errores:** Almacena información de errores en `error.log`.
9. **Protección de datos:** Evita recrear automáticamente trabajos que hayan sido eliminados durante determinadas operaciones de guardado.

## Arquitectura

Arkínodez mantiene una arquitectura interna organizada por responsabilidades, distribuida en un único archivo Python.

| Componente | Responsabilidad |
|---|---|
| `Brand` | Identidad y nombre de la aplicación. |
| `Theme` | Colores, tipografías y configuración visual. |
| `Config` | Constantes, rutas y parámetros generales. |
| `Utils` | Identificadores, validación, rutas y utilidades. |
| `DataService` | Persistencia, carga y administración de trabajos. |
| `CanvasEngine` | Geometría, dibujo, selección y representación gráfica. |
| `PdfExporter` | Generación de documentos PDF. |
| `Dialogs` | Ventanas de información, confirmación y edición. |
| `ArkinodezApp` | Gestión principal de la aplicación e interacciones. |

La arquitectura separa las responsabilidades de persistencia, representación gráfica y gestión de la interfaz, manteniendo una distribución sencilla para facilitar su ejecución y mantenimiento.

## Limitaciones

Arkínodez está diseñado para el diseño y la documentación visual de arquitecturas.

No realiza las siguientes operaciones:

- Ejecutar nodos ROS.
- Establecer comunicación real mediante tópicos ROS.
- Conectarse a un ROS Master.
- Controlar dispositivos robóticos.
- Simular sistemas robóticos.
- Sustituir herramientas como RViz, Gazebo o rqt_graph.
- Generar automáticamente código ejecutable de ROS.
- Validar la funcionalidad de una arquitectura robótica real.

Su propósito es facilitar la representación, organización y documentación de sistemas basados en nodos y tópicos.

## Buenas prácticas

- **Conserva los archivos de datos:** Realiza copias de seguridad de la carpeta `data/`.
- **Mantén los recursos:** No elimines los archivos de `assets/` si deseas conservar la identidad visual.
- **Instala las dependencias opcionales:** Pillow y ReportLab son necesarios para las funciones de exportación correspondientes.
- **Organiza tus trabajos:** Utiliza nombres descriptivos para identificar cada arquitectura.
- **Mantén rutas estables:** Evita modificar manualmente la estructura interna de almacenamiento.
- **Conserva el código original:** Los archivos de datos y el código fuente deben mantenerse separados.

---

<div align="center">

<a href="assets/banners/z2_pie_portada.svg">
  <img src="assets/banners/z2_pie_portada.svg" width="100%" height="100" alt="Pie de página de Arkinodez" style="display: block; border: 1px solid #00ff41;" />
</a>

</div>
