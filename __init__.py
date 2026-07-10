import importlib.util
from pathlib import Path


_NODE_PATH = Path(__file__).resolve().parent / "bisidi_final_prompt_cleaner" / "AILab_BISIDI_FinalPromptCleaner.py"
_SPEC = importlib.util.spec_from_file_location("bisidi_final_prompt_cleaner_node", _NODE_PATH)
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)

NODE_CLASS_MAPPINGS = _MODULE.NODE_CLASS_MAPPINGS
NODE_DISPLAY_NAME_MAPPINGS = _MODULE.NODE_DISPLAY_NAME_MAPPINGS

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
