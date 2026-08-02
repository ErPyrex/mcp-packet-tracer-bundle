import urllib.request
import json
import time

BRIDGE_URL = "http://127.0.0.1:54321"

def send_and_wait_res(js_code, timeout=5.0):
    # Vaciar resultados anteriores
    while True:
        try:
            req = urllib.request.Request(f"{BRIDGE_URL}/result", method="GET")
            with urllib.request.urlopen(req, timeout=0.1) as r:
                if r.status == 204:
                    break
        except:
            break
            
    # Empaquetar comando con reportResult y capturador de excepciones
    wrapped = (
        "function reportResult(d){"
        "var s=String(d).replace(/\\\\/g,'\\\\\\\\').replace(/'/g,\"\\\\'\").replace(/\\n/g,'\\\\n');"
        "window.webview.evaluateJavaScriptAsync(\"var x=new XMLHttpRequest();x.open('POST','http://127.0.0.1:54321/result',true);x.setRequestHeader('Content-Type','text/plain');x.send('\"+s+\"');\");"
        "};"
        f"try {{ {js_code} }} catch(__e) {{ reportResult('JS_ERROR:' + __e); }}"
    )
    
    try:
        req = urllib.request.Request(
            f"{BRIDGE_URL}/queue",
            data=wrapped.encode("utf-8"),
            headers={"Content-Type": "text/plain; charset=utf-8"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=2) as r:
            pass
    except Exception as e:
        print(f"Error de red al encolar comando: {e}")
        return None
        
    # Esperar el resultado
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            req_res = urllib.request.Request(f"{BRIDGE_URL}/result", method="GET")
            with urllib.request.urlopen(req_res, timeout=1.0) as r:
                if r.status == 200:
                    return r.read().decode("utf-8")
        except:
            pass
        time.sleep(0.2)
    return None

def wipe_canvas():
    print("Iniciando limpieza del lienzo dispositivo por dispositivo...")
    js_get_names = (
        'var net=ipc.network(); var n=net.getDeviceCount(); var names=[];'
        'for(var i=0; i<n; i++){ var d=net.getDeviceAt(i); if(d) names.push(d.getName()); }'
        'reportResult(names.join(","));'
    )
    res = send_and_wait_res(js_get_names)
    if res is None:
        print("Error: No se pudo obtener la lista de dispositivos (timeout).")
        return False
    if res.startswith("JS_ERROR"):
        print(f"Error de JS al obtener nombres: {res}")
        return False
        
    names = [n.strip() for n in res.split(",") if n.strip()]
    print(f"Dispositivos encontrados para eliminar: {len(names)} -> {names}")
    
    deleted = 0
    for name in names:
        js_del = (
            f'var lw=ipc.appWindow().getActiveWorkspace().getLogicalWorkspace();'
            f'var success=lw.removeDevice("{name}");'
            f'reportResult(success);'
        )
        del_res = send_and_wait_res(js_del, timeout=3.0)
        print(f"Eliminando {name}: {del_res}")
        deleted += 1
        
    print(f"Limpieza completada. {deleted} dispositivos procesados.")
    return True

if __name__ == "__main__":
    if wipe_canvas():
        print("Lienzo limpio con exito. Esperando 2 segundos...")
        time.sleep(2)
    else:
        print("Fallo o timeout limpiando lienzo. Continuando de todas formas...")
        
    print("Iniciando despliegue de la red Santiago...")
    import create_santiago_network
    create_santiago_network.run_deployment()
