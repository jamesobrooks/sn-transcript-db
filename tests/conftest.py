import sys
from types import ModuleType
from unittest.mock import MagicMock

mod = ModuleType("sentence_transformers")
sys.modules["sentence_transformers"] = mod

mod.SentenceTransformer = MagicMock()
