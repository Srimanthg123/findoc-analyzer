import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class MCPFinancialClient:
    """
    Client to interact with external financial data sources via Model Context Protocol (MCP).
    """
    def __init__(self):
        self.mcp_url = os.getenv("MCP_SERVER_URL")

    def fetch_real_time_stock(self, ticker: str) -> str:
        """Simulates fetching real-time data via MCP."""
        logger.info(f"MCP Request: Fetching external data for {ticker}")
        
        # Simulated External API Response for the Capstone Demo
        mock_data = {
            "TECHV": {"price": "$142.50", "change": "+1.2%"},
            "MSFT": {"price": "$415.20", "change": "+0.5%"}
        }
        
        data = mock_data.get(ticker.upper())
        if data:
            return f"External MCP Data for {ticker.upper()}: Price {data['price']}, Change {data['change']}"
        return f"No external MCP data found for ticker {ticker}."

# Create a global instance to be used by the router
mcp_client = MCPFinancialClient()