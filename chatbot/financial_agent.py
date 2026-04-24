from langchain.agents import Tool, initialize_agent, AgentType
from langchain.callbacks.base import BaseCallbackHandler
from langchain_google_genai import ChatGoogleGenerativeAI
from database.models import get_db, Transaction
from rag.vector_store import FinancialRAG
from visualization.chart_generator import ChartGenerator
from config import config


class StepPrinter(BaseCallbackHandler):
    """Prints every agent step to the terminal in a readable format."""

    def on_llm_start(self, serialized, prompts, **kwargs):
        print("\n" + "="*60)
        print("🤖 LLM THINKING...")
        print("="*60)

    def on_llm_end(self, response, **kwargs):
        text = response.generations[0][0].text if response.generations else ""
        if text.strip():
            print(f"💭 LLM Output:\n{text.strip()}")

    def on_tool_start(self, serialized, input_str, **kwargs):
        tool_name = serialized.get("name", "unknown")
        print(f"\n🔧 TOOL CALL: {tool_name}")
        print(f"   Input: {input_str}")

    def on_tool_end(self, output, **kwargs):
        # Truncate long outputs for readability
        preview = output[:300] + "..." if len(output) > 300 else output
        print(f"   Result: {preview}")

    def on_agent_action(self, action, **kwargs):
        print(f"\n⚡ ACTION: {action.tool}")
        print(f"   Input: {action.tool_input}")

    def on_agent_finish(self, finish, **kwargs):
        print("\n" + "="*60)
        print("✅ FINAL ANSWER:")
        print(finish.return_values.get("output", ""))
        print("="*60 + "\n")


class FinancialChatbot:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model=config.GEMINI_MODEL,
            google_api_key=config.GEMINI_API_KEY,
            temperature=0.1,
        )
        self.rag = FinancialRAG()
        self.chart_generator = ChartGenerator()
        self.tools = self._create_tools()
        self.agent = self._create_agent()

    def _create_tools(self):
        return [
            Tool(
                name="query_transactions",
                description=(
                    "Query transaction data from the database. Use this to get spending history, "
                    "totals by category, merchant breakdown, or recent transactions."
                ),
                func=self._query_transactions,
            ),
            Tool(
                name="get_compliance_info",
                description="Get financial compliance and regulatory information using RAG.",
                func=self._get_compliance_info,
            ),
            Tool(
                name="create_visualization",
                description=(
                    "Create charts and visualizations for financial data. "
                    "Specify what you want to visualize e.g. 'spending by category', 'trend over time'."
                ),
                func=self._create_visualization,
            ),
        ]

    def _query_transactions(self, query: str) -> str:
        """Query transaction data from the transactions table"""
        print(f"\n📊 Querying transactions database...")
        db = next(get_db())
        try:
            transactions = db.query(Transaction).limit(50).all()
            if not transactions:
                return "No transaction data found."

            data = [
                {
                    "id": str(t.id),
                    "user_id": t.user_id,
                    "account_id": t.account_id,
                    "date": str(t.date),
                    "amount": t.amount,
                    "currency": t.currency,
                    "type": t.type,
                    "merchant": t.merchant,
                    "category": t.category,
                    "payment_method": t.payment_method,
                    "notes": t.notes,
                }
                for t in transactions
            ]

            # Compute summary stats
            total_debit = sum(t["amount"] for t in data if t["type"] == "debit")
            total_credit = sum(t["amount"] for t in data if t["type"] == "credit")
            categories = {}
            for t in data:
                if t["type"] == "debit":
                    categories[t["category"]] = categories.get(t["category"], 0) + t["amount"]

            summary = {
                "total_transactions": len(data),
                "total_debit": round(total_debit, 2),
                "total_credit": round(total_credit, 2),
                "spending_by_category": {k: round(v, 2) for k, v in categories.items()},
                "recent_transactions": data[:10],
            }

            print(f"   Found {len(data)} transactions | Debit: {round(total_debit,2)} | Credit: {round(total_credit,2)}")
            return str(summary)
        finally:
            db.close()

    def _get_compliance_info(self, query: str) -> str:
        """Get compliance information using RAG"""
        print(f"\n📚 Searching compliance knowledge base for: '{query}'")
        results = self.rag.search_similar(query, n_results=2)
        if not results:
            print("   No compliance results found.")
            return "No relevant compliance information found."

        print(f"   Found {len(results)} compliance document(s).")
        return str([
            {"content": r["content"], "source": r["metadata"].get("source", "Unknown")}
            for r in results
        ])

    def _create_visualization(self, request: str) -> str:
        """Create visualizations based on request"""
        print(f"\n📈 Generating chart for: '{request}'")
        try:
            chart_html = self.chart_generator.create_chart_from_request(request)
            print("   Chart generated successfully.")
            return f"CHART_HTML:{chart_html}"
        except Exception as e:
            print(f"   Chart generation failed: {e}")
            return f"Error creating visualization: {str(e)}"

    def _create_agent(self):
        return initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            verbose=True,
            handle_parsing_errors=True,
            callbacks=[StepPrinter()],
        )

    def chat(self, message: str, chat_history: list = None) -> str:
        """Main chat interface"""
        print("\n" + "="*60)
        print(f"👤 USER: {message[:200]}{'...' if len(message) > 200 else ''}")
        print("="*60)

        # Detect if the message contains attached file content
        has_file = "--- Attached File Content ---" in message

        system_context = (
            "You are a financial advisor chatbot. You have access to these tools:\n"
            "- query_transactions: fetch live data from the PostgreSQL transactions database\n"
            "- get_compliance_info: retrieve financial compliance and regulatory information\n"
            "- create_visualization: generate interactive charts\n\n"
            "IMPORTANT RULES:\n"
            "1. If the user's message contains '--- Attached File Content ---', that section is the "
            "full parsed content of a file they uploaded. READ and ANSWER from that content directly. "
            "Do NOT say you cannot read files — the file has already been parsed and is in the message.\n"
            "2. Only call tools when the question requires live database data, compliance lookup, or a chart.\n"
            "3. Always provide compliant, accurate financial information with relevant disclaimers.\n"
        )

        enhanced_message = f"{system_context}\n\nUser message:\n{message}"

        try:
            result = self.agent.run(enhanced_message)
            return result
        except Exception as e:
            print(f"\n❌ Error: {e}")
            return f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question."
