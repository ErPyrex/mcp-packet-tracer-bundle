# Cisco Packet Tracer - MCP (Model Context Protocol) Bundle

Este repositorio es una distribución empaquetada y optimizada para la automatización, simulación y control programático de **Cisco Packet Tracer** mediante clientes de IA basados en **Model Context Protocol (MCP)** (como Antigravity, Claude Code, etc.). 

Contiene tanto el servidor MCP en Python como la extensión de puente en JavaScript necesaria para el simulador, junto con scripts de automatización de topologías complejas.

---

## 📁 Estructura del Proyecto

*   **`mcp-server/`**: Servidor en Python que expone las herramientas MCP para interactuar con la red en Packet Tracer.
*   **`extension/`**: Contiene `bridge-bootstrap.js`, el script de conexión (bridge) que se ejecuta en el editor de código integrado de Packet Tracer.
*   **`examples/`**: Scripts Python listos para usar como plantillas de despliegue y automatización:
    *   [`create_santiago_network.py`](examples/create_santiago_network.py): Despliegue completo de la topología universitaria del Politécnico Santiago Mariño.
    *   [`wipe_and_deploy.py`](examples/wipe_and_deploy.py): Script de orquestación de limpieza y despliegue secuencial sin duplicados.

---

## 🛠️ Requisitos Previos

*   **Cisco Packet Tracer** (Recomendado v8.2 o superior) corriendo localmente.
*   **Python 3.10+** instalado en el sistema de desarrollo.
*   **Git** instalado para control de versiones.

---

## 🚀 Guía de Instalación y Configuración Rápida

### 1. Levantar el Servidor MCP (Python)

Accede al directorio del servidor, crea tu entorno virtual e instala las dependencias en modo de desarrollo:

```bash
cd mcp-server
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

Una vez instalado, inicia el servidor en segundo plano:

```bash
python -m packet_tracer_mcp
```

*El servidor levantará un puente de escucha HTTP en `http://127.0.0.1:54321`.*

### 2. Iniciar la Extensión en Cisco Packet Tracer

1.  Abre **Cisco Packet Tracer**.
2.  Dirígete a **Extensions** > **Builder Code Editor**.
3.  Copia todo el contenido de [`extension/bridge-bootstrap.js`](extension/bridge-bootstrap.js), pégalo en el editor y haz clic en **Run**.
4.  Mantén el editor en segundo plano. Los logs de Packet Tracer confirmarán la conexión.

---

## 💻 Guía de Uso de Herramientas MCP

Los clientes LLM que implementan el protocolo MCP pueden invocar las siguientes herramientas de forma autónoma:
*   `pt_query_topology`: Obtiene las IPs, puertos y nombres de dispositivos en formato JSON estructurado.
*   `pt_full_build`: Crea topologías completas a partir de un JSON descriptivo.
*   `pt_apply_vlan` / `pt_apply_stp`: Modifica parámetros de capa 2 en switches administrables.
*   `pt_apply_hardening`: Aplica configuraciones seguras (contraseñas encriptadas, SSH, banners, etc.).
*   `pt_health_check` / `pt_diff`: Diagnostica fallos en enlaces físicos, direccionamiento y divergencias de red.

---

## 🔧 Parches y Mejoras Añadidas (Nuestras Modificaciones)

Hemos implementado múltiples parches de confiabilidad y seguridad sobre la base v0.5.0 original del MCP para asegurar una simulación fluida y libre de bloqueos:

### 1. Aislamiento de Errores de JS (try/catch global en Bridge)
*   **Problema:** Si un comando JS lanzado por la IA contenía una excepción de sintaxis o intentaba interactuar con un objeto inexistente, Packet Tracer lanzaba un modal emergente que congelaba el hilo de ejecución principal y requería intervención manual ("Aceptar") del usuario en la pantalla.
*   **Parche:** Envolvimos cada ejecución de comandos en un bloque `try/catch` nativo en el adaptador. Ante cualquier fallo de runtime de la API, el puente ahora devuelve una cadena de error formateada (`ERROR: <descripción>`) al servidor HTTP en lugar de congelar el simulador.

### 2. Soporte Correcto de Enlaces Cruzados (Auto-MDIX Fix)
*   **Problema:** Al conectar dispositivos del mismo tipo (MDI-MDI, como de Servidor a puerto WAN de Router Linksys), el helper de dibujo original mapeaba incorrectamente los cables y los creaba como directos (`8100`), provocando enlaces caídos (triángulos rojos) al no emular Auto-MDIX en dichos puertos de internet domésticos.
*   **Parche:** Modificamos el helper `lwAddLink` para mapear las entradas de cable `"cross"` y `"crossover"` a la constante física `8101` del motor gráfico de Packet Tracer, permitiendo la conmutación física de los enlaces.

### 3. Configuración de WAN en Routers Inalámbricos Linksys
*   **Problema:** Intentar asignar una IP estática al puerto `Internet` (WAN) de un router Linksys WRT300N fallaba silenciosamente debido a que el daemon DHCP interno del router sobreescribía los comandos manuales, y porque los métodos a nivel de dispositivo (`setGateway`) no están definidos para el objeto Linksys.
*   **Parche:** Modificamos los comandos para deshabilitar primero el cliente DHCP del puerto WAN usando `port.setDhcpClientFlag(false)`, e implementamos la configuración de Gateway y DNS a nivel de puerto (`port.setDefaultGateway` y `port.setDnsServerIp`) en lugar del nivel raíz del chasis.

### 4. Ruta Estática Automática en Interfaces WAN por DHCP
*   **Problema:** En el enrutador virtual (Router-PT) usado como cortafuegos (`PC-Firewall`), al configurar la interfaz WAN en DHCP (`ip address dhcp`), la tabla de enrutamiento de Packet Tracer no generaba de manera automática la ruta por defecto (`0.0.0.0 0.0.0.0`), rompiendo la salida a Internet.
*   **Parche:** Agregamos una inyección de enrutamiento explícita (`ip route 0.0.0.0 0.0.0.0 192.168.0.1`) en las directivas de inicialización de IOS del Firewall para garantizar una comunicación fluida a través del Gateway del ISP.

### 5. Configuración de DNS Local
*   **Problema:** La configuración original de DHCP distribuía a los clientes servidores DNS públicos genéricos (`8.8.8.8`), impidiendo que los hosts internos resolvieran el dominio académico del servidor central (`psmbarinas.edu.ve`).
*   **Parche:** Cambiamos la entrega de DNS en la configuración de `ip dhcp pool` del Firewall para apuntar al servidor local de la universidad (`10.10.9.1`).
