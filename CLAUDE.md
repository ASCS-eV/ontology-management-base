# CLAUDE.md

Read [AGENTS.md](AGENTS.md) as the single authoritative instructions file for this repository (architecture, commands, LinkML generation, W3ID policy, testing, and commit signing).

## Quick Imports & Return Codes

```python
from omb.api import ValidationSession, check_negative_fixtures, validate_data
from omb.core.logging import get_logger
from omb.core.result import ReturnCodes, ValidationResult
from omb.utils.registry_resolver import RegistryResolver
from omb.utils.graph_loader import load_graph, load_jsonld_files
from omb.utils.print_formatter import normalize_path_for_display
```

Return codes: `0` SUCCESS, `1` GENERAL_ERROR, `10` SYNTAX_ERROR (`101` JSON, `102` TURTLE), `200` COHERENCE_ERROR (`201` MISSING_TARGET_CLASS), `210` CONFORMANCE_ERROR (`211` SHACL_VIOLATION), `99` MISSING_DEPENDENCY, `100` SKIPPED.
