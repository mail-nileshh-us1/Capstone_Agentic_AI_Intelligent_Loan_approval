"""HTTP-based MCP client for distributed communication with MCP servers."""

import logging
import os
from typing import Optional, Any, Dict
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class MCPHTTPClient:
    """HTTP client for MCP server communication with connection pooling."""

    def __init__(
        self,
        applicant_server_url: Optional[str] = None,
        risk_rules_server_url: Optional[str] = None,
        timeout: int = 30,
        pool_size: int = 10,
    ) -> None:
        """
        Initialize MCP HTTP client.

        Args:
            applicant_server_url: URL of applicant MCP server
            risk_rules_server_url: URL of risk rules MCP server
            timeout: Request timeout in seconds
            pool_size: Connection pool size
        """
        self.applicant_url = applicant_server_url or os.getenv(
            "MCP_APPLICANT_SERVER_URL", "http://localhost:8003"
        )
        self.risk_rules_url = risk_rules_server_url or os.getenv(
            "MCP_RISK_RULES_SERVER_URL", "http://localhost:8004"
        )
        self.timeout = timeout
        self.pool_size = pool_size

        # Create session with connection pooling and retry strategy
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create requests session with connection pooling."""
        session = requests.Session()

        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )

        # Mount adapters with pooling
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=self.pool_size,
            pool_maxsize=self.pool_size,
        )
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def call_applicant_mcp(
        self,
        tool_name: str,
        **kwargs: Any,
    ) -> Optional[Any]:
        """
        Call applicant MCP server tool.

        Args:
            tool_name: Name of MCP tool (e.g., 'get_applicant', 'get_credit_history')
            **kwargs: Arguments to pass to the tool

        Returns:
            Tool result or None on error
        """
        return self._call_mcp(self.applicant_url, tool_name, **kwargs)

    def call_risk_rules_mcp(
        self,
        tool_name: str,
        **kwargs: Any,
    ) -> Optional[Any]:
        """
        Call risk rules MCP server tool.

        Args:
            tool_name: Name of MCP tool
            **kwargs: Arguments to pass to the tool

        Returns:
            Tool result or None on error
        """
        return self._call_mcp(self.risk_rules_url, tool_name, **kwargs)

    def _call_mcp(
        self,
        base_url: str,
        tool_name: str,
        **kwargs: Any,
    ) -> Optional[Any]:
        """
        Call MCP server endpoint.

        Args:
            base_url: Base URL of MCP server
            tool_name: Tool name to invoke
            **kwargs: Tool arguments

        Returns:
            Tool result or None on error
        """
        try:
            url = f"{base_url}/tools/{tool_name}"
            response = self.session.post(
                url,
                json=kwargs,
                timeout=self.timeout,
            )

            if response.status_code != 200:
                logger.error(
                    f"MCP call failed: {tool_name} returned {response.status_code}: {response.text}"
                )
                return None

            return response.json()

        except requests.Timeout:
            logger.error(f"MCP call timeout: {tool_name} at {base_url}")
            return None
        except requests.ConnectionError:
            logger.error(f"MCP connection error: {tool_name} at {base_url}")
            return None
        except Exception as e:
            logger.error(f"MCP call error: {tool_name} - {str(e)}")
            return None

    def health_check(self) -> Dict[str, bool]:
        """Check health of MCP servers."""
        health = {}

        try:
            response = self.session.get(
                f"{self.applicant_url}/health",
                timeout=5,
            )
            health["applicant"] = response.status_code == 200
        except Exception as e:
            logger.warning(f"Applicant MCP health check failed: {str(e)}")
            health["applicant"] = False

        try:
            response = self.session.get(
                f"{self.risk_rules_url}/health",
                timeout=5,
            )
            health["risk_rules"] = response.status_code == 200
        except Exception as e:
            logger.warning(f"Risk Rules MCP health check failed: {str(e)}")
            health["risk_rules"] = False

        return health

    def close(self) -> None:
        """Close HTTP session."""
        self.session.close()

    def __enter__(self) -> "MCPHTTPClient":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Context manager exit."""
        self.close()


# Global MCP client instance (lazy loaded)
_mcp_client: Optional[MCPHTTPClient] = None


def get_mcp_client() -> MCPHTTPClient:
    """Get or create global MCP client instance."""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPHTTPClient()
    return _mcp_client


def close_mcp_client() -> None:
    """Close global MCP client instance."""
    global _mcp_client
    if _mcp_client:
        _mcp_client.close()
        _mcp_client = None


# Wrapper functions to match original MCP interface
def get_applicant(applicant_id: int) -> Optional[Dict]:
    """Get applicant from MCP (HTTP client version)."""
    client = get_mcp_client()
    return client.call_applicant_mcp("get_applicant", applicant_id=applicant_id)


def get_credit_history(applicant_id: int) -> Optional[Dict]:
    """Get credit history from MCP (HTTP client version)."""
    client = get_mcp_client()
    return client.call_applicant_mcp("get_credit_history", applicant_id=applicant_id)


def get_liabilities(applicant_id: int) -> Optional[list]:
    """Get liabilities from MCP (HTTP client version)."""
    client = get_mcp_client()
    return client.call_applicant_mcp("get_liabilities", applicant_id=applicant_id)


def get_loan_application(applicant_id: int) -> Optional[Dict]:
    """Get loan application from MCP (HTTP client version)."""
    client = get_mcp_client()
    return client.call_applicant_mcp("get_loan_application", applicant_id=applicant_id)


def get_risk_rules() -> Optional[Dict]:
    """Get risk rules from MCP (HTTP client version)."""
    client = get_mcp_client()
    return client.call_risk_rules_mcp("get_risk_rules")
