"""
Simulador de topología y herramientas de red compartidas para el Caso 1.
Permite evaluar LangGraph, CrewAI y AutoGen bajo exactamente las mismas condiciones.
"""

# Estado simulado de la infraestructura de red
SIMULATED_NETWORK = {
    "R1": {
        "interfaces": {
            "GigabitEthernet0/0": {"status": "up", "protocol": "up", "ip": "192.168.1.1/24", "errors": 0},
            "GigabitEthernet0/1": {"status": "administratively down", "protocol": "down", "ip": "10.20.30.1/24", "errors": 0},
        },
        "routes": [
            "C 192.168.1.0/24 is directly connected, GigabitEthernet0/0",
            "S* 0.0.0.0/0 [1/0] via 192.168.1.254",
        ],
    }
}


def ping_host(ip_address: str) -> str:
    """Realiza una prueba de conectividad ICMP (ping) a una dirección IP."""
    if ip_address.startswith("10.20.30."):
        return f"PING {ip_address}: 5 packets transmitted, 0 received, 100% packet loss."
    if ip_address == "192.168.1.1":
        return f"PING {ip_address}: 5 packets transmitted, 5 received, 0% packet loss, avg rtt = 1.2 ms."
    return f"PING {ip_address}: Destination host unreachable."


def check_interface(router: str, interface: str) -> str:
    """Consulta el estado físico y de protocolo de una interfaz en un router."""
    device = SIMULATED_NETWORK.get(router)
    if not device:
        return f"Error: El dispositivo '{router}' no existe en el inventario."
    
    iface_data = device["interfaces"].get(interface)
    if not iface_data:
        return f"Error: La interfaz '{interface}' no existe en {router}."
    
    return (
        f"Router: {router} | Interfaz: {interface} | "
        f"Estado: {iface_data['status']}/{iface_data['protocol']} | "
        f"IP: {iface_data['ip']} | Errores: {iface_data['errors']}"
    )


def get_routing_table(router: str) -> str:
    """Obtiene la tabla de enrutamiento activa de un router."""
    device = SIMULATED_NETWORK.get(router)
    if not device:
        return f"Error: El dispositivo '{router}' no existe en el inventario."
    
    routes_str = "\n".join(device["routes"])
    return f"Tabla de enrutamiento de {router}:\n{routes_str}"