from src.mcp_server.instance import mcp
from src.services.contract_service import ContractService

@mcp.tool()
def create_contract(yaml_content: str) -> str:
    """Create a new ODCS data contract from YAML content."""
    return ContractService.create_contract(yaml_content)

@mcp.tool()
def validate_contract(yaml_content: str) -> str:
    """Validate if the YAML content conforms to the ODCS schema."""
    return ContractService.validate_contract(yaml_content)

@mcp.tool()
def update_sla(provider: str, new_sla: str) -> str:
    """Update the SLA for a specific provider's contract."""
    return ContractService.update_sla(provider, new_sla)
