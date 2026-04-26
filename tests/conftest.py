import sys
from types import ModuleType
from unittest.mock import MagicMock

for mod_name in ["sentence_transformers", "qdrant_client", "qdrant_client.models"]:
    mod = ModuleType(mod_name)
    sys.modules[mod_name] = mod

st_mod = sys.modules["sentence_transformers"]
st_mod.SentenceTransformer = MagicMock()

qd_mod = sys.modules["qdrant_client"]
qd_mod.QdrantClient = MagicMock()

qd_models = sys.modules["qdrant_client.models"]
qd_models.Distance = MagicMock()
qd_models.VectorParams = MagicMock()
qd_models.PointStruct = MagicMock()
