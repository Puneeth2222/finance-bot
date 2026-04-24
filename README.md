# Financial Chatbot with RAG and Visualization

A comprehensive financial chatbot that integrates PostgreSQL database queries, RAG (Retrieval-Augmented Generation) for compliance information, and interactive visualizations using Google's Gemini AI.

## Features

- **PostgreSQL Integration**: Query transaction, account, and investment data
- **RAG System**: Compliance and regulatory information retrieval using ChromaDB
- **Interactive Visualizations**: Charts and graphs using Plotly
- **Financial Compliance**: Grounded responses with regulatory compliance
- **Google Gemini AI**: Powered by Gemini 2.5 Flash model
- **RESTful API**: FastAPI backend for easy integration
- **Web Interface**: Streamlit frontend for user interaction

## Project Structure

```
financial_chatbot/
├── api/
│   └── main.py              # FastAPI application
├── chatbot/
│   └── financial_agent.py   # Main chatbot logic with LangChain
├── database/
│   ├── models.py           # SQLAlchemy models
│   └── sample_data.py      # Sample data generator
├── rag/
│   └── vector_store.py     # ChromaDB vector store for compliance
├── visualization/
│   └── chart_generator.py  # Plotly chart generation
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── streamlit_app.py       # Streamlit web interface
└── .env.example           # Environment variables template
```

## Setup Instructions

### 1. Environment Setup

```bash
# Clone or create the project directory
cd financial_chatbot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Your database is already set up at: TransactionsDB on 127.0.0.1

# Set up environment variables
cp .env.example .env
# Edit .env with your Gemini API key (already configured for your database)
```

### 3. Initialize Database

```python
# Run to create tables and sample data
python database/sample_data.py
```

### 4. Run the Application

```bash
# Start the API server
python api/main.py

# In another terminal, start the Streamlit app
streamlit run streamlit_app.py
```

## Usage Examples

### Chat Queries

- "Show me my spending by category"
- "What's my account balance distribution?"
- "Create a chart of my investment portfolio"
- "What are the compliance requirements for investment advice?"
- "Show me my spending trend over time"

### API Endpoints

- `POST /chat` - Main chat interface
- `GET /health` - Health check
- `POST /add_compliance_doc` - Add compliance documents

## Configuration

### Environment Variables

```env
DB_URI=postgresql+psycopg2://postgres:root@127.0.0.1:5432/TransactionsDB
GEMINI_MODEL=gemini-2.5-flash
GEMINI_API_KEY=your_gemini_api_key_here
CHROMA_PERSIST_DIRECTORY=./chroma_db
```

### Database Models

- **Transaction**: Financial transactions with categories
- **Account**: User accounts with balances
- **Investment**: Investment portfolio data

### RAG System

The system includes pre-loaded compliance information:
- SEC regulations
- FINRA rules
- Fiduciary standards
- Risk disclosure requirements

## Compliance Features

- Automatic compliance checking for financial advice
- Regulatory information retrieval
- Risk disclosure integration
- Suitable investment recommendations

## Visualization Types

- Spending by category (bar chart)
- Account balance distribution (pie chart)
- Investment portfolio breakdown (pie chart)
- Spending trends over time (line chart)

## Development

### Adding New Chart Types

1. Add method to `ChartGenerator` class
2. Update `chart_types` dictionary
3. Implement chart logic with Plotly

### Adding Compliance Documents

```python
# Via API
POST /add_compliance_doc
{
    "content": "Compliance rule text",
    "source": "Regulation source",
    "doc_type": "compliance"
}
```

### Extending Database Schema

1. Update models in `database/models.py`
2. Create migration scripts
3. Update sample data generator

## Security Considerations

- Environment variables for sensitive data
- Database connection security
- API rate limiting (implement as needed)
- Input validation and sanitization

## Troubleshooting

### Common Issues

1. **Database Connection**: Check PostgreSQL service and credentials
2. **OpenAI API**: Verify API key and quota
3. **ChromaDB**: Ensure write permissions for vector store directory
4. **Port Conflicts**: Change ports in configuration if needed

### Logs

- API logs: Check FastAPI console output
- Database logs: Check PostgreSQL logs
- Vector store: ChromaDB creates local logs

## License

MIT License - See LICENSE file for details