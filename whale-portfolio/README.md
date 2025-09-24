# 🐋 Base USDC Whale Portfolio

A sophisticated portfolio tracker for the top Base USDC whale wallets, featuring real-time transaction history powered by BigQuery integration.

## 🌟 Features

- **Top 10 Whale Wallets**: Displays the largest Base USDC holders with active trading patterns
- **Real-time Transaction History**: Click any wallet to view detailed transaction logs from BigQuery
- **BigQuery Integration**: Fetches live blockchain data from Base network with cost optimization
- **Demo Table Optimization**: Pre-computed whale wallet transactions for faster queries
- **BaseScan Integration**: Direct links to transaction details on BaseScan explorer
- **Smart Filtering**: Excludes bots and contracts, showing only human wallets
- **Responsive Design**: Beautiful, modern UI that works on all devices
- **Cost Efficient**: Uses materialized demo table to minimize BigQuery costs

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- [uv](https://docs.astral.sh/uv/) (fast Python package manager)

### Option 1: Using uv (Recommended)

#### Basic Demo Mode
```bash
# Navigate to project directory
cd whale-portfolio

# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh
# or: pip install uv

# Setup environment and install dependencies
uv sync

# Start the server
uv run python portfolio_backend.py
# or: python run.py
```

#### Full BigQuery Integration
```bash
# Navigate to project directory
cd whale-portfolio

# Setup with BigQuery dependencies
uv sync --group bigquery --group data

# Authenticate with Google Cloud (recommended)
gcloud auth application-default login

# Alternative: Use service account key (if needed)
# export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account-key.json"

# Run with real data
uv run python portfolio_backend.py
```

#### Development Setup
```bash
# Navigate to project directory
cd whale-portfolio

# Full development environment with all tools
uv sync --group bigquery --group data --group dev

# This includes:
# - BigQuery integration
# - Testing framework
# - Code formatting tools
# - Development utilities
```

### Option 2: Direct uv Commands

```bash
# Navigate to project directory
cd whale-portfolio

# Basic setup
uv sync

# Full setup with BigQuery
uv sync --group bigquery --group data

# Development setup
uv sync --group bigquery --group data --group dev

# Run the application
uv run python portfolio_backend.py

# Format code
uv run black .

# Lint code
uv run ruff check .
```

### Option 3: Manual Setup (Legacy)

```bash
# Navigate to project directory
cd whale-portfolio

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies manually
pip install -e .

# For BigQuery integration
pip install -e .[bigquery,data]

# Authenticate with Google Cloud
gcloud auth application-default login

# Run the application
python portfolio_backend.py
```

**Note**: Using `uv` (Option 1) is much faster and more reliable than manual pip installation.

## 🔐 Google Cloud Authentication

For BigQuery integration, you have two authentication options:

### Option 1: Application Default Credentials (Recommended)
```bash
# Install Google Cloud CLI if not already installed
# Visit: https://cloud.google.com/sdk/docs/install

# Authenticate with your Google account
gcloud auth application-default login

# Set your project (replace with your actual project ID)
gcloud config set project YOUR_PROJECT_ID
```

### Option 2: Service Account Key (Alternative)
```bash
# Download service account key from Google Cloud Console
# Export the path to the key file
export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/service-account-key.json"
```

**Note**: Application Default Credentials (Option 1) is more secure and easier to manage, especially for development environments.

## 📊 Wallet Data

The application tracks these top 10 Base USDC whale wallets:

| Rank | Address | USDC Balance | Activity |
|------|---------|--------------|----------|
| 1 | `0x6a8b...1c9c6` | $13,832,158.62 | 208 txns, 30 days |
| 2 | `0x4d91...f7cd` | $10,188,223.50 | 24 txns, 11 days |
| 3 | `0x2b9f...dab4` | $7,441,839.54 | 13 txns, 11 days |
| 4 | `0xad55...e99c` | $4,127,931.36 | 4 txns, 3 days |
| 5 | `0x943c...7203` | $3,000,000.00 | 76 txns, 21 days |
| 6 | `0x1106...d492` | $2,035,413.69 | 6 txns, 6 days |
| 7 | `0xa9cb...fd30` | $1,713,758.97 | 5 txns, 4 days |
| 8 | `0xec46...9c3f` | $1,513,111.65 | 88 txns, 9 days |
| 9 | `0x096b...884e` | $1,289,908.85 | 22 txns, 2 days |
| 10 | `0x82b3...6ee6` | $1,210,341.58 | 195 txns, 31 days |

## 🔧 Technical Architecture

### Backend (`portfolio_backend.py`)
- **HTTP Server**: Lightweight Python HTTP server serving frontend and API endpoints
- **BigQuery Service**: Real blockchain data queries with automatic authentication
- **Demo Table Management**: Automatically creates optimized `demo.demo_wallet_token_transfer_logs` table
- **Transaction Processing**: Formats and enriches transaction data with USD values
- **Cost Optimization**: Uses pre-computed demo table instead of scanning full blockchain
- **Error Handling**: Robust error handling with detailed logging and user-friendly messages

### Frontend (`wallet_portfolio.html`)
- **Modern Responsive Design**: CSS Grid and Flexbox layout with gradient themes
- **Interactive Wallet Selection**: Click-to-view transaction history with smooth transitions
- **Real-time Data Loading**: Async JavaScript with loading states and error handling
- **BaseScan Integration**: Direct links to Base blockchain explorer with transaction hashes
- **Mobile Responsive**: Optimized for desktop, tablet, and mobile devices
- **Timestamp Handling**: Robust date parsing for various BigQuery timestamp formats

### Key API Endpoints

- `GET /` - Serves the main portfolio interface
- `GET /api/transactions?address={wallet}&days={days}&limit={limit}` - Fetches transaction history

## 🎯 Data Analysis & Query Logic

The application implements sophisticated data analysis for whale wallet identification:

### Wallet Selection Criteria
1. **Human Wallet Filtering**:
   - Exclude contract addresses (identified via creation traces)
   - Remove high-frequency trading bots (>50 tx/day average)
   - Focus on addresses with reasonable activity patterns
   - Filter out known exchange hot wallets and protocol addresses

2. **Activity Requirements**:
   - Must be active within the past 10 days
   - Minimum USDC balance of 10 USDC
   - Valid Ethereum address format (42 characters)

### BigQuery Integration & Cost Optimization
3. **Demo Table Creation**:
   - Automatically creates `academic-oasis-237006.demo.demo_wallet_token_transfer_logs`
   - Pre-computes all whale wallet transactions for the last 30 days
   - Reduces query costs by avoiding full blockchain scans
   - One-time setup that dramatically improves performance

4. **Transaction History Queries**:
   - Fetches USDC transfers from optimized demo table
   - Real blockchain data from Base network via BigQuery
   - Includes timestamps, amounts (properly converted from raw quantity)
   - Sorts by block timestamp (descending)
   - Applies wallet address and time-based filtering

5. **Data Enrichment**:
   - Converts raw amounts to human-readable USDC values (÷ 1,000,000)
   - Adds transaction direction indicators (incoming/outgoing)
   - Generates BaseScan URLs for blockchain exploration
   - Handles various timestamp formats for JavaScript compatibility

## 📈 Usage Examples

### Getting Started
1. **Install Dependencies**: Run `uv sync --group bigquery --group data`
2. **Authenticate**: Run `gcloud auth application-default login`
3. **Start the Server**: Run `uv run python portfolio_backend.py`
4. **Open Browser**: Navigate to `http://localhost:8080`
5. **Explore Wallets**: Click on any whale wallet in the left panel

### View Wallet Transactions
- **Real Blockchain Data**: Live USDC transfers from Base network via BigQuery
- **Transaction Details**: Hash, timestamp, amounts, from/to addresses, and gas estimates
- **BaseScan Links**: Click transaction hashes to view detailed info on Base blockchain explorer
- **Dynamic Loading**: Transactions are fetched from demo table when you select a wallet
- **Visual Indicators**: Green for incoming (+), red for outgoing (-) transactions
- **Large Amounts**: See million-dollar USDC transfers and bridge activities

### API Usage
Customize transaction queries programmatically:
```javascript
// Get last 7 days of transactions
fetch(`/api/transactions?address=${wallet}&days=7&limit=100`)

// Get last 100 transactions (any time period)
fetch(`/api/transactions?address=${wallet}&limit=100`)

// Get last 30 days with 50 transaction limit
fetch(`/api/transactions?address=${wallet}&days=30&limit=50`)
```

## 🛠️ Development

### Project Structure
```
whale-portfolio/
├── wallet_portfolio.html     # Frontend interface
├── portfolio_backend.py      # Python backend server
├── run.py                   # Convenient runner script
├── pyproject.toml           # Modern Python project configuration
├── uv.lock                  # Dependency lock file
├── .gitignore              # Git ignore patterns
└── README.md               # This file
```

### Available Commands

After setup, you can use these convenient commands:

```bash
# Using uv (recommended)
uv run python portfolio_backend.py  # Start the server
uv run pytest tests/                # Run tests
uv run black .                      # Format code
uv run ruff check .                 # Lint code

# Using Python scripts
python run.py                       # Start the server (uses uv internally)

# Using Make (Unix/Linux/Mac)
make help                          # Show all available commands
make run                           # Start the server
make test                          # Run tests
make lint                          # Check code quality
make format                        # Format code
make clean                         # Clean build artifacts
```

### Customization

**Add More Wallets**: Update the wallet list in `wallet_portfolio.html` (lines 261-319)
**Modify BigQuery Logic**: Edit the SQL queries in `BigQueryService` class
**Change Styling**: Update the CSS styles in `wallet_portfolio.html` (lines 7-250)
**Add Features**: Extend the backend API with new endpoints in `portfolio_backend.py`
**Configure Filtering**: Adjust bot detection and wallet filtering criteria
**Update Demo Table**: Modify the table creation query to include more data or different time ranges
**Add More Wallets**: Update the `whale_wallets` list in `BigQueryService` class

## 🔒 Security & Privacy

- **No Private Keys**: Only displays public blockchain data - never handles private keys
- **Read-Only Access**: Application only reads blockchain data, cannot execute transactions
- **Rate Limiting**: Built-in request throttling to prevent API abuse
- **CORS Headers**: Proper cross-origin request handling for web security
- **Local Hosting**: Runs locally on your machine - no data sent to external servers
- **Google Cloud Auth**: Uses secure OAuth2 flow for BigQuery authentication

## 🚀 Production Deployment

For production deployment, consider:

- **BigQuery Costs**: Monitor usage of the demo table and refresh periodically
- **Environment Variables**: Use `.env` files for Google Cloud project configuration
- **Process Management**: Use `systemd`, `supervisor`, or Docker for process management
- **Reverse Proxy**: Use nginx or Apache for HTTPS and load balancing
- **Monitoring**: Add logging and health check endpoints
- **Rate Limiting**: Implement proper API rate limiting for public access
- **Table Refresh**: Set up scheduled jobs to refresh the demo table with latest data

## 💾 BigQuery Setup

### Demo Table Details
- **Dataset**: `academic-oasis-237006.demo`
- **Table**: `demo_wallet_token_transfer_logs`
- **Data**: Pre-computed USDC transfers for top 10 whale wallets
- **Refresh**: Automatically created on first run, manually refreshable
- **Cost**: Significantly reduces BigQuery costs by avoiding full table scans

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Workflow
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Set up development environment: `uv sync --group dev`
4. Make your changes and test: `uv run pytest tests/`
5. Format code: `uv run black . && uv run ruff --fix .`
6. Commit changes: `git commit -m 'Add amazing feature'`
7. Push to branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

## ⚠️ Disclaimer

This application is for educational and informational purposes only. The wallet addresses and balances are derived from public blockchain data. Always verify information independently before making any financial decisions.

**Note**: This tool analyzes public blockchain data and should not be used as the sole basis for investment decisions. Cryptocurrency markets are highly volatile and risky.
