import os
import re
import numpy as np
from pypdf import PdfReader
from google import genai


class SimpleRAGEngine:
    def __init__(self, client: genai.Client, data_dir: str = "data", max_chunks: int = 60):
        self.client = client
        self.data_dir = data_dir
        self.max_chunks = max_chunks
        self.chunks: list[dict] = []
        self.embeddings: np.ndarray | None = None
        self.embedding_model: str | None = self._detectar_modelo_embedding()

    def _detectar_modelo_embedding(self) -> str | None:
        try:
            for m in self.client.models.list():
                acciones = getattr(m, "supported_actions", None) or []
                if "embedContent" in acciones:
                    return m.name
        except Exception:
            pass
        return None

    def _leer_archivo(self, ruta: str) -> str:
        ext = os.path.splitext(ruta)[1].lower()
        if ext in [".txt", ".md"]:
            with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        if ext == ".pdf":
            reader = PdfReader(ruta)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        return ""

    def _dividir_en_chunks(self, texto: str, fuente: str, tamano: int = 800, solape: int = 120):
        texto_limpio = " ".join(texto.split())
        inicio, idx = 0, 1
        while inicio < len(texto_limpio) and len(self.chunks) < self.max_chunks:
            fragmento = texto_limpio[inicio : inicio + tamano].strip()
            if len(fragmento) > 40:
                self.chunks.append({"fuente": fuente, "chunk_id": idx, "texto": fragmento})
                idx += 1
            inicio += tamano - solape

    def _generar_embedding(self, texto: str) -> list[float] | None:
        if not self.embedding_model:
            return None
        try:
            res = self.client.models.embed_content(model=self.embedding_model, contents=texto)
            return res.embeddings[0].values
        except Exception:
            self.embedding_model = None
            return None

    def indexar_carpeta(self) -> int:
        self.chunks = []
        self.embeddings = None
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir, exist_ok=True)
            return 0

        for nombre in sorted(os.listdir(self.data_dir)):
            ruta = os.path.join(self.data_dir, nombre)
            if os.path.isfile(ruta):
                contenido = self._leer_archivo(ruta)
                if contenido.strip():
                    self._dividir_en_chunks(contenido, fuente=nombre)

        if not self.chunks:
            return 0

        if self.embedding_model:
            vectores = []
            for c in self.chunks:
                v = self._generar_embedding(c["texto"])
                if v is None:
                    vectores = []
                    break
                vectores.append(v)
            if vectores:
                matriz = np.array(vectores, dtype=np.float32)
                normas = np.linalg.norm(matriz, axis=1, keepdims=True) + 1e-10
                self.embeddings = matriz / normas

        return len(self.chunks)

    def _buscar_respaldo_local(self, consulta: str, top_k: int) -> list[dict]:
        palabras_q = set(re.findall(r"[a-záéíóúñ]{3,}", consulta.lower()))
        puntajes = []
        for c in self.chunks:
            palabras_c = set(re.findall(r"[a-záéíóúñ]{3,}", c["texto"].lower()))
            score = len(palabras_q & palabras_c) / max(len(palabras_q), 1)
            item = dict(c)
            item["similitud"] = round(score, 3)
            puntajes.append(item)
        puntajes.sort(key=lambda x: x["similitud"], reverse=True)
        return puntajes[:top_k]

    def buscar(self, consulta: str, top_k: int = 3, umbral_minimo: float = 0.35) -> list[dict]:
        if not self.chunks:
            return []

        if self.embeddings is not None and self.embedding_model:
            vec = self._generar_embedding(consulta)
            if vec is not None:
                q_vec = np.array(vec, dtype=np.float32)
                q_vec = q_vec / (np.linalg.norm(q_vec) + 1e-10)
                similitudes = self.embeddings @ q_vec
                indices = np.argsort(similitudes)[::-1][:top_k]

                resultados = []
                for i in indices:
                    score = float(similitudes[i])
                    if score >= umbral_minimo:
                        item = dict(self.chunks[i])
                        item["similitud"] = round(score, 3)
                        resultados.append(item)
                return resultados

        return self._buscar_respaldo_local(consulta, top_k)
