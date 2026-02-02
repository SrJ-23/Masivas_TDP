import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
from datetime import datetime, timezone, timedelta, time as dt_time
import time

# ===========================
# 1. CONFIGURACIÓN Y CONSTANTES
# ===========================

st.set_page_config(
    page_title="Sistema de Registro de Masivas",
    page_icon="📡",
    layout="wide"
)

# --- FUNCIONES DE FECHA/HORA PERÚ ---
def obtener_hora_peru():
    tz_peru = timezone(timedelta(hours=-5))
    return datetime.now(tz_peru)

def calcular_diferencia_horas(fecha_fin, fecha_inicio):
    try:
        if not fecha_fin or not fecha_inicio:
            return ""
        diff = fecha_fin - fecha_inicio
        horas_totales = diff.total_seconds() / 3600
        return round(horas_totales, 2)
    except:
        return ""

# --- LISTAS PREDEFINIDAS ---
REGIONES = ["Centro", "Lima", "Norte", "Sur"]
DEPARTAMENTOS = [
    "Amazonas", "Ancash", "Apurimac", "Arequipa", "Ayacucho", "Cajamarca", "Callao", 
    "Cusco", "Huancavelica", "Huanuco", "Ica", "Junin", "La Libertad", "Lambayeque", 
    "Lima", "Loreto", "Madre de Dios", "Moquegua", "Pasco", "Piura", "Puno", 
    "San Martin", "Tacna", "Tumbes", "Ucayali"
]
EMPRESAS = ["TDP", "PANGEA"]
TIPOS_MASIVA = ["CABECERA", "CORE IP", "FIBRA", "MINICABECERA", "OLT", "PLANTA EXTERNA", "PLANTA INTERNA", "RED TRANSPORTE", "TRABAJOS PROGRAMADOS"]
DIAGNOSTICOS = ["CORTE FIBRA", "RETARDO/LENTITUD", "SIN SERVICIO", "TTPP"]
SERVICIOS_AFECTADOS = ["DATOS", "DATOS Y VOZ", "DATOS-TV", "IPTV", "TODOS", "TV", "VOZ"]
ESTADOS = ["PENDIENTE", "CERRADO"]
DESTINATARIO_EMAIL = "andres.ccoyllo@integratel.com.pe"
HOJA_CALCULO = "Registro_masivas"

# --- LISTA DE OLTs/CMTS ---
OLTS_CMTS = [
    "Otro (escribir manualmente)",
    "OLT_MA5800_LA_MOLINA_22_F1",
    "OLT_MA5800_TARAPOTO_46",
    "OLT_MA5800_VITARTE_44",
    "P_OLT_7360_AREQUIPA_3",
    "P_OLT_7360_BUENOS_AIRES_1",
    "P_OLT_7360_CHICLAYO_3",
    "P_OLT_7360_CHIMBOTE_1",
    "P_OLT_7360_CUSCO_1",
    "P_OLT_7360_EL_RETABLO_8",
    "P_OLT_7360_GARCIA_CALDERON_1",
    "P_OLT_7360_LARAPA_3",
    "P_OLT_7360_LOS_OLIVOS_8",
    "P_OLT_7360_PIURA_1",
    "P_OLT_7360_PIURA_3",
    "P_OLT_7360_SANTA_ROSA_8",
    "P_OLT_7360_TIABAYA_1",
    "P_OLT_7360_TRUJILLO_4",
    "P_OLT_7360_TRUJILLO_5",
    "P_OLT_7360_VENTANILLA_1",
    "P_OLT_C600_AREQUIPA_1",
    "P_OLT_C600_EL_RETABLO_1",
    "P_OLT_C600_EL_RETABLO_2",
    "P_OLT_C600_EL_RETABLO_4",
    "P_OLT_C600_HIGUERETA_2",
    "P_OLT_C600_SAN_JOSE_2",
    "P_OLT_C600_SAN_JOSE_3",
    "P_OLT_C600_SANTA_ROSA_2",
    "P_OLT_C600_WASHINGTON_2",
    "P_OLT_7360_CUSCO_4",
    "P_OLT_7360_SANTA_ROSA_6",
    "P_OLT_7360_15_ENERO_2",
    "P_OLT_7360_CARABAYLLO_1",
    "P_OLT_7360_CHICLAYO_2",
    "P_OLT_7360_CHIMBOTE_2",
    "P_OLT_7360_CUSCO_3",
    "P_OLT_7360_EL_RETABLO_7",
    "P_OLT_7360_HUANCAYO_2",
    "P_OLT_7360_HUANCAYO_3",
    "P_OLT_7360_HUANCAYO_4",
    "P_OLT_7360_HUANCAYO_5",
    "P_OLT_7360_HUANCAYO_6",
    "P_OLT_7360_LA_ESPERANZA_3",
    "P_OLT_7360_LEONARDO_ORTIZ_2",
    "P_OLT_7360_LOS_FICUS_1",
    "P_OLT_7360_LOS_OLIVOS_10",
    "P_OLT_7360_LOS_OLIVOS_7",
    "P_OLT_7360_MARISCAL_CACERES_1",
    "P_OLT_7360_MI_TRABAJO_2",
    "P_OLT_7360_PACHACUTEC_1",
    "P_OLT_7360_PIURA_2",
    "P_OLT_7360_PIURA_4",
    "P_OLT_7360_PIURA_5",
    "P_OLT_7360_PIURA_6",
    "P_OLT_7360_PUENTE_PIEDRA_2",
    "P_OLT_7360_RIMAC_1",
    "P_OLT_7360_RIMAC_2",
    "P_OLT_7360_RIMAC_3",
    "P_OLT_7360_TAHUANTINSUYO_1",
    "P_OLT_7360_TAHUANTINSUYO_2",
    "P_OLT_7360_TRUJILLO_3",
    "P_OLT_7360_ZAMACOLA_2",
    "P_OLT_C600_BARRANCO_1",
    "P_OLT_C600_CALLAO_1",
    "P_OLT_C600_CALLAO_2",
    "P_OLT_C600_CALLAO_3",
    "P_OLT_C600_CALLAO_4",
    "P_OLT_C600_CANTO_GRANDE_1",
    "P_OLT_C600_CANTO_GRANDE_2",
    "P_OLT_C600_CEDROS_DE_VILLA_1",
    "P_OLT_C600_EL_RETABLO_3",
    "P_OLT_C600_HIGUERETA_1",
    "P_OLT_C600_HIGUERETA_4",
    "P_OLT_C600_ICA_1",
    "P_OLT_C600_JOSE_GALVEZ_1",
    "P_OLT_C600_LA_ESPERANZA_1",
    "P_OLT_C600_LA_ESPERANZA_2",
    "P_OLT_C600_LA_VICTORIA_1",
    "P_OLT_C600_LA_VICTORIA_2",
    "P_OLT_C600_LA_VICTORIA_3",
    "P_OLT_C600_LA_VICTORIA_4",
    "P_OLT_C600_LARAPA_1",
    "P_OLT_C600_LARAPA_2",
    "P_OLT_C600_LAS_FLORES_1",
    "P_OLT_C600_LOS_OLIVOS_2",
    "P_OLT_C600_PRIMERO_DE_MAYO_2",
    "P_OLT_C600_SAN_BORJA_1",
    "P_OLT_C600_SAN_ISIDRO_1",
    "P_OLT_C600_SAN_ISIDRO_2",
    "P_OLT_C600_SAN_ISIDRO_3",
    "P_OLT_C600_SAN_JUAN_1",
    "P_OLT_C600_SAN_JUAN_4",
    "P_OLT_C600_SANTA_CLARA_1",
    "P_OLT_C600_VILLA_EL_SALVADOR_2",
    "P_OLT_C600_VITARTE_2",
    "P_OLT_C600_WASHINGTON_1",
    "P_OLT_C600_WASHINGTON_4",
    "OLT_C300_ANDAHUAYLAS_10",
    "OLT_C300_AYACUCHO_44_F1",
    "OLT_C300_AYACUCHO_44_F2",
    "OLT_C300_AZANGARO_6",
    "OLT_C300_BAGUA_CHICA_9",
    "OLT_C300_BAGUA_GRANDE_5",
    "OLT_C300_CAJABAMBA_5",
    "OLT_C300_CAMANA_13",
    "OLT_C300_CASMA_5",
    "OLT_C300_CERRO_DE_PASCO_10",
    "OLT_C300_CHACHAPOYAS_6",
    "OLT_C300_CHANCAY_10",
    "OLT_C300_CHEPEN_14",
    "OLT_C300_DESAGUADERO_4",
    "OLT_C300_GUADALUPE_5",
    "OLT_C300_HUAMACHUCO_07",
    "OLT_C300_HUANTA_8",
    "OLT_C300_HUARMEY_10",
    "OLT_C300_JULI_4",
    "OLT_C300_JULIACA_54_F1",
    "OLT_C300_JULIACA_54_F2",
    "OLT_C300_LA_MERCED_6",
    "OLT_C300_MAZAMARI_2",
    "OLT_C300_MOQUEGUA_15",
    "OLT_C300_MOYOBAMBA_14",
    "OLT_C300_NAZCA_12",
    "OLT_C300_OLMOS_5",
    "OLT_C300_PACASMAYO_15",
    "OLT_C300_PISCO_24",
    "OLT_C300_PUERTO_MALDONADO_22",
    "OLT_C300_SATIPO_7",
    "OLT_C300_TAMBO_GRANDE_5",
    "OLT_C300_TARAPOTO_46",
    "OLT_C300_TARMA_12",
    "OLT_C300_TOCACHE_2",
    "OLT_C300_VIRU_6",
    "OLT_C300_YURIMAGUAS_8",
    "OLT_C600_AYACUCHO_46",
    "OLT_C600_BARRANCO_25_F1",
    "OLT_C600_CHICLAYO_81",
    "OLT_C600_CHORRILLOS_35_F1",
    "OLT_C600_MAGDALENA_52",
    "OLT_C600_MAGDALENA_52_F1",
    "OLT_C600_PANDO-2",
    "OLT_C600_SAN_JOSE_56",
    "OLT_C600_WASHINGTON_60",
    "OLT_C610_ACOBAMBA_2",
    "OLT_C610_ACOMAYO_1",
    "OLT_C610_ANTABAMBA_2",
    "OLT_C610_APLAO_1",
    "OLT_C610_AYABACA_3",
    "OLT_C610_BELLAVISTA_1",
    "OLT_C610_CABANA_2",
    "OLT_C610_CAJATAMBO_1",
    "OLT_C610_CANDARAVE_1",
    "OLT_C610_CANGALLO_2",
    "OLT_C610_CANTA_1",
    "OLT_C610_CARAZ_6",
    "OLT_C610_CARHUAZ_1",
    "OLT_C610_CASCAS_1",
    "OLT_C610_CASTROVIRREYNA_2",
    "OLT_C610_CHALHUANCA_2",
    "OLT_C610_CHAVINILLO_1",
    "OLT_C610_CORACORA_2",
    "OLT_C610_FERRENAFE_1",
    "OLT_C610_HUANCA_SANCOS_2",
    "OLT_C610_HUANCABAMBA_4",
    "OLT_C610_HUANCAPI_2",
    "OLT_C610_HUARI_4",
    "OLT_C610_HUAYTARA_2",
    "OLT_C610_INAPARI_1",
    "OLT_C610_IZCUCHACA_4",
    "OLT_C610_JESUS_HUANUCO_1",
    "OLT_C610_JUANJUI_1",
    "OLT_C610_JULCAN_1",
    "OLT_C610_LA_UNION_HUANUCO_2",
    "OLT_C610_LAMAS_1",
    "OLT_C610_LIRCAY_6",
    "OLT_C610_LLATA_2",
    "OLT_C610_OTUZCO_1",
    "OLT_C610_PANAO_1",
    "OLT_C610_PAUSA_2",
    "OLT_C610_POMABAMBA_3",
    "OLT_C610_PUERTO_INCA_2",
    "OLT_C610_PUTINA_2",
    "OLT_C610_QUEROBAMBA_2",
    "OLT_C610_SAN_IGNACIO_6",
    "OLT_C610_SAN_MARCOS_CAJ_1",
    "OLT_C610_SAN_MIGUEL_AYA_1",
    "OLT_C610_SAN_MIGUEL_CAJ_2",
    "OLT_C610_SAN_PABLO_4",
    "OLT_C610_SANDIA_2",
    "OLT_C610_SANTIAGO_DE_CHUCO_1",
    "OLT_C610_SANTO_TOMAS_1",
    "OLT_C610_SAPOSOA_1",
    "OLT_C610_SIHUAS_4",
    "OLT_C610_TAMBOBAMBA_2",
    "OLT_C610_VILCAS_HUAMAN_2",
    "OLT_C610_YANAHUANCA_2",
    "OLT_C610_YAUYOS_1",
    "OLT_MA5600T_CAJAMARCA_62",
    "OLT_MA5600T_CAJAMARCA_62_F2",
    "OLT_MA5600T_CHINCHAALTA_40",
    "OLT_MA5600T_PUCALLPA_52",
    "OLT_MA5600T_PUNO_43",
    "OLT_MA5800_ABANCAY_25",
    "OLT_MA5800_AREQUIPA_44",
    "OLT_MA5800_AYAVIRI_7",
    "OLT_MA5800_BAMBAMARCA_4",
    "OLT_MA5800_BANOS_DEL_INCA_5",
    "OLT_MA5800_BARRANCA_16",
    "OLT_MA5800_BARRANCO_24",
    "OLT_MA5800_BARRANCO_26",
    "OLT_MA5800_CAJAMARCA_62_F2",
    "OLT_MA5800_CALLAO_52",
    "OLT_MA5800_CANETE_10",
    "OLT_MA5800_CASA_GRANDE_7",
    "OLT_MA5800_CHINCHA_ALTA_42",
    "OLT_MA5800_CHORRILLOS_SG_34_F1",
    "OLT_MA5800_CHOTA_6",
    "OLT_MA5800_CHULUCANAS_8",
    "OLT_MA5800_CONO_SUR_14",
    "OLT_MA5800_CUSCO_66",
    "OLT_MA5800_CUTERVO_8",
    "OLT_MA5800_EL_RETABLO_21",
    "OLT_MA5800_HIGUERETA_39",
    "OLT_MA5800_HIGUERETA_41_F1",
    "OLT_MA5800_HIGUERETA_41_F2",
    "OLT_MA5800_HIGUERETA_CQ_40_F1",
    "OLT_MA5800_HIGUERETA_CQ_40_F2",
    "OLT_MA5800_HUACHO_45",
    "OLT_MA5800_HUACHO_46",
    "OLT_MA5800_HUANUCO_50",
    "OLT_MA5800_HUARAL_30",
    "OLT_MA5800_HUARAZ_40",
    "OLT_MA5800_HUARAZ_40_F2",
    "OLT_MA5800_HUAURA_9",
    "OLT_MA5800_ILAVE_4",
    "OLT_MA5800_ILO_18",
    "OLT_MA5800_IMPERIAL_8",
    "OLT_MA5800_JAEN_17",
    "OLT_MA5800_LA_MOLINA_21",
    "OLT_MA5800_LAS_CASUARINAS_7",
    "OLT_MA5800_LAS_FLORES_3",
    "OLT_MA5800_LAS_GARDENIAS_13",
    "OLT_MA5800_LAS_LAGUNAS_18_F1",
    "OLT_MA5800_LINCE_31",
    "OLT_MA5800_LOS_FICUS_23",
    "OLT_MA5800_LOS_OLIVOS_47",
    "OLT_MA5800_LOS_ORGANOS_3",
    "OLT_MA5800_MACARENA_4",
    "OLT_MA5800_MAGDALENA_49",
    "OLT_MA5800_MAGDALENA_50_F1",
    "OLT_MA5800_MAGDALENA_50_F2",
    "OLT_MA5800_MAGDALENA_51",
    "OLT_MA5800_MANCORA_8",
    "OLT_MA5800_MIRAFLORES_66",
    "OLT_MA5800_MIRAFLORES_67",
    "OLT_MA5800_MIRAFLORES_68_F1",
    "OLT_MA5800_MONTERRICO_53",
    "OLT_MA5800_MONTERRICO_55_F1",
    "OLT_MA5800_MONTERRICO_LC_54_F1",
    "OLT_MA5800_NUEVA_CAJAMARCA_4",
    "OLT_MA5800_PAIJAN_5",
    "OLT_MA5800_PAITA_12",
    "OLT_MA5800_PAMPAINALAMBRICA_13",
    "OLT_MA5800_PARAMONGA_7",
    "OLT_MA5800_PATIVILCA_5",
    "OLT_MA5800_PIURA_59",
    "OLT_MA5800_PUCALLPA_52_F2",
    "OLT_MA5800_PUENTE_PIEDRA_3",
    "OLT_MA5800_PUERTO_NUEVO_CL_1_F1",
    "OLT_MA5800_PUNO_47",
    "OLT_MA5800_QUERECOTILLO_4",
    "OLT_MA5800_QUILLABAMBA_7",
    "OLT_MA5800_RIMAC_3",
    "OLT_MA5800_RIOJA_5",
    "OLT_MA5800_SAGITARIO_10",
    "OLT_MA5800_SAN_BORJA_38",
    "OLT_MA5800_SAN_BORJA_39_F1",
    "OLT_MA5800_SAN_BORJA_39_F2",
    "OLT_MA5800_SAN_BORJA_40",
    "OLT_MA5800_SAN_BORJA_41_F1",
    "OLT_MA5800_SAN_ISIDRO_44_F1",
    "OLT_MA5800_SAN_ISIDRO_44_F2",
    "OLT_MA5800_SAN_ISIDRO_46",
    "OLT_MA5800_SAN_ISIDRO_47_F1",
    "OLT_MA5800_SAN_ISIDRO_47_F2",
    "OLT_MA5800_SAN_JOSE_55",
    "OLT_MA5800_SAN_JUAN_51",
    "OLT_MA5800_SAN_MIGUEL_17",
    "OLT_MA5800_SANISIDRO_43",
    "OLT_MA5800_SANTA_CLARA_25",
    "OLT_MA5800_SANTA_PATRICIA_2",
    "OLT_MA5800_SECHURA_4",
    "OLT_MA5800_SULLANA_48",
    "OLT_MA5800_SULLANA_48_F2",
    "OLT_MA5800_TACNA_48",
    "OLT_MA5800_TALARA_23",
    "OLT_MA5800_TINGO_MARIA_12",
    "OLT_MA5800_TRUJILLO_60",
    "OLT_MA5800_TUMBES_30",
    "OLT_MA5800_URUBAMBA_6",
    "OLT_MA5800_WASHINGTON_58",
    "OLT_MA5800_WASHINGTON_59_F1",
    "OLT_MA5800_WASHINGTON_59_F2",
    "OLT_MA5800_YARINACOCHA_8",
    "OLT_MA5800_YUNGUYO_4",
    "OLT_MA5800_ZARUMILLA_9",
    "P_OLT_7360_15_ENERO_1",
    "P_OLT_7360_15_ENERO_3",
    "P_OLT_7360_15_ENERO_4",
    "P_OLT_7360_15_ENERO_5",
    "P_OLT_7360_15_ENERO_6",
    "P_OLT_7360_AREQUIPA_4",
    "P_OLT_7360_AREQUIPA_5",
    "P_OLT_7360_BUENOS_AIRES_2",
    "P_OLT_7360_CARABAYLLO_2",
    "P_OLT_7360_CARABAYLLO_3",
    "P_OLT_7360_CARABAYLLO_4",
    "P_OLT_7360_CARABAYLLO_5",
    "P_OLT_7360_CARABAYLLO_6",
    "P_OLT_7360_CHICLAYO_1",
    "P_OLT_7360_CHICLAYO_4",
    "P_OLT_7360_CHICLAYO_5",
    "P_OLT_7360_CHICLAYO_6",
    "P_OLT_7360_CHIMBOTE_3",
    "P_OLT_7360_CUSCO_2",
    "P_OLT_7360_CUSCO_5",
    "P_OLT_7360_CUSCO_6",
    "P_OLT_7360_EL_RETABLO_5",
    "P_OLT_7360_EL_RETABLO_6",
    "P_OLT_7360_GARCIA_CALDERON_2",
    "P_OLT_7360_HUANCAYO_1",
    "P_OLT_7360_HUANCHACO_1",
    "P_OLT_7360_ICA_3",
    "P_OLT_7360_ICA_4",
    "P_OLT_7360_JOSE_GALVEZ_3",
    "P_OLT_7360_LA_VICTORIA_4",
    "P_OLT_7360_LA_VICTORIA_5",
    "P_OLT_7360_LA_VICTORIA_6",
    "P_OLT_7360_LEONARDO_ORTIZ_1",
    "P_OLT_7360_LOS_FICUS_2",
    "P_OLT_7360_LOS_FICUS_3",
    "P_OLT_7360_LOS_FICUS_5",
    "P_OLT_7360_LOS_OLIVOS_5",
    "P_OLT_7360_LOS_OLIVOS_6",
    "P_OLT_7360_LOS_OLIVOS_9",
    "P_OLT_7360_MARISCAL_CACERES_2",
    "P_OLT_7360_MARISCAL_CACERES_3",
    "P_OLT_7360_MARISCAL_CACERES_4",
    "P_OLT_7360_MI_TRABAJO_1",
    "P_OLT_7360_MOCHE_1",
    "P_OLT_7360_PIMENTEL_1",
    "P_OLT_7360_PUENTE_PIEDRA_1",
    "P_OLT_7360_PUNTA_HERMOSA_1",
    "P_OLT_7360_PUNTA_NEGRA_1",
    "P_OLT_7360_RIMAC_4",
    "P_OLT_7360_SAN_BARTOLO_1",
    "P_OLT_7360_SAN_JUAN_5",
    "P_OLT_7360_SANTA_ROSA_3",
    "P_OLT_7360_SANTA_ROSA_4",
    "P_OLT_7360_SANTA_ROSA_5",
    "P_OLT_7360_SANTA_ROSA_7",
    "P_OLT_7360_UV_MIRONES_1",
    "P_OLT_7360_VILLA_EL_SALVADOR_5",
    "P_OLT_7360_ZAMACOLA_1",
    "P_OLT_7360_ZARATE_5",
    "P_OLT_C600_AREQUIPA_2",
    "P_OLT_C600_AREQUIPA_7",
    "P_OLT_C600_BARRANCO_2",
    "P_OLT_C600_CANTO_GRANDE_3",
    "P_OLT_C600_CANTO_GRANDE_4",
    "P_OLT_C600_CARABAYLLO_4",
    "P_OLT_C600_CARABAYLLO_7",
    "P_OLT_C600_CEDROS_DE_VILLA_2",
    "P_OLT_C600_CEDROS_DE_VILLA_3",
    "P_OLT_C600_CHILCA_1",
    "P_OLT_C600_CHIMBOTE_5",
    "P_OLT_C600_CHORRILLOS_1",
    "P_OLT_C600_CHORRILLOS_2",
    "P_OLT_C600_CHORRILLOS_3",
    "P_OLT_C600_EL_RETABLO_5",
    "P_OLT_C600_EL_RETABLO_6",
    "P_OLT_C600_HUANCAYO_8",
    "P_OLT_C600_ICA_2",
    "P_OLT_C600_JOSE_GALVEZ_2",
    "P_OLT_C600_LA_ESPERANZA_5",
    "P_OLT_C600_LA_VICTORIA_5",
    "P_OLT_C600_LAMBAYEQUE_1",
    "P_OLT_C600_LAS_FLORES_2",
    "P_OLT_C600_LOS_OLIVOS_1",
    "P_OLT_C600_LOS_OLIVOS_3",
    "P_OLT_C600_LOS_OLIVOS_4",
    "P_OLT_C600_MANCHAY_1",
    "P_OLT_C600_MARIATEGUI_1",
    "P_OLT_C600_MARIATEGUI_2",
    "P_OLT_C600_MARIATEGUI_3",
    "P_OLT_C600_MARISCAL_CACERES_5",
    "P_OLT_C600_PRIMERO_DE_MAYO_1",
    "P_OLT_C600_PUENTE_PIEDRA_3",
    "P_OLT_C600_PUENTE_PIEDRA_4",
    "P_OLT_C600_PUENTE_PIEDRA_5",
    "P_OLT_C600_PUENTE_PIEDRA_6",
    "P_OLT_C600_RIMAC_5",
    "P_OLT_C600_RIMAC_6",
    "P_OLT_C600_SAN_JOSE_1",
    "P_OLT_C600_SAN_JOSE_4",
    "P_OLT_C600_SAN_JUAN_2",
    "P_OLT_C600_SAN_JUAN_3",
    "P_OLT_C600_SAN_JUAN_5",
    "P_OLT_C600_SAN_MIGUEL_1",
    "P_OLT_C600_SAN_MIGUEL_2",
    "P_OLT_C600_SAN_MIGUEL_3",
    "P_OLT_C600_SAN_MIGUEL_4",
    "P_OLT_C600_SANTA_CLARA_2",
    "P_OLT_C600_SANTA_PATRICIA_1",
    "P_OLT_C600_SANTA_PATRICIA_2",
    "P_OLT_C600_SANTA_ROSA_1",
    "P_OLT_C600_TRUJILLO_1",
    "P_OLT_C600_TRUJILLO_2",
    "P_OLT_C600_TRUJILLO_3",
    "P_OLT_C600_UV_MIRONES_3",
    "P_OLT_C600_VILLA_EL_SALVADOR_1",
    "P_OLT_C600_VILLA_EL_SALVADOR_3",
    "P_OLT_C600_VITARTE_1",
    "P_OLT_C600_WASHINGTON_3",
    "P_OLT_C600_ZARATE_1",
    "P_OLT_C600_ZARATE_2",
    "P_OLT_C600_ZARATE_3",
    "P_OLT_C600_ZARATE_4",
    "P_OLT_C600_ANCON_1"
]

# ===========================
# 2. CONEXIÓN Y SERVICIOS
# ===========================

def conectar_google_sheets():
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_dict(st.secrets["google_sheets"], scope)
        client = gspread.authorize(creds)
        return client.open(HOJA_CALCULO).sheet1
    except Exception as e:
        st.error(f"Error de conexión: {e}")
        return None

# ===========================
# 3. COMPONENTES DE APOYO
# ===========================

def input_fecha_hora(label, fecha_default=None, disabled=False):
    """Crea dos inputs (fecha y hora) y retorna un objeto datetime"""
    st.write(f"**{label}**")
    col_f, col_h = st.columns(2)
    
    if fecha_default is None:
        fecha_default = obtener_hora_peru()
        
    fecha = col_f.date_input(f"Fecha", value=fecha_default.date(), key=f"date_{label}", disabled=disabled)
    hora = col_h.time_input(f"Hora", value=fecha_default.time(), key=f"time_{label}", disabled=disabled)
    return datetime.combine(fecha, hora)

# ===========================
# 4. GESTIÓN DE ESTADO
# ===========================

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'page' not in st.session_state:
    st.session_state.page = 'login'
if 'edit_data' not in st.session_state:
    st.session_state.edit_data = None
if 'edit_row_index' not in st.session_state:
    st.session_state.edit_row_index = None

def cambiar_pagina(nombre):
    st.session_state.page = nombre
    st.rerun()

# ===========================
# 5. PÁGINAS
# ===========================

@st.dialog("📧 Correo Generado")
def modal_correo(datos):
    st.write("Copia el siguiente contenido para el reporte:")
    
    # Generar tabla HTML
    olt_nombre = datos.get('OLT/CMTS', 'N/A')
    slot = datos.get('SLOT', 'N/A')
    puerto = datos.get('PUERTO', 'N/A')
    afectados = datos.get('AFECTADOS', 0)
    fecha_inicio = datos.get('Inicio de la Incidencia', 'N/A')
    nodo_divicau = f"{datos.get('NODO', 'N/A')}-{datos.get('DIVICAU', 'N/A')}"
    
    tabla_html = f"""
<table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%; max-width: 600px;">
    <tr>
        <th colspan="5" style="background-color: #FFFF00; color: #000000; text-align: center; font-weight: bold; padding: 8px;">
            {olt_nombre}
        </th>
    </tr>
    <tr style="background-color: #4472C4; color: #FFFFFF; font-weight: bold; text-align: center;">
        <td>Tarjeta</td>
        <td>Puerto</td>
        <td>Clientes</td>
        <td>Fecha</td>
        <td>Nodo-Divicau</td>
    </tr>
    <tr style="text-align: center;">
        <td>{slot}</td>
        <td>{puerto}</td>
        <td>{afectados}</td>
        <td>{fecha_inicio}</td>
        <td>{nodo_divicau}</td>
    </tr>
</table>
    """
    
    # Texto plano simplificado
    cuerpo_texto = f"""Estimados,
Se registra incidencia masiva.

• Tipo: {datos['TIPO DE MASIVA']}
• Diagnóstico: {datos['DIAGNOSTICO']}
• Nodo: {datos['NODO']}
• Inicio Incidencia: {datos['Inicio de la Incidencia']}
• Estado: {datos['ESTADO']}
• Afectados: {datos['AFECTADOS']}
• Causa/Obs: {datos['DETALLE DE SOLUCION / OBS']}"""
    
    # Mostrar texto plano
    st.markdown("**📝 Cuerpo del Correo**")
    st.text_area("Copia el texto:", cuerpo_texto, height=200, label_visibility="collapsed")
    
    st.markdown("---")
    
    # Mostrar vista previa de la tabla
    st.markdown("**📊 Tabla:**")
    st.markdown(tabla_html, unsafe_allow_html=True)

def login_page():
    st.title("📡 Masivas FTTH TDP")
    with st.form("login"):
        user = st.text_input("Usuario")
        pw = st.text_input("Contraseña", type="password")
        if st.form_submit_button("Ingresar", use_container_width=True):
            if user in st.secrets["users"] and st.secrets["users"][user] == pw:
                st.session_state.logged_in = True
                st.session_state.user = user
                cambiar_pagina('menu')
            else:
                st.error("Credenciales incorrectas")

def menu_principal():
    st.title(f"Bienvenido, {st.session_state.user}")
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("Registar nueva Masiva")
            if st.button("📝 Registrar", use_container_width=True, type="primary"):
                st.session_state.edit_data = None
                st.session_state.edit_row_index = None
                cambiar_pagina('formulario')
    with col2:
        with st.container(border=True):
            st.subheader("Masivas Pendientes")
            if st.button("📋 Ver Masivas Pendientes", use_container_width=True):
                cambiar_pagina('pendientes')
    
    st.markdown("---")
    if st.button("Cerrar Sesión"):
        st.session_state.clear()
        st.rerun()

def pagina_pendientes():
    st.title("📋 Masivas Pendientes")
    if st.button("⬅️ Volver al Menú"): cambiar_pagina('menu')
    
    sheet = conectar_google_sheets()
    if sheet:
        with st.spinner("Buscando registros..."):
            data = sheet.get_all_records()
            df = pd.DataFrame(data)
        
        if not df.empty:
            df_pendientes = df[df['ESTADO'] == 'PENDIENTE']
            if df_pendientes.empty:
                st.success("✅ No hay averías pendientes en este momento.")
            else:
                for idx, row in df_pendientes.iterrows():
                    with st.container(border=True):
                        c1, c2, c3, c4, c5 = st.columns([2, 2, 2 , 2, 1])
                        c1.write(f"**OLT:** {row['OLT/CMTS']}")
                        c2.write(f"**Inicio:** {row['Inicio de la Incidencia']}")
                        c3.write(f"**INC:** {row['INC']}")
                        c4.write(f"**USER:** {row['USER']}")
                        if c5.button("✏️ Editar", key=f"edit_{idx}"):
                            st.session_state.edit_data = row.to_dict()
                            st.session_state.edit_row_index = idx + 2
                            cambiar_pagina('formulario')
        else:
            st.info("La base de datos está vacía.")
def pagina_formulario():
    is_edit = st.session_state.edit_data is not None
    
    # --- CABECERA CON BOTÓN DE VOLVER ---
    col_t, col_b = st.columns([4, 1])
    with col_t:
        st.title("📝 " + ("Editar Registro" if is_edit else "Nuevo Registro"))
    with col_b:
        st.write("") # Espaciador
        if st.button("🏠 Menú Principal", use_container_width=True):
            st.session_state.edit_data = None
            st.session_state.edit_row_index = None
            cambiar_pagina('menu')
    
    d = st.session_state.edit_data if is_edit else {}
    
    # Función para procesar fechas de la base de datos
    def get_val_dt(key):
        if is_edit and d.get(key):
            try: return datetime.strptime(str(d[key]), "%Y-%m-%d %H:%M:%S")
            except: return obtener_hora_peru()
        return obtener_hora_peru()

    # --- FORMULARIO ---
    with st.form("form_masiva"):
        st.subheader("📍 Localización y Tipo")
        col1, col2, col3 = st.columns(3)
        region = col1.selectbox("REGION *", REGIONES, index=REGIONES.index(d['REGION']) if is_edit and d['REGION'] in REGIONES else 0)
        oficina = col2.selectbox("OFICINA *", DEPARTAMENTOS, index=DEPARTAMENTOS.index(d['OFICINA']) if is_edit and d['OFICINA'] in DEPARTAMENTOS else 14)
        empresa = col3.selectbox("EMPRESA *", EMPRESAS, index=EMPRESAS.index(d['EMPRESA']) if is_edit and d['EMPRESA'] in EMPRESAS else 0)
        
        col4, col5, col6 = st.columns(3)
        tipo = col4.selectbox("TIPO DE MASIVA *", TIPOS_MASIVA, index=TIPOS_MASIVA.index(d['TIPO DE MASIVA']) if is_edit and d['TIPO DE MASIVA'] in TIPOS_MASIVA else 0)
        diag = col5.selectbox("DIAGNOSTICO *", DIAGNOSTICOS, index=DIAGNOSTICOS.index(d['DIAGNOSTICO']) if is_edit and d['DIAGNOSTICO'] in DIAGNOSTICOS else 0)
        serv = col6.selectbox("SERV. AFECTADOS *", SERVICIOS_AFECTADOS, index=SERVICIOS_AFECTADOS.index(d['SERV. AFECTADOS']) if is_edit and d['SERV. AFECTADOS'] in SERVICIOS_AFECTADOS else 0)
        
        tecnologia = st.text_input("TECNOLOGIA", value=d.get('TECNOLOGIA', 'GPON'))
        
        st.subheader("⏰ Tiempos de Inicio")
        c_f1, c_f2, c_f3 = st.columns(3)
        with c_f1: dt_inc = input_fecha_hora("Inicio de la Incidencia", get_val_dt('Inicio de la Incidencia'))
        with c_f2: dt_wsp_ini = input_fecha_hora("Reporte Inicio WSP / Correo", get_val_dt('Reporte Inicio WSP / Correo'), disabled=True)
        with c_f3: dt_mas_ini = input_fecha_hora("Inicio de Masiva", get_val_dt('Inicio de Masiva'))
        
        st.subheader("🏁 Tiempos de Cierre (Solo si cambia a CERRADO)")
        c_f4, c_f5, c_f6 = st.columns(3)
        with c_f4: dt_inc_cie = input_fecha_hora("Cierre de Incidencia", get_val_dt('Cierre de Incidencia'))
        with c_f5: dt_wsp_fin = input_fecha_hora("Reporte Fin WSP / Correo", get_val_dt('Reporte Fin WSP / Correo'))
        with c_f6: dt_liq_fin = input_fecha_hora("Fin Liquidacion", get_val_dt('Fin Liquidacion'))

        st.subheader("🛠️ Detalles Técnicos")
        col7, col8, col9 = st.columns(3)
        remedy = col7.text_input("REMEDY", value=d.get('REMEDY', ''))
        inc = col8.text_input("INC", value=d.get('INC', ''))
        tk_pangea = col9.text_input("TICKET PANGEA", value=d.get('TICKET PANGEA', ''))
        
        col10, col11, col12 = st.columns(3)
        tk_gampe = col10.text_input("TICKETS GAMPE", value=d.get('TICKETS GAMPE', ''))
        nodo = col11.text_input("NODO *", value=d.get('NODO', ''))
        divicau = col12.text_input("DIVICAU", value=d.get('DIVICAU', ''))
        
        col13, col14, col15, col16 = st.columns(4)
        
        # OLT/CMTS con selectbox y opción de escribir manualmente
        olt_valor_actual = d.get('OLT/CMTS', '')
        if is_edit and olt_valor_actual and olt_valor_actual not in OLTS_CMTS:
            olt_index = 0  # "Otro (escribir manualmente)"
        elif is_edit and olt_valor_actual in OLTS_CMTS:
            olt_index = OLTS_CMTS.index(olt_valor_actual)
        else:
            olt_index = 0
            
        olt_seleccion = col13.selectbox("OLT/CMTS", OLTS_CMTS, index=olt_index)
        
        # Si selecciona "Otro", mostrar input manual
        if olt_seleccion == "Otro (escribir manualmente)":
            olt = st.text_input("Escribir OLT/CMTS manualmente: (Opcional*)", value=olt_valor_actual if olt_valor_actual not in OLTS_CMTS else '')
        else:
            olt = olt_seleccion
        
        slot = col14.text_input("SLOT", value=d.get('SLOT', ''))
        puerto = col15.text_input("PUERTO", value=d.get('PUERTO', ''))
        afectados = col16.number_input("AFECTADOS", min_value=0, value=int(d.get('AFECTADOS', 0)) if is_edit and str(d.get('AFECTADOS', '')).isdigit() else 0)
        
        accesid = st.text_input("AccesID", value=d.get('AccesID', ''))
        motivo = st.text_area("MOTIVO", value=d.get('MOTIVO', ''))
        causa = st.text_input("CAUSA", value=d.get('CAUSA', ''))
        obs = st.text_area("DETALLE DE SOLUCION / OBS", value=d.get('DETALLE DE SOLUCION / OBS', ''))
        
        col17, col18, col19 = st.columns(3)
        estado = col17.selectbox("ESTADO *", ESTADOS, index=ESTADOS.index(d['ESTADO']) if is_edit and d['ESTADO'] in ESTADOS else 0)
        n_liq = col18.number_input("N° Averias Liquidadas", min_value=0, value=int(d.get('N° Averias Liquidadas', 0)) if is_edit and str(d.get('N° Averias Liquidadas', '')).isdigit() else 0)
        n_no_liq = col19.number_input("N° Averias No Liquidadas", min_value=0, value=int(d.get('N° Averias No Liquidadas', 0)) if is_edit and str(d.get('N° Averias No Liquidadas', '')).isdigit() else 0)
        
        masiva_desde = st.text_input("Masiva desde...", value=d.get('Masiva desde...', ''))

        # Dos botones separados
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            submit_guardar = st.form_submit_button("💾 Guardar Registro", type="primary", use_container_width=True)
        with col_btn2:
            submit_correo = st.form_submit_button("📧 Correo", use_container_width=True)

        if submit_guardar:
            if not nodo:
                st.error("❌ El campo NODO es obligatorio.")
                return

            # CÁLCULOS
            t_reg_pg = calcular_diferencia_horas(dt_wsp_ini, dt_inc)
            t_cie_pg = calcular_diferencia_horas(dt_wsp_fin, dt_inc_cie) if estado == "CERRADO" else ""
            t_reg_tdp = calcular_diferencia_horas(dt_mas_ini, dt_inc)
            
            def f_dt(dt): return dt.strftime("%Y-%m-%d %H:%M:%S")

            fila_datos = [
                region, oficina, empresa, tipo, diag, serv, tecnologia,
                f_dt(dt_inc), f_dt(dt_wsp_ini), f_dt(dt_mas_ini), masiva_desde,
                remedy, inc, tk_pangea, tk_gampe, nodo, divicau, olt, slot, puerto,
                afectados, accesid, motivo, estado, 
                f_dt(dt_inc_cie) if estado == "CERRADO" else "", 
                f_dt(dt_wsp_fin) if estado == "CERRADO" else "", 
                f_dt(dt_liq_fin) if estado == "CERRADO" else "",
                n_liq, n_no_liq, causa, obs,
                t_reg_pg, t_cie_pg, t_reg_tdp,
                st.session_state.get('user', 'Desconocido')
            ]

            sheet = conectar_google_sheets()
            if sheet:
                with st.spinner("Guardando en Google Sheets..."):
                    try:
                        if is_edit:
                            rango = f"A{st.session_state.edit_row_index}"
                            sheet.update(range_name=rango, values=[fila_datos], value_input_option='USER_ENTERED')
                            st.success("✅ Registro actualizado.")
                        else:
                            # Solución al error Grid Limits y Columna AH
                            columna_a = sheet.col_values(1)
                            proxima_fila = len(columna_a) + 1
                            if proxima_fila > sheet.row_count:
                                sheet.add_rows(100)
                            
                            rango_nuevo = f"A{proxima_fila}"
                            sheet.update(range_name=rango_nuevo, values=[fila_datos], value_input_option='USER_ENTERED')
                            st.success("✅ Masiva registrada correctamente.")
                    except Exception as e:
                        st.error(f"Error al guardar: {e}")
        
        if submit_correo:
            # Validar que al menos el nodo esté lleno
            if not nodo:
                st.error("❌ El campo NODO es obligatorio para generar el correo.")
                return
            
            # Formatear fecha para el correo
            def f_dt(dt): return dt.strftime("%Y-%m-%d %H:%M:%S")
            
            # Mostrar el modal de correo con los datos actuales
            modal_correo({
                'REGION': region, 
                'NODO': nodo, 
                'EMPRESA': empresa, 
                'TIPO DE MASIVA': tipo, 
                'DIAGNOSTICO': diag, 
                'Inicio de la Incidencia': f_dt(dt_inc), 
                'ESTADO': estado,
                'AFECTADOS': afectados, 
                'DETALLE DE SOLUCION / OBS': obs,
                'OLT/CMTS': olt,
                'SLOT': slot,
                'PUERTO': puerto,
                'DIVICAU': divicau
            })

# ===========================
# 6. NAVEGACIÓN PRINCIPAL
# ===========================

if not st.session_state.logged_in:
    login_page()
else:
    if st.session_state.page == 'menu':
        menu_principal()
    elif st.session_state.page == 'pendientes':
        pagina_pendientes()
    elif st.session_state.page == 'formulario':
        pagina_formulario()