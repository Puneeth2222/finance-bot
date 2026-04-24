import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from database.models import get_db, Transaction


class ChartGenerator:

    def create_chart_from_request(self, request: str) -> str:
        """Parse request and route to the appropriate chart"""
        r = request.lower()
        if "trend" in r or "time" in r or "daily" in r or "monthly" in r:
            return self._create_trend_chart()
        elif "merchant" in r:
            return self._create_merchant_chart()
        elif "payment" in r:
            return self._create_payment_method_chart()
        else:
            # Default: spending by category
            return self._create_category_chart()

    # ------------------------------------------------------------------
    # Data helpers
    # ------------------------------------------------------------------

    def _load_transactions(self) -> pd.DataFrame:
        """Load all transactions from the database into a DataFrame"""
        db = next(get_db())
        try:
            rows = db.query(Transaction).all()
            if not rows:
                return pd.DataFrame()
            return pd.DataFrame([
                {
                    "date": t.date,
                    "amount": t.amount,
                    "currency": t.currency,
                    "type": t.type,
                    "merchant": t.merchant,
                    "category": t.category,
                    "payment_method": t.payment_method,
                    "account_id": t.account_id,
                }
                for t in rows
            ])
        finally:
            db.close()

    def _debits(self, df: pd.DataFrame) -> pd.DataFrame:
        return df[df["type"] == "debit"].copy()

    # ------------------------------------------------------------------
    # Chart builders
    # ------------------------------------------------------------------

    def _create_category_chart(self) -> str:
        df = self._load_transactions()
        if df.empty:
            return self._sample_category_chart()

        debits = self._debits(df)
        if debits.empty:
            return self._sample_category_chart()

        grouped = debits.groupby("category")["amount"].sum().reset_index()
        grouped.columns = ["Category", "Amount (INR)"]

        fig = px.bar(
            grouped,
            x="Category",
            y="Amount (INR)",
            title="Spending by Category",
            color="Category",
        )
        fig.update_layout(xaxis_tickangle=-45, height=500, showlegend=False)
        return fig.to_html(include_plotlyjs="cdn")

    def _create_trend_chart(self) -> str:
        df = self._load_transactions()
        if df.empty:
            return self._sample_trend_chart()

        debits = self._debits(df)
        if debits.empty:
            return self._sample_trend_chart()

        debits["date"] = pd.to_datetime(debits["date"])
        daily = debits.groupby(debits["date"].dt.date)["amount"].sum().reset_index()
        daily.columns = ["Date", "Amount (INR)"]

        fig = px.line(
            daily,
            x="Date",
            y="Amount (INR)",
            title="Daily Spending Trend",
            markers=True,
        )
        fig.update_layout(height=500)
        return fig.to_html(include_plotlyjs="cdn")

    def _create_merchant_chart(self) -> str:
        df = self._load_transactions()
        if df.empty:
            return self._sample_category_chart()

        debits = self._debits(df)
        if debits.empty:
            return self._sample_category_chart()

        grouped = (
            debits.groupby("merchant")["amount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )
        grouped.columns = ["Merchant", "Amount (INR)"]

        fig = px.bar(
            grouped,
            x="Amount (INR)",
            y="Merchant",
            orientation="h",
            title="Top 10 Merchants by Spending",
            color="Amount (INR)",
        )
        fig.update_layout(height=500, yaxis={"categoryorder": "total ascending"})
        return fig.to_html(include_plotlyjs="cdn")

    def _create_payment_method_chart(self) -> str:
        df = self._load_transactions()
        if df.empty:
            return self._sample_category_chart()

        debits = self._debits(df)
        if debits.empty:
            return self._sample_category_chart()

        grouped = debits.groupby("payment_method")["amount"].sum().reset_index()
        grouped.columns = ["Payment Method", "Amount (INR)"]

        fig = px.pie(
            grouped,
            values="Amount (INR)",
            names="Payment Method",
            title="Spending by Payment Method",
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(height=500)
        return fig.to_html(include_plotlyjs="cdn")

    # ------------------------------------------------------------------
    # Fallback sample charts (when DB is empty)
    # ------------------------------------------------------------------

    def _sample_category_chart(self) -> str:
        data = pd.DataFrame({
            "Category": ["Transport", "Food", "Shopping", "Utilities", "Entertainment"],
            "Amount (INR)": [3500, 2800, 4200, 1500, 900],
        })
        fig = px.bar(data, x="Category", y="Amount (INR)",
                     title="Sample Spending by Category (no data)", color="Category")
        fig.update_layout(height=500, showlegend=False)
        return fig.to_html(include_plotlyjs="cdn")

    def _sample_trend_chart(self) -> str:
        dates = pd.date_range("2025-01-01", periods=30, freq="D")
        amounts = [500 + i * 30 + (i % 5) * 100 for i in range(30)]
        fig = px.line(x=dates, y=amounts, title="Sample Daily Spending Trend (no data)",
                      labels={"x": "Date", "y": "Amount (INR)"}, markers=True)
        fig.update_layout(height=500)
        return fig.to_html(include_plotlyjs="cdn")
