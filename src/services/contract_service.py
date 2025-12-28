import os
import yaml
from typing import List, Dict, Optional
from pydantic import ValidationError

from src.common.config import CONTRACTS_DIR
from src.models.contract import DataContract

class ContractService:
    @staticmethod
    def _load_contract_file(filename: str) -> dict:
        filepath = os.path.join(CONTRACTS_DIR, filename)
        with open(filepath, 'r') as f:
            return yaml.safe_load(f)

    @staticmethod
    def _save_contract_file(filename: str, content: dict):
        filepath = os.path.join(CONTRACTS_DIR, filename)
        with open(filepath, 'w') as f:
            yaml.dump(content, f, sort_keys=False, allow_unicode=True)

    @classmethod
    def list_contracts(cls) -> str:
        """List all available data contracts."""
        contracts = []
        if not os.path.exists(CONTRACTS_DIR):
             return "No contracts found."
    
        for filename in os.listdir(CONTRACTS_DIR):
            if filename.endswith(".yaml"):
                try:
                    data = cls._load_contract_file(filename)
                    contracts.append(f"- {filename}: {data.get('header', {}).get('id', 'Unknown')} ({data.get('partners', {}).get('provider', 'Unknown')})")
                except Exception as e:
                    contracts.append(f"- {filename}: Error loading ({str(e)})")
        
        return "\n".join(contracts) if contracts else "No contracts found."

    @classmethod
    def get_contract(cls, provider_name: str) -> str:
        """Get the full contract content for a specific provider."""
        # Try direct filename match first
        filename = f"{provider_name}.yaml"
        if os.path.exists(os.path.join(CONTRACTS_DIR, filename)):
             return yaml.dump(cls._load_contract_file(filename), allow_unicode=True)
    
        # Search inside files
        for filename in os.listdir(CONTRACTS_DIR):
             if filename.endswith(".yaml"):
                try:
                    data = cls._load_contract_file(filename)
                    if data.get('partners', {}).get('provider') == provider_name:
                         return yaml.dump(data, allow_unicode=True)
                except:
                    continue
        
        return f"Contract for provider '{provider_name}' not found."

    @classmethod
    def create_contract(cls, yaml_content: str) -> str:
        """Create a new ODCS data contract from YAML content."""
        try:
            data = yaml.safe_load(yaml_content)
            contract = DataContract(**data) # Validate
            
            # Use provider name as filename
            filename = f"{contract.partners.provider}.yaml"
            cls._save_contract_file(filename, contract.model_dump(mode='json'))
            return f"Successfully created contract: {filename}"
        except ValidationError as e:
            return f"Validation Error: {e}"
        except Exception as e:
            return f"Error creating contract: {e}"

    @classmethod
    def validate_contract(cls, yaml_content: str) -> str:
        """Validate if the YAML content conforms to the ODCS schema."""
        try:
            data = yaml.safe_load(yaml_content)
            DataContract(**data)
            return "Valid ODCS Contract."
        except ValidationError as e:
            return f"Invalid ODCS Contract: {e}"
        except Exception as e:
            return f"Error validating contract: {e}"

    @classmethod
    def update_sla(cls, provider: str, new_sla: str) -> str:
        """Update the SLA for a specific provider's contract."""
        # Find contract
        target_filename = None
        contract_data = None
        
        # Try direct filename match first
        filename = f"{provider}.yaml"
        if os.path.exists(os.path.join(CONTRACTS_DIR, filename)):
            target_filename = filename
            contract_data = cls._load_contract_file(filename)
        else:
            # Search
            for fname in os.listdir(CONTRACTS_DIR):
                if fname.endswith(".yaml"):
                    try:
                        data = cls._load_contract_file(fname)
                        if data.get('partners', {}).get('provider') == provider:
                            target_filename = fname
                            contract_data = data
                            break
                    except:
                        continue
        
        if not target_filename or not contract_data:
            return f"Contract for provider '{provider}' not found."
        
        # Update SLA
        if 'quality' not in contract_data:
            contract_data['quality'] = {}
        contract_data['quality']['sla'] = new_sla
        
        # Validate and Save
        try:
            DataContract(**contract_data) # Re-validate
            cls._save_contract_file(target_filename, contract_data)
            return f"Updated SLA for {provider} to '{new_sla}'."
        except ValidationError as e:
            return f"Update failed validation: {e}"
