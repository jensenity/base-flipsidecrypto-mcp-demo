#!/usr/bin/env python3
"""
Base USDC Whale Portfolio Backend
Integrates with BigQuery to fetch real transaction data for wallet addresses.
"""

import asyncio
import json
import os
import signal
import socket
import threading
import webbrowser
from dataclasses import asdict, dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from urllib.parse import parse_qs, urlparse

# BigQuery integration
try:
    from google.auth import default
    from google.cloud import bigquery

    BIGQUERY_AVAILABLE = True
    print("✅ BigQuery client available")
except ImportError:
    print("⚠️  BigQuery client not available. Install with: uv sync --group bigquery")
    BIGQUERY_AVAILABLE = False


@dataclass
class Transaction:
    """Transaction data structure matching BigQuery schema."""

    tx_hash: str
    block_timestamp: str
    from_address: str
    to_address: str
    amount: str
    gas_used: int
    contract_address: str
    symbol: str
    amount_usd: Optional[float] = None


class BigQueryService:
    """Service to interact with BigQuery for Base blockchain data."""

    def __init__(self):
        self.source_dataset = (
            "base_blockchain___community_public_dataset"  # Read-only source
        )
        self.demo_dataset = "demo"  # Our writable dataset
        self.usdc_contract = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"
        self.demo_table = "demo_wallet_token_transfer_logs"
        self.client = None
        self.project = None

        # Whale wallet addresses
        self.whale_wallets = [
            "0x6a8b792db7c6cff061f721c5f3791a654ee1c9c6",
            "0x4d91619a02b55a817930f22c444560933dabf7cd",
            "0x2b9ffcd7a44f9afc8770ac1d5e6405410816dab4",
            "0xad55640acf85a4dc2afe4dfea918b63784b1e99c",
            "0x943c3b3aee55ab6cc16c559c48b085cd60167203",
            "0x11069f330af8baa5bc2f2fdadf34ae636db3d492",
            "0xa9cb39a19a454cf99022cb59bb77ec4320adfd30",
            "0xec46dd165ee2d4af460a9c3d01b5a4c9516c9c3f",
            "0x096b219bd3222a1811429098292eb1233d64884e",
            "0x82b3e30d22ac5a9002e9f30f15429e9617f06ee6",
        ]

        if BIGQUERY_AVAILABLE:
            try:
                # This will use gcloud auth application-default login credentials
                # or GOOGLE_APPLICATION_CREDENTIALS if set
                credentials, project = default()
                self.client = bigquery.Client(credentials=credentials, project=project)
                self.project = project
                print(f"✅ BigQuery client initialized for project: {project}")

                # Create demo dataset and table if they don't exist
                self._ensure_demo_dataset_exists()
                self._ensure_demo_table_exists()

            except Exception as e:
                print(f"⚠️  BigQuery authentication failed: {e}")
                print("💡 Run: gcloud auth application-default login")
                self.client = None
        else:
            print("⚠️  BigQuery not available - install dependencies first")

    def _ensure_demo_dataset_exists(self):
        """Create the demo dataset if it doesn't exist."""
        if not self.client or not self.project:
            return

        try:
            dataset_id = f"{self.project}.{self.demo_dataset}"

            try:
                dataset = self.client.get_dataset(dataset_id)
                print(f"✅ Demo dataset {self.demo_dataset} already exists")
                return
            except Exception:
                print(f"📊 Creating demo dataset {self.demo_dataset}...")

            # Create the dataset
            dataset = bigquery.Dataset(dataset_id)
            dataset.location = "US"  # Same location as source data
            dataset.description = "Demo dataset for Base USDC whale portfolio"

            dataset = self.client.create_dataset(dataset, timeout=30)
            print(f"✅ Demo dataset {self.demo_dataset} created successfully!")

        except Exception as e:
            print(f"⚠️  Failed to create demo dataset: {e}")

    def _ensure_demo_table_exists(self):
        """Create the demo table if it doesn't exist to reduce costs."""
        if not self.client or not self.project:
            return

        try:
            # Check if table exists in our demo dataset
            table_id = f"{self.project}.{self.demo_dataset}.{self.demo_table}"

            try:
                self.client.get_table(table_id)
                print(f"✅ Demo table {self.demo_table} already exists")
                return
            except Exception:
                print(f"📊 Creating demo table {self.demo_table}...")

            # Create the demo table with whale wallet data
            wallet_list_from = "', '".join(self.whale_wallets)
            wallet_list_to = "', '".join(self.whale_wallets)

            create_table_query = f"""
            CREATE TABLE `{table_id}` AS
            SELECT
                block_timestamp,
                transaction_hash as tx_hash,
                from_address,
                to_address,
                CAST(quantity AS FLOAT64) / 1000000 as amount_usdc,
                block_number,
                address as contract_address,
                'USDC' as symbol
            FROM `{self.source_dataset}.token_transfers`
            WHERE
                address = '{self.usdc_contract}'
                AND (from_address in ('{wallet_list_from}')
                     OR to_address in ('{wallet_list_to}'))
                AND DATE(block_timestamp) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
                AND CAST(quantity AS FLOAT64) > 0
            ORDER BY block_timestamp DESC
            """

            job = self.client.query(create_table_query)
            job.result()  # Wait for completion

            print(f"✅ Demo table {self.demo_table} created successfully!")

        except Exception as e:
            print(f"⚠️  Failed to create demo table: {e}")

    async def get_wallet_transactions(
        self, wallet_address: str, days_back: int = 30, limit: int = 100
    ) -> list[Transaction]:
        """
        Fetch transaction history for a specific wallet address.

        Args:
            wallet_address: The wallet address to query
            days_back: Number of days to look back
            limit: Maximum number of transactions to return

        Returns:
            List of Transaction objects
        """

        # Query from the pre-created demo table for cost efficiency
        query = f"""
        SELECT
            block_timestamp,
            tx_hash,
            from_address,
            to_address,
            amount_usdc,
            block_number,
            contract_address,
            symbol
        FROM `{self.project}.{self.demo_dataset}.{self.demo_table}`
        WHERE
            (from_address = @wallet_address OR to_address = @wallet_address)
            AND DATE(block_timestamp) >= DATE_SUB(CURRENT_DATE(), INTERVAL @days_back DAY)
        ORDER BY block_timestamp DESC
        """

        if not self.client:
            print("❌ BigQuery client not available")
            return []

        try:
            # Execute actual BigQuery query
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter(
                        "wallet_address", "STRING", wallet_address.lower()
                    ),
                    bigquery.ScalarQueryParameter(
                        "usdc_contract", "STRING", self.usdc_contract
                    ),
                    bigquery.ScalarQueryParameter("days_back", "INT64", days_back),
                    bigquery.ScalarQueryParameter("limit", "INT64", limit),
                ]
            )

            print(
                f"🔍 Executing BigQuery for {wallet_address} (last {days_back} days, limit {limit})"
            )
            query_job = self.client.query(query, job_config=job_config)
            results = query_job.result()

            transactions = []
            for row in results:
                # Determine if this is incoming or outgoing for the wallet
                is_incoming = row.to_address.lower() == wallet_address.lower()
                amount_str = (
                    f"{row.amount_usdc:.2f}"
                    if is_incoming
                    else f"-{row.amount_usdc:.2f}"
                )

                # Debug timestamp format
                print(
                    f"🔍 Raw timestamp: {row.block_timestamp} (type: {type(row.block_timestamp)})"
                )

                # Handle timestamp formatting properly
                if hasattr(row.block_timestamp, "isoformat"):
                    timestamp_str = row.block_timestamp.isoformat()
                    if not timestamp_str.endswith("Z") and "+" not in timestamp_str:
                        timestamp_str += "Z"
                else:
                    # If it's already a string, clean it up
                    timestamp_str = str(row.block_timestamp)
                    # Remove any timezone info and add Z
                    if "+" in timestamp_str:
                        timestamp_str = timestamp_str.split("+")[0] + "Z"
                    elif not timestamp_str.endswith("Z"):
                        timestamp_str += "Z"

                print(f"📅 Formatted timestamp: {timestamp_str}")

                transactions.append(
                    Transaction(
                        tx_hash=row.tx_hash,
                        block_timestamp=timestamp_str,
                        from_address=row.from_address,
                        to_address=row.to_address,
                        amount=amount_str,
                        gas_used=50000,  # Default gas estimate since not in demo table
                        contract_address=row.contract_address,
                        symbol=row.symbol,
                        amount_usd=float(row.amount_usdc) if row.amount_usdc else None,
                    )
                )

            print(f"✅ Found {len(transactions)} transactions for {wallet_address}")
            return transactions

        except Exception as e:
            print(f"❌ BigQuery error: {e}")
            return []


class PortfolioAPIHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the portfolio API."""

    def __init__(self, *args, bigquery_service=None, **kwargs):
        self.bigquery_service = bigquery_service or BigQueryService()
        super().__init__(*args, **kwargs)

    def do_GET(self):
        """Handle GET requests."""

        parsed_url = urlparse(self.path)

        if parsed_url.path == "/api/transactions":
            self._handle_transactions_request(parsed_url)
        elif parsed_url.path == "/":
            self._serve_html()
        else:
            self._send_404()

    def _handle_transactions_request(self, parsed_url):
        """Handle transaction history API requests."""

        try:
            query_params = parse_qs(parsed_url.query)
            wallet_address = query_params.get("address", [None])[0]
            days_back = int(query_params.get("days", ["30"])[0])
            limit = int(query_params.get("limit", ["50"])[0])

            print(
                f"📊 API Request: address={wallet_address}, days={days_back}, limit={limit}"
            )

            if not wallet_address:
                self._send_error(400, "Missing wallet address parameter")
                return

            # Run async function in thread
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                transactions = loop.run_until_complete(
                    self.bigquery_service.get_wallet_transactions(
                        wallet_address, days_back, limit
                    )
                )
                loop.close()

                print(
                    f"✅ Generated {len(transactions)} transactions for {wallet_address}"
                )

            except Exception as async_error:
                print(f"❌ Error in async transaction generation: {async_error}")
                raise async_error

            # Convert to JSON
            try:
                response_data = {
                    "wallet_address": wallet_address,
                    "transactions": [asdict(tx) for tx in transactions],
                    "count": len(transactions),
                }

                self._send_json_response(response_data)
                print(f"📤 Sent response with {len(transactions)} transactions")

            except Exception as json_error:
                print(f"❌ Error converting to JSON: {json_error}")
                raise json_error

        except Exception as e:
            print(f"❌ Server Error: {str(e)}")
            import traceback

            traceback.print_exc()
            self._send_error(500, f"Internal server error: {str(e)}")

    def _serve_html(self):
        """Serve the main HTML file."""
        try:
            with open("wallet_portfolio.html", encoding="utf-8") as f:
                content = f.read()

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.send_header("Content-Length", str(len(content.encode("utf-8"))))
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))

        except FileNotFoundError:
            self._send_404()

    def _send_json_response(self, data):
        """Send JSON response."""
        json_data = json.dumps(data, indent=2)

        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(json_data.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(json_data.encode("utf-8"))

    def _send_error(self, code, message):
        """Send error response."""
        error_data = {"error": message, "code": code}
        json_data = json.dumps(error_data)

        self.send_response(code)
        self.send_header("Content-type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(json_data.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(json_data.encode("utf-8"))

    def _send_404(self):
        """Send 404 response."""
        self.send_response(404)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"404 Not Found")

    def log_message(self, format, *args):
        """Override to reduce logging noise."""
        pass


def create_handler_with_service(bigquery_service):
    """Create request handler with BigQuery service dependency injection."""

    def handler(*args, **kwargs):
        return PortfolioAPIHandler(*args, bigquery_service=bigquery_service, **kwargs)

    return handler


def kill_existing_process_on_port(port: int):
    """Kill any existing process using the specified port."""
    try:
        import subprocess

        # Find process using the port
        result = subprocess.run(
            ["lsof", "-ti", f":{port}"], capture_output=True, text=True
        )

        if result.stdout.strip():
            pids = result.stdout.strip().split("\n")
            for pid in pids:
                try:
                    os.kill(int(pid), signal.SIGTERM)
                    print(f"🔄 Killed existing process {pid} on port {port}")
                except (ProcessLookupError, ValueError):
                    pass

        # Wait a moment for cleanup
        import time

        time.sleep(0.5)

    except Exception as e:
        print(f"⚠️  Could not clean up port {port}: {e}")


def is_port_in_use(port: int) -> bool:
    """Check if a port is currently in use."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("localhost", port))
            return False
        except OSError:
            return True


def start_server(port: int = 8080):
    """Start the portfolio server with automatic port cleanup."""

    # Clean up any existing processes on the port
    if is_port_in_use(port):
        print(f"🔄 Port {port} is in use, cleaning up...")
        kill_existing_process_on_port(port)

    bigquery_service = BigQueryService()
    handler_class = create_handler_with_service(bigquery_service)

    # Create server with socket reuse
    server = HTTPServer(("localhost", port), handler_class)
    server.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    print(f"🚀 Base USDC Whale Portfolio Server starting on http://localhost:{port}")
    print("📊 BigQuery integration ready")
    print("🌐 Open your browser to view the portfolio")
    print("💡 Press Ctrl+C to stop the server")

    # Auto-open browser
    threading.Timer(1.0, lambda: webbrowser.open(f"http://localhost:{port}")).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server shutting down...")
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    start_server()
