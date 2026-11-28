import os
import pandas as pd

_CACHE_MTPE = {}


def _cargar_tablas(data_dir: str = "data"):
    if _CACHE_MTPE:
        return _CACHE_MTPE["at"], _CACHE_MTPE["eo"], _CACHE_MTPE["llp"]

    at_path = os.path.join(data_dir, "Dataset__Noti_AT_Mort_SAT_0.csv")
    df_at = (
        pd.read_csv(at_path, sep="|", encoding="latin-1", skiprows=2)
        if os.path.exists(at_path)
        else pd.DataFrame()
    )

    eo_path = os.path.join(data_dir, "Dataset__Noti_Enfer_Ocup_SAT_0.csv")
    df_eo = (
        pd.read_csv(eo_path, sep="|", encoding="latin-1", skiprows=2)
        if os.path.exists(eo_path)
        else pd.DataFrame()
    )

    llp_dfs = []
    if os.path.exists(data_dir):
        for fname in os.listdir(data_dir):
            if fname.startswith("LLP-REPORTE") and fname.endswith(".csv"):
                d = pd.read_csv(os.path.join(data_dir, fname), sep=";", encoding="latin-1")
                d = d[d["departamento"].notna() & d["ubigeo"].astype(str).str.strip().str.isdigit()].copy()
                llp_dfs.append(d)
    df_llp = pd.concat(llp_dfs, ignore_index=True) if llp_dfs else pd.DataFrame()

    _CACHE_MTPE["at"], _CACHE_MTPE["eo"], _CACHE_MTPE["llp"] = df_at, df_eo, df_llp
    return df_at, df_eo, df_llp


def consultar_riesgos_mtpe(rubro: str, region: str = "") -> dict:
    """
    Consulta los datasets oficiales del MTPE (2012-2024) para advertir al joven
    qué accidentes mortales y enfermedades ocupacionales predominan en un rubro y región.
    """
    df_at, df_eo, _ = _cargar_tablas()
    if df_at.empty and df_eo.empty:
        return {"error": "No se encontraron los CSV del MTPE en la carpeta data/."}

    r_sub = df_at[df_at["ACTIVIDAD_ECONÓMICA"].astype(str).str.contains(rubro, case=False, na=False)] if not df_at.empty else pd.DataFrame()
    e_sub = df_eo[df_eo["ACTIVIDAD_ECONÓMICA"].astype(str).str.contains(rubro, case=False, na=False)] if not df_eo.empty else pd.DataFrame()

    if region:
        r_reg = r_sub[r_sub["REGIÓN"].astype(str).str.contains(region, case=False, na=False)] if not r_sub.empty else pd.DataFrame()
        e_reg = e_sub[e_sub["REGIÓN"].astype(str).str.contains(region, case=False, na=False)] if not e_sub.empty else pd.DataFrame()
        if len(r_reg) > 0:
            r_sub = r_reg
        if len(e_reg) > 0:
            e_sub = e_reg

    return {
        "rubro": rubro,
        "region": region or "Nacional",
        "accidentes_mortales_2012_2024": int(len(r_sub)),
        "principales_causas_accidente": r_sub["V_DESFORMA"].value_counts().head(3).to_dict() if len(r_sub) else {},
        "enfermedades_ocupacionales_2012_2024": int(len(e_sub)),
        "principales_enfermedades": e_sub["TIPO_DE_ENFERMEDAD"].value_counts().head(3).to_dict() if len(e_sub) else {},
        "fuente": "MTPE - SAT (2012-2024), Licencia ODC-By 1.0",
    }


def consultar_empleo_joven_llamkasun(departamento: str) -> dict:
    """
    Consulta los reportes oficiales 2026 de Llamkasun Perú (MTPE) para mostrar
    empleos temporales reales y participación de jóvenes (18-29 años) por departamento.
    """
    _, _, df_llp = _cargar_tablas()
    if df_llp.empty:
        return {"error": "No se encontraron los CSV de Llamkasun Perú en la carpeta data/."}

    sub = df_llp[df_llp["departamento"].astype(str).str.contains(departamento, case=False, na=False)]
    if sub.empty:
        top = df_llp.groupby("departamento")["joven (4)"].sum().sort_values(ascending=False).head(5).to_dict()
        return {
            "departamento": departamento,
            "empleos_temporales_generados": 0,
            "top_departamentos_con_jovenes": {k: int(v) for k, v in top.items()},
            "fuente": "Programa Llamkasun Perú (Ene-Mar 2026), MTPE, Licencia ODC-By 1.0",
        }

    return {
        "departamento": departamento.upper(),
        "proyectos_activos_ene_mar_2026": int(sub["numero de AII/PI (1)"].sum()),
        "empleos_temporales_generados": int(sub["empleos temporales generados (2)"].sum()),
        "jovenes_18_29_participantes": int(sub["joven (4)"].sum()),
        "distritos_ejemplo": list(sub["distrito"].dropna().unique()[:5]),
        "fuente": "Programa Llamkasun Perú (Ene-Mar 2026), MTPE, Licencia ODC-By 1.0",
    }
