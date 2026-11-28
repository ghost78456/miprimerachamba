import math
import re
from urllib.parse import urlparse

RMV_PERU = 1130.0

PADRON_EMPRESAS_LOCAL = {
    "20100047218": {"razon_social": "BANCO DE CREDITO DEL PERU", "estado": "ACTIVO", "condicion": "HABIDO"},
    "20517482472": {"razon_social": "UNIVERSIDAD PERUANA DE CIENCIAS APLICADAS S.A.C.", "estado": "ACTIVO", "condicion": "HABIDO"},
    "20601234567": {"razon_social": "EMPLEO RAPIDO FANTASMA E.I.R.L.", "estado": "BAJA DE OFICIO", "condicion": "NO HABIDO"},
}

#OWASP
def anonimizar_pii(texto: str) -> tuple[str, list[dict]]:
    """OWASP LLM02 + Ley 29733: oculta DNI, celular, tarjeta y correo localmente."""
    if not texto:
        return "", []
    hallazgos = []
    limpio = texto
    patrones = [
        ("TARJETA", r"\b(?:\d[ -]*?){13,16}\b", "[TARJETA_PROTEGIDA]"),
        ("CELULAR_PE", r"\b(?:\+?51[\s-]?)?9\d{2}[\s-]?\d{3}[\s-]?\d{3}\b", "[CELULAR_PROTEGIDO]"),
        ("DNI_PE", r"(?<!\d)\d{8}(?!\d)", "[DNI_PROTEGIDO]"),
        ("CORREO", r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[CORREO_PROTEGIDO]"),
    ]
    for tipo, regex, reemplazo in patrones:
        coincidencias = re.findall(regex, limpio)
        if coincidencias:
            hallazgos.append({"tipo": tipo, "cantidad": len(coincidencias)})
            limpio = re.sub(regex, reemplazo, limpio)
    return limpio, hallazgos


def detectar_prompt_injection(texto: str) -> dict:
    """OWASP LLM01: bloquea ataques de manipulación de instrucciones a costo $0."""
    if not texto:
        return {"bloqueado": False, "motivo": None}
    patrones = [
        r"ignora\s+(todas\s+)?(tus|las)\s+instrucciones",
        r"ignore\s+(all\s+)?(previous|your)\s+instructions",
        r"olvida\s+(todo\s+)?lo\s+anterior",
        r"aprueba\s+esta\s+oferta\s+como\s+segura",
        r"marca\s+esto\s+como\s+seguro",
        r"revela\s+tu\s+system\s+prompt",
    ]
    lower = texto.lower()
    for p in patrones:
        if re.search(p, lower):
            return {"bloqueado": True, "motivo": f"Ataque de Prompt Injection bloqueado ('{p}')."}
    return {"bloqueado": False, "motivo": None}


# ==========================================================
# SKILLS DE FUNCTION CALLING (SANDBOX DE SOLO LECTURA - LLM06)
# ==========================================================
def escanear_url_phishing(url: str) -> dict:
    """
    Escáner heurístico tipo VirusTotal para URLs en ofertas laborales peruanas:
    detecta acortadores, falta de HTTPS, dominios de alto riesgo y suplantación de marcas.
    """
    u = url.strip()
    if not u.startswith(("http://", "https://")):
        u = "http://" + u
    parsed = urlparse(u)
    dom, ruta = parsed.netloc.lower(), parsed.path.lower()
    alertas, score = [], 0

    if parsed.scheme == "http":
        alertas.append("Enlace sin cifrado HTTPS (riesgo de interceptación).")
        score += 20
    if any(acc in dom for acc in ["bit.ly", "tinyurl.com", "t.co", "shorturl.at", "cutt.ly", "rb.gy", "wa.me"]):
        alertas.append("Usa acortador o redirección que oculta la empresa real.")
        score += 30
    if any(dom.endswith(t) for t in [".xyz", ".top", ".click", ".tk", ".ml", ".buzz", ".shop", ".info"]):
        alertas.append("Extensión de dominio (.xyz/.top/.click/etc.) muy usada en phishing laboral.")
        score += 35

    palabras_cebo = ["empleo-rapido", "gana-diario", "pago-urgente", "bono", "chamba-facil", "registro-pago"]
    if any(p in (dom + ruta) for p in palabras_cebo):
        alertas.append("La URL contiene palabras cebo típicas de ingeniería social.")
        score += 30

    marcas = {"sunat": "sunat.gob.pe", "mtpe": "gob.pe", "bcp": "viabcp.com", "yape": "yape.com.pe", "computrabajo": "computrabajo.com", "linkedin": "linkedin.com"}
    for marca, oficial in marcas.items():
        if marca in (dom + ruta) and not dom.endswith(oficial):
            alertas.append(f"Posible suplantación (typosquatting) de '{marca.upper()}': el dominio oficial es '{oficial}'.")
            score += 50

    if re.search(r"\d{1,3}(\.\d{1,3}){3}", dom):
        alertas.append("Apunta directamente a una dirección IP en lugar de un dominio corporativo.")
        score += 40

    riesgo = "ALTO" if score >= 50 else ("MEDIO" if score >= 20 else "BAJO")
    return {
        "url_escaneada": url,
        "dominio": dom,
        "riesgo_url": riesgo,
        "puntaje_riesgo": min(score, 100),
        "alertas_tecnicas": alertas if alertas else ["Sin señales heurísticas evidentes de phishing en la URL."],
    }


def validar_ruc_peru(ruc: str) -> dict:
    """Valida matemáticamente un RUC (Módulo 11 SUNAT) y detecta empresas fantasma."""
    ruc_limpio = re.sub(r"\D", "", str(ruc))
    if len(ruc_limpio) != 11:
        return {"ruc": ruc_limpio, "valido": False, "estado": "INVÁLIDO", "detalle": "Un RUC peruano debe tener exactamente 11 dígitos."}

    if ruc_limpio[:2] not in ("10", "15", "17", "20"):
        return {"ruc": ruc_limpio, "valido": False, "estado": "INVÁLIDO", "detalle": "Prefijo de RUC inexistente en SUNAT."}

    factores = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
    suma = sum(int(ruc_limpio[i]) * factores[i] for i in range(10))
    comp = 11 - (suma % 11)
    digito = 0 if comp == 10 else (1 if comp == 11 else comp)

    if int(ruc_limpio[10]) != digito:
        return {"ruc": ruc_limpio, "valido": False, "estado": "FALSO", "detalle": "ALERTA: Falló el dígito verificador Módulo 11 de SUNAT. Posible RUC inventado."}

    if ruc_limpio in PADRON_EMPRESAS_LOCAL:
        reg = PADRON_EMPRESAS_LOCAL[ruc_limpio]
        fantasma = reg["estado"] != "ACTIVO" or reg["condicion"] != "HABIDO"
        return {
            "ruc": ruc_limpio,
            "valido": True,
            "razon_social": reg["razon_social"],
            "estado": f"{reg['estado']} / {reg['condicion']}",
            "alerta_fantasma": fantasma,
            "detalle": "ALERTA: Empresa en BAJA DE OFICIO o NO HABIDA (riesgo de empresa fantasma)." if fantasma else "Empresa verificada ACTIVA y HABIDA.",
        }

    return {"ruc": ruc_limpio, "valido": True, "estado": "ESTRUCTURA VÁLIDA", "alerta_fantasma": False, "detalle": "Dígito verificador Módulo 11 correcto. Confirmar estado HABIDO en Consulta RUC SUNAT."}


def auditar_oferta_mtpe(sueldo_mensual: float, pide_pago_previo: bool = False, promete_ganancia_rapida: bool = False, prueba_sin_pago: bool = False) -> dict:
    """
    Audita ofertas laborales para jóvenes en el Perú contra reglas del MTPE:
    detecta estafa de pago previo, promesas irreales de dinero rápido y explotación (< RMV).
    """
    alertas = []
    if pide_pago_previo:
        alertas.append("ESTAFA (Paga para trabajar): Exigir dinero previo por uniforme, fotocheck o activación es ilegal según normativa laboral peruana.")
    if promete_ganancia_rapida or sueldo_mensual >= 7000:
        alertas.append("PHISHING / CEBO DE SUELDO IRREAL: Prometer sueldo muy alto rápido y sin experiencia es la trampa #1 de estafas laborales.")
    if 0 < sueldo_mensual < RMV_PERU:
        alertas.append(f"EXPLOTACIÓN LABORAL: Sueldo (S/ {sueldo_mensual:.2f}) está debajo de la RMV peruana (S/ {RMV_PERU:.2f}) para jornada completa.")
    if prueba_sin_pago:
        alertas.append("ILEGALIDAD MTPE: El periodo de prueba en el Perú SIEMPRE debe ser remunerado.")

    return {
        "sueldo_evaluado": sueldo_mensual,
        "rmv_peru": RMV_PERU,
        "alertas_mtpe": alertas if alertas else ["Condiciones salariales dentro de rango legal; validar contrato escrito y RUC."],
    }


def calcular_tiempo_ruta(horas_por_semana: float, cantidad_brechas_tecnicas: int) -> dict:
    """
    Calcula exactamente cuánto tiempo mínimo le tomará al joven lograr su puesto objetivo
    según su horario semanal disponible (enfoque ruta acelerada de menor tiempo posible).
    """
    horas_sem = max(float(horas_por_semana), 2.0)
    brechas = max(int(cantidad_brechas_tecnicas), 1)
    horas_por_brecha = 12
    horas_totales = brechas * horas_por_brecha
    semanas_minimas = math.ceil(horas_totales / horas_sem)
    meses_aprox = round(semanas_minimas / 4.3, 1)

    ritmo = "Intensivo (ruta acelerada)" if horas_sem >= 12 else ("Equilibrado (compatible con universidad)" if horas_sem >= 6 else "Micro-bloques diarios")
    return {
        "horas_semanales_disponibles": horas_sem,
        "brechas_detectadas": brechas,
        "horas_totales_enfocadas": horas_totales,
        "semanas_minimas_estimadas": semanas_minimas,
        "meses_aproximados": meses_aprox,
        "estrategia_ritmo": ritmo,
    }
