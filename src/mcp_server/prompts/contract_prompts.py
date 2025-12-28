from src.mcp_server.instance import mcp

@mcp.prompt()
def draft_odcs_contract(provider: str, dataset_name: str) -> str:
    """Draft an ODCS contract template for a provider and dataset."""
    return f"""Please draft an ODCS data contract (YAML) for the following:
Provider: {provider}
Dataset: {dataset_name}

Follow this structure:
header:
  id: "UUID"
  version: "1.0"
  status: "Draft"
partners:
  provider: "{provider}"
  consumer: "Internal Team"
dataset:
  name: "{dataset_name}"
  type: "JSON/CSV/Table"
  schema_fields:
    - name: "column1"
      type: "STRING"
quality:
  sla: "Daily 9AM"
  freshness: "24h"
  null_check: []
security:
  classification: "Internal"
"""
