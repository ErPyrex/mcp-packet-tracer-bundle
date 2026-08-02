# Extensión Cisco Packet Tracer - MCP Bridge

Este directorio contiene la extensión necesaria para establecer una comunicación bidireccional entre **Cisco Packet Tracer** y el servidor **MCP (Model Context Protocol)**.

## ¿Qué hace esta extensión?
Establece un puente HTTP mediante un bucle de consultas periódicas (long-polling) que corre dentro del motor de JavaScript de Cisco Packet Tracer. Esto permite al servidor MCP enviar comandos de encolamiento de dibujo y configuración, y recibir de vuelta los resultados (como el direccionamiento IP de los dispositivos, estados de interfaces o la topología lógica completa).

## Instrucciones de Instalación y Ejecución

1. Abre **Cisco Packet Tracer**.
2. Dirígete al menú superior y selecciona **Extensions** (Extensiones) > **Builder Code Editor** (Editor de Código Builder).
3. Abre y copia el contenido completo del archivo [`bridge-bootstrap.js`](bridge-bootstrap.js).
4. Pega el código en el área de texto del editor de código en Packet Tracer.
5. Haz clic en el botón **Run** (Ejecutar) situado en la barra de herramientas del editor.
6. Mantén la pestaña/ventana del editor de código abierta en segundo plano para que el bucle de escucha permanezca activo.

> [!IMPORTANT]
> Cada vez que inicies un nuevo archivo, cierres y abras la aplicación o limpies el lienzo manualmente, deberás pulsar **Run** en el Builder Code Editor para levantar el servicio de escucha del puente.
