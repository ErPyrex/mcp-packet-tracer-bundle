# Extensión Cisco Packet Tracer - MCP Bridge

Este directorio contiene la extensión necesaria para establecer una comunicación bidireccional entre **Cisco Packet Tracer** y el servidor **MCP (Model Context Protocol)**.

## ¿Qué hace esta extensión?
Establece un puente HTTP mediante un bucle de consultas periódicas (long-polling) que corre dentro del motor de JavaScript de Cisco Packet Tracer. Esto permite al servidor MCP enviar comandos de encolamiento de dibujo y configuración, y recibir de vuelta los resultados (como el direccionamiento IP de los dispositivos, estados de interfaces o la topología lógica completa).

## Instrucciones de Instalación y Ejecución

Existen dos métodos para levantar la extensión de puente en Packet Tracer:

### Método A: Abrir el Proyecto del Script (`Builder.pts`) [Recomendado]

1. Abre **Cisco Packet Tracer**.
2. Dirígete al menú superior y selecciona **Extensions** (Extensiones) > **Builder Code Editor** (Editor de Código Builder).
3. En la barra de herramientas de la ventana del editor de código, haz clic en **Open** (Abrir).
4. Selecciona el archivo [`Builder.pts`](Builder.pts) que se encuentra en este directorio. Esto cargará el proyecto del puente completo con todas sus configuraciones.
5. Haz clic en el botón **Run** (Ejecutar) para iniciar el puente de escucha.

### Método B: Copiado Manual (`bridge-bootstrap.js`)

1. Abre **Cisco Packet Tracer**.
2. Dirígete a **Extensions** > **Builder Code Editor**.
3. Copia el contenido completo del archivo [`bridge-bootstrap.js`](bridge-bootstrap.js).
4. Pégalo en el editor de código de Packet Tracer.
5. Haz clic en el botón **Run** (Ejecutar).

> [!IMPORTANT]
> Cada vez que inicies un nuevo archivo, cierres y abras la aplicación o limpies el lienzo manualmente, deberás pulsar **Run** en el Builder Code Editor para levantar el servicio de escucha del puente.
