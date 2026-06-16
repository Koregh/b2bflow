import sys
from types import ModuleType
from unittest.mock import MagicMock

# Build a minimal stub only if supabase isn't already installed
if "supabase" not in sys.modules:
    supabase_stub = ModuleType("supabase")
    supabase_stub.Client = MagicMock  # type: ignore[attr-defined]
    supabase_stub.create_client = MagicMock  # type: ignore[attr-defined]
    sys.modules["supabase"] = supabase_stub
