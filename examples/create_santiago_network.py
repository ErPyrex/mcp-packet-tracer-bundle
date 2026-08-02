import urllib.request
import urllib.parse
import json
import time

BRIDGE_URL = "http://127.0.0.1:54321"

OFFICIAL_PATCHES_JS = (
    '/* PT-MCP Bridge Patches */\n'
    'this.addModule = function(deviceName, slot, model) {\n'
    '  var device = ipc.network().getDevice(deviceName); if (!device) { return false; }\n'
    '  var hasPower = typeof device.getPower === "function" && typeof device.setPower === "function";\n'
    '  var powerState = false;\n'
    '  if (hasPower) { powerState = device.getPower(); device.setPower(false); }\n'
    '  var moduleType = allModuleTypes[model];\n'
    '  var result = device.addModule(slot, moduleType, model);\n'
    '  if (hasPower && powerState) { device.setPower(true);\n'
    '  if (typeof device.skipBoot === "function") { device.skipBoot(); } }\n'
    '  if (result != true) { return false; } return true;\n'
    '};\n'
    'this.lwAddDevice = function(name, deviceType, model, x, y) {\n'
    '  var lw = ipc.appWindow().getActiveWorkspace().getLogicalWorkspace();\n'
    '  var autoName = lw.addDevice(deviceType, model, x, y);\n'
    '  if (autoName && autoName !== name) {\n'
    '    var d = ipc.network().getDevice(autoName);\n'
    '    if (d && typeof d.setName === "function") { d.setName(name); }\n'
    '  }\n'
    '  if (!ipc.network().getDevice(name)) { try { addDevice(name, model, x, y); } catch (e) {} }\n'
    '  return name;\n'
    '};\n'
    'this.lwAddLink = function(d1, p1, d2, p2, cable) {\n'
    '  var CT = {straight:8100,cross:8101,crossover:8101,roll:8102,fiber:8103,\n'
    '  phone:8104,cable:8105,serial:8106,auto:8107,console:8108,wireless:8109,\n'
    '  coaxial:8110,octal:8111,cellular:8112,usb:8113,custom_io:8114};\n'
    '  var t = (typeof cable === "number") ? cable : (CT[(cable || "auto").toLowerCase()] || 8107);\n'
    '  var lw = ipc.appWindow().getActiveWorkspace().getLogicalWorkspace();\n'
    '  return lw.createLink(d1, p1, d2, p2, t);\n'
    '};\n'
    'this.configurePcIp = function(deviceName, dhcpEnabled, ipaddress, subnetMask, defaultGateway, dnsServer) {\n'
    '  var device = ipc.network().getDevice(deviceName); if (!device) { return false; }\n'
    '  var port = null;\n'
    '  if (typeof device.getPorts === "function") {\n'
    '    var ports = device.getPorts();\n'
    '    for (var i = 0; i < ports.length; i++) {\n'
    '      var pn = ports[i]; if (typeof pn !== "string") continue;\n'
    '      if (pn.indexOf("Ethernet") >= 0 || pn === "Wireless0") {\n'
    '        var p = device.getPort(pn); if (p) { port = p; break; }\n'
    '      }\n'
    '    }\n'
    '  }\n'
    '  if (!port) { port = device.getPort("FastEthernet0"); }\n'
    '  if (!port) { return false; }\n'
    '  if (dhcpEnabled === true || dhcpEnabled === false) {\n'
    '    if (typeof device.setDhcpFlag === "function") { device.setDhcpFlag(dhcpEnabled); }\n'
    '  }\n'
    '  if (ipaddress && subnetMask) port.setIpSubnetMask(ipaddress, subnetMask);\n'
    '  if (defaultGateway) {\n'
    '    if (typeof device.setDefaultGateway === "function") { device.setDefaultGateway(defaultGateway); }\n'
    '    else if (typeof port.setDefaultGateway === "function") { port.setDefaultGateway(defaultGateway); }\n'
    '  }\n'
    '  if (dnsServer && typeof port.setDnsServerIp === "function") { port.setDnsServerIp(dnsServer); }\n'
    '  return true;\n'
    '};\n'
    'this.configureIosDevice = function(deviceName, commands) {\n'
    '  var device = ipc.network().getDevice(deviceName); if (!device) { return false; }\n'
    '  if (typeof device.skipBoot !== "function" || typeof device.enterCommand !== "function") { return false; }\n'
    '  device.skipBoot(); var commandsArray = commands.split("\\n");\n'
    '  device.enterCommand("!", "global");\n'
    '  for (var i = 0; i < commandsArray.length; i++) { device.enterCommand(commandsArray[i], ""); }\n'
    '  device.enterCommand("write memory", "enable"); return true;\n'
    '};\n'
    'this.configureWireless = function(deviceName, isAP, ssid, authType, wpaType, key, channel, portName) {\n'
    '  var d = ipc.network().getDevice(deviceName); if (!d) return false;\n'
    '  var p = d.getPort(portName || "Wireless0"); if (!p) return false;\n'
    '  if (isAP) {\n'
    '    p.setSsid(ssid); p.setChannel(channel || 6);\n'
    '    p.setAuthenticationType(authType || 0);\n'
    '  } else {\n'
    '    p.setSsid(ssid); p.setAuthenticationType(authType || 0);\n'
    '    if (authType === 3) p.setWpa2Psk(key);\n'
    '  }\n'
    '  return true;\n'
    '};\n'
    'this.swapLaptopToWireless = function(deviceName) {\n'
    '  var device = ipc.network().getDevice(deviceName); if (!device) { return false; }\n'
    '  var hasPower = typeof device.getPower === "function" && typeof device.setPower === "function";\n'
    '  if (hasPower) { device.setPower(false); }\n'
    '  try { device.removeModule("0"); } catch (e) {}\n'
    '  var result = device.addModule("0", allModuleTypes["PT-LAPTOP-NM-1W"], "PT-LAPTOP-NM-1W");\n'
    '  if (hasPower) { device.setPower(true);\n'
    '  if (typeof device.skipBoot === "function") { device.skipBoot(); } }\n'
    '  return result == true;\n'
    '};\n'
)

def send_and_wait(js_code):
    try:
        req = urllib.request.Request(
            f"{BRIDGE_URL}/queue",
            data=js_code.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.read().decode("utf-8")
    except Exception as e:
        print(f"Error: {e}")
    return None

def clear_queue():
    print("Vaciando cola de comandos pendientes en el servidor...")
    count = 0
    while True:
        try:
            req = urllib.request.Request(f"{BRIDGE_URL}/next", method="GET")
            with urllib.request.urlopen(req, timeout=0.5) as r:
                body = r.read().decode("utf-8")
                if not body:
                    break
                count += 1
        except:
            break
    print(f"Cola vaciada: {count} comandos eliminados.")

def run_deployment():
    clear_queue()
    print("Sincronizando parches...")
    send_and_wait(OFFICIAL_PATCHES_JS)
    
    print("Limpiando lienzo...")
    clear_js = (
        'var net=ipc.network(); var count=net.getDeviceCount(); var names=[];\n'
        'for(var i=0; i<count; i++) { var d=net.getDeviceAt(i); if(d) names.push(d.getName()); }\n'
        'var lw=ipc.appWindow().getActiveWorkspace().getLogicalWorkspace();\n'
        'for(var i=0; i<names.length; i++) { try { lw.removeDevice(names[i]); } catch(e){} }\n'
        'reportResult("clear_done");\n'
    )
    send_and_wait(clear_js)
    time.sleep(2)
    
    commands = []
    
    # 1. ISPs
    commands.append(('lwAddDevice("Digicable", 9, "Server-PT", 100, 50);', "Crear ISP Digicable"))
    commands.append(('lwAddDevice("CANTV", 9, "Server-PT", 100, 180);', "Crear ISP CANTV"))
    
    # 2. Router WiFi ISP (Linksys-WRT300N)
    commands.append(('lwAddDevice("Router-WiFi-ISP", 11, "Linksys-WRT300N", 250, 100);', "Crear Router WiFi ISP"))
    
    # 3. Camara WiFi (CAM-2) asociada al WiFi del ISP
    commands.append(('lwAddDevice("CAM-2", 39, "Webcam", 250, 10);', "Crear Camara WiFi (CAM-2)"))
    
    # 4. PC Firewall (Router-PT en modo Enrutador/DHCP)
    commands.append(('lwAddDevice("PC-Firewall", 0, "Router-PT", 380, 100);', "Crear PC Firewall"))
    
    # 5. Switch Principal Administrable (SW-CORE)
    commands.append(('lwAddDevice("SW-CORE", 1, "2960-24TT", 500, 100);', "Crear Switch Administrable (SW-CORE)"))
    
    # 6. Main Server
    commands.append(('lwAddDevice("MainServer", 9, "Server-PT", 500, 20);', "Crear Servidor Principal"))
    
    # 7. LAN Camera (CAM-1)
    commands.append(('lwAddDevice("CAM-1", 39, "Webcam", 500, 180);', "Crear Camara LAN (Webcam)"))
    
    # 8. Core WiFi Router
    commands.append(('lwAddDevice("Router-WiFi-Core", 11, "Linksys-WRT300N", 500, 260);', "Crear Router WiFi Principal"))
    
    # 9. Switch Subdirección No Administrable (SW-SUB)
    commands.append(('lwAddDevice("SW-SUB", 1, "2960-24TT", 650, 150);', "Crear Switch Subdireccion (SW-SUB)"))
    
    # 10. Subdirección WiFi Router
    commands.append(('lwAddDevice("Router-WiFi-SUB", 11, "Linksys-WRT300N", 650, 250);', "Crear Router WiFi Subdireccion"))
    
    # 11. 8 computadoras de Subdirección directas a SW-SUB
    for i in range(1, 9):
        x = 600 if i <= 4 else 700
        y = 350 + (i - 1) % 4 * 60
        commands.append((f'lwAddDevice("PC-SUB-{i}", 8, "PC-PT", {x}, {y});', f"Crear PC-SUB-{i}"))
        
    # 12. Switch No Administrable Intermedio para 2 computadoras (SW-SUB-UNADM-2)
    commands.append(('lwAddDevice("SW-SUB-UNADM-2", 1, "2960-24TT", 650, 600);', "Crear Switch No Administrable Intermedio Sub"))
    commands.append(('lwAddDevice("PC-SUB-A1", 8, "PC-PT", 600, 660);', "Crear PC-SUB-A1"))
    commands.append(('lwAddDevice("PC-SUB-A2", 8, "PC-PT", 700, 660);', "Crear PC-SUB-A2"))
    
    # 13. Switch Administrable Intermedio para 2 computadoras y 1 impresora (SW-SUB-ADM-3)
    commands.append(('lwAddDevice("SW-SUB-ADM-3", 1, "2960-24TT", 480, 480);', "Crear Switch Administrable Intermedio Sub"))
    commands.append(('lwAddDevice("PC-SUB-B1", 8, "PC-PT", 410, 520);', "Crear PC-SUB-B1"))
    commands.append(('lwAddDevice("PC-SUB-B2", 8, "PC-PT", 410, 580);', "Crear PC-SUB-B2"))
    commands.append(('lwAddDevice("PRN-SUB", 10, "Printer-PT", 410, 640);', "Crear Impresora Subdireccion"))
    
    # 14. Switch Administrable Dirección (SW-DIR-ADM, sin configurar)
    commands.append(('lwAddDevice("SW-DIR-ADM", 1, "2960-24TT", 850, 150);', "Crear Switch Administrable Direccion"))
    
    # 15. Switch No Administrable Dirección (SW-DIR-UNADM)
    commands.append(('lwAddDevice("SW-DIR-UNADM", 1, "2960-24TT", 850, 250);', "Crear Switch No Administrable Direccion"))
    
    # 16. Dirección WiFi Router
    commands.append(('lwAddDevice("Router-WiFi-DIR", 11, "Linksys-WRT300N", 850, 350);', "Crear Router WiFi Direccion"))
    
    # 17. 8 computadoras de Dirección directas a SW-DIR-UNADM
    for i in range(1, 9):
        x = 800 if i <= 4 else 900
        y = 450 + (i - 1) % 4 * 60
        commands.append((f'lwAddDevice("PC-DIR-{i}", 8, "PC-PT", {x}, {y});', f"Crear PC-DIR-{i}"))

    # --- Cableado (Links) ---
    # Digicable -> Router-WiFi-ISP (Internet WAN) [cross]
    commands.append(('lwAddLink("Digicable", "FastEthernet0", "Router-WiFi-ISP", "Internet", "cross");', "Enlace Digicable -> Router-WiFi-ISP"))
    
    # Router-WiFi-ISP (Ethernet 1) -> PC-Firewall (FastEthernet0/0) [straight]
    commands.append(('lwAddLink("Router-WiFi-ISP", "Ethernet 1", "PC-Firewall", "FastEthernet0/0", "straight");', "Enlace Router-WiFi-ISP -> PC-Firewall"))
    
    # PC-Firewall (FastEthernet1/0) -> SW-CORE (FastEthernet0/1) [straight]
    commands.append(('lwAddLink("PC-Firewall", "FastEthernet1/0", "SW-CORE", "FastEthernet0/1", "straight");', "Enlace PC-Firewall -> SW-CORE"))
    
    # SW-CORE -> MainServer (FastEthernet0) [straight]
    commands.append(('lwAddLink("SW-CORE", "FastEthernet0/2", "MainServer", "FastEthernet0", "straight");', "Enlace SW-CORE -> MainServer"))
    
    # SW-CORE -> CAM-1 (GigabitEthernet3) [straight]
    commands.append(('lwAddLink("SW-CORE", "FastEthernet0/3", "CAM-1", "GigabitEthernet3", "straight");', "Enlace SW-CORE -> CAM-1"))
    
    # SW-CORE -> Router-WiFi-Core (Internet WAN) [straight]
    commands.append(('lwAddLink("SW-CORE", "FastEthernet0/4", "Router-WiFi-Core", "Internet", "straight");', "Enlace SW-CORE -> Router-WiFi-Core"))
    
    # SW-CORE -> SW-SUB (FastEthernet0/1) [cross]
    commands.append(('lwAddLink("SW-CORE", "FastEthernet0/5", "SW-SUB", "FastEthernet0/1", "cross");', "Enlace SW-CORE -> SW-SUB"))
    
    # SW-SUB-UNADM-2 -> Router-WiFi-SUB (Internet WAN) [straight]
    commands.append(('lwAddLink("SW-SUB-UNADM-2", "FastEthernet0/4", "Router-WiFi-SUB", "Internet", "straight");', "Enlace SW-SUB-UNADM-2 -> Router-WiFi-SUB"))
    
    # SW-SUB -> 8 computadoras de Subdirección
    for i in range(1, 9):
        commands.append((f'lwAddLink("SW-SUB", "FastEthernet0/{i+2}", "PC-SUB-{i}", "FastEthernet0", "straight");', f"Enlace SW-SUB -> PC-SUB-{i}"))
        
    # SW-SUB -> SW-SUB-UNADM-2 [cross]
    commands.append(('lwAddLink("SW-SUB", "FastEthernet0/11", "SW-SUB-UNADM-2", "FastEthernet0/1", "cross");', "Enlace SW-SUB -> SW-SUB-UNADM-2"))
    # SW-SUB-UNADM-2 -> PCs
    commands.append(('lwAddLink("SW-SUB-UNADM-2", "FastEthernet0/2", "PC-SUB-A1", "FastEthernet0", "straight");', "Enlace SW-SUB-UNADM-2 -> PC-SUB-A1"))
    commands.append(('lwAddLink("SW-SUB-UNADM-2", "FastEthernet0/3", "PC-SUB-A2", "FastEthernet0", "straight");', "Enlace SW-SUB-UNADM-2 -> PC-SUB-A2"))
    
    # SW-SUB -> SW-SUB-ADM-3 [cross]
    commands.append(('lwAddLink("SW-SUB", "FastEthernet0/12", "SW-SUB-ADM-3", "FastEthernet0/1", "cross");', "Enlace SW-SUB -> SW-SUB-ADM-3"))
    # SW-SUB-ADM-3 -> PCs & Printer
    commands.append(('lwAddLink("SW-SUB-ADM-3", "FastEthernet0/2", "PC-SUB-B1", "FastEthernet0", "straight");', "Enlace SW-SUB-ADM-3 -> PC-SUB-B1"))
    commands.append(('lwAddLink("SW-SUB-ADM-3", "FastEthernet0/3", "PC-SUB-B2", "FastEthernet0", "straight");', "Enlace SW-SUB-ADM-3 -> PC-SUB-B2"))
    commands.append(('lwAddLink("SW-SUB-ADM-3", "FastEthernet0/4", "PRN-SUB", "FastEthernet0", "straight");', "Enlace SW-SUB-ADM-3 -> Impresora"))
    
    # SW-SUB -> SW-DIR-ADM [cross]
    commands.append(('lwAddLink("SW-SUB", "FastEthernet0/13", "SW-DIR-ADM", "FastEthernet0/1", "cross");', "Enlace SW-SUB -> SW-DIR-ADM"))
    
    # SW-DIR-ADM -> SW-DIR-UNADM [cross]
    commands.append(('lwAddLink("SW-DIR-ADM", "FastEthernet0/2", "SW-DIR-UNADM", "FastEthernet0/1", "cross");', "Enlace SW-DIR-ADM -> SW-DIR-UNADM"))
    
    # SW-DIR-UNADM -> Router-WiFi-DIR (Internet WAN) [straight]
    commands.append(('lwAddLink("SW-DIR-UNADM", "FastEthernet0/2", "Router-WiFi-DIR", "Internet", "straight");', "Enlace SW-DIR-UNADM -> Router-WiFi-DIR"))
    
    # SW-DIR-UNADM -> 8 computadoras de Dirección
    for i in range(1, 9):
        commands.append((f'lwAddLink("SW-DIR-UNADM", "FastEthernet0/{i+2}", "PC-DIR-{i}", "FastEthernet0", "straight");', f"Enlace SW-DIR-UNADM -> PC-DIR-{i}"))

    # --- Configuración Inalámbrica ---
    # CAM-2 se conecta por WiFi al Router-WiFi-ISP (red SSID por defecto: Default)
    commands.append(('configureWireless("CAM-2", false, "Default", 0, 0, "", 1, "Wireless0");', "Asociar WiFi de CAM-2 a Router-WiFi-ISP"))

    # --- Configuración de IPs ---
    # 1. Digicable (ISP Activo)
    commands.append(('configurePcIp("Digicable", false, "200.100.50.1", "255.255.255.252", "0.0.0.0", "0.0.0.0");', "Configurar IP Estática en Digicable"))
    
    # 2. CANTV (ISP Desconectado)
    commands.append(('configurePcIp("CANTV", false, "200.100.60.1", "255.255.255.252", "0.0.0.0", "0.0.0.0");', "Configurar IP Estática en CANTV"))
    
    # 3. Router-WiFi-ISP WAN IP estática
    isp_router_js = (
        'try {\n'
        '  var d = ipc.network().getDevice("Router-WiFi-ISP");\n'
        '  var p = d.getPort("Internet");\n'
        '  if (p) {\n'
        '    try { p.setDhcpEnabled(false); } catch(e){}\n'
        '    p.setIpSubnetMask("200.100.50.2", "255.255.255.252");\n'
        '    if (typeof p.setDefaultGateway === "function") { p.setDefaultGateway("200.100.50.1"); }\n'
        '    if (typeof p.setDnsServerIp === "function") { p.setDnsServerIp("8.8.8.8"); }\n'
        '  }\n'
        '} catch(e){}\n'
    )
    commands.append((isp_router_js, "Configurar WAN estática en Router-WiFi-ISP"))
    
    # 4. PC-Firewall (Enrutamiento, DHCP y NAT con WAN vía DHCP)
    firewall_cmds = (
        "enable\n"
        "configure terminal\n"
        "interface FastEthernet0/0\n"
        " ip address dhcp\n"
        " ip nat outside\n"
        " no shutdown\n"
        " exit\n"
        "interface FastEthernet1/0\n"
        " ip address 10.10.9.3 255.255.255.0\n"
        " ip nat inside\n"
        " no shutdown\n"
        " exit\n"
        "ip nat inside source list 1 interface FastEthernet0/0 overload\n"
        "access-list 1 permit 10.10.9.0 0.0.0.255\n"
        "ip route 0.0.0.0 0.0.0.0 192.168.0.1\n"
        "ip dhcp pool LOCAL_POOL\n"
        " network 10.10.9.0 255.255.255.0\n"
        " default-router 10.10.9.3\n"
        " dns-server 10.10.9.1\n"
        " exit\n"
        "ip dhcp excluded-address 10.10.9.1 10.10.9.99\n"
        "end\n"
        "write memory\n"
    )
    commands.append((f'configureIosDevice("PC-Firewall", {json.dumps(firewall_cmds)});', "Configurar PC-Firewall (WAN DHCP, LAN 10.10.9.3, NAT y DHCP LOCAL)"))
    
    # 5. MainServer (Servidor Principal)
    main_server_js = (
        'configurePcIp("MainServer", false, "10.10.9.1", "255.255.255.0", "10.10.9.3", "10.10.9.1");\n'
    )
    commands.append((main_server_js, "Configurar IP estática en MainServer (10.10.9.1)"))
    
    # 6. Activar DHCP en todos los equipos e interfaces internas
    commands.append(('configurePcIp("CAM-2", true);', "Activar DHCP en CAM-2"))
    commands.append(('configurePcIp("CAM-1", true);', "Activar DHCP en CAM-1"))
    
    # PCs de Subdirección
    for i in range(1, 9):
        commands.append((f'configurePcIp("PC-SUB-{i}", true);', f"Activar DHCP en PC-SUB-{i}"))
    commands.append(('configurePcIp("PC-SUB-A1", true);', "Activar DHCP en PC-SUB-A1"))
    commands.append(('configurePcIp("PC-SUB-A2", true);', "Activar DHCP en PC-SUB-A2"))
    commands.append(('configurePcIp("PC-SUB-B1", true);', "Activar DHCP en PC-SUB-B1"))
    commands.append(('configurePcIp("PC-SUB-B2", true);', "Activar DHCP en PC-SUB-B2"))
    commands.append(('configurePcIp("PRN-SUB", true);', "Activar DHCP en PRN-SUB"))
    
    # PCs de Dirección
    for i in range(1, 9):
        commands.append((f'configurePcIp("PC-DIR-{i}", true);', f"Activar DHCP en PC-DIR-{i}"))
        
    print(f"Encolando {len(commands)} comandos...")
    for idx, (cmd, desc) in enumerate(commands, 1):
        print(f"[{idx}/{len(commands)}] {desc}...")
        send_and_wait(cmd)
        
    print("¡Despliegue de red actual corregido completado!")

if __name__ == "__main__":
    run_deployment()
