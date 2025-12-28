from src.mcp_server.instance import mcp
from src.services.contract_service import ContractService

@mcp.resource("contracts://list")
def list_contracts() -> str:
    """List all available data contracts."""
    return ContractService.list_contracts()

@mcp.resource("contracts://{provider_name}")
def get_contract(provider_name: str) -> str:
    """Get the full contract content for a specific provider."""
    return ContractService.get_contract(provider_name)
