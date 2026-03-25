from sqlalchemy import Column, Integer, String, DECIMAL, Date, Boolean, ForeignKey, Text
from .database import Base

class FinancialStatement(Base):
    __tablename__ = "financial_statements"
    
    statement_id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False)
    fiscal_year = Column(Integer, nullable=False)
    fiscal_quarter = Column(Integer, nullable=True)
    statement_type = Column(String(50), nullable=False)
    filing_date = Column(Date, nullable=False)
    report_url = Column(String(500))

class IncomeStatementLineItem(Base):
    __tablename__ = "income_statement_line_items"
    
    line_item_id = Column(Integer, primary_key=True, index=True)
    statement_id = Column(Integer, ForeignKey("financial_statements.statement_id"))
    line_item_name = Column(String(255), nullable=False)
    line_item_category = Column(String(100))
    amount_usd = Column(DECIMAL(15, 2), nullable=False)
    percentage_of_revenue = Column(DECIMAL(5, 2))
    notes = Column(Text)

class BalanceSheetItem(Base):
    __tablename__ = "balance_sheet_items"
    
    balance_item_id = Column(Integer, primary_key=True, index=True)
    statement_id = Column(Integer, ForeignKey("financial_statements.statement_id"))
    account_category = Column(String(100), nullable=False)
    account_name = Column(String(255), nullable=False)
    amount_usd = Column(DECIMAL(15, 2), nullable=False)
    is_debit = Column(Boolean, nullable=False)

class FinancialRatio(Base):
    __tablename__ = "financial_ratios"
    
    ratio_id = Column(Integer, primary_key=True, index=True)
    statement_id = Column(Integer, ForeignKey("financial_statements.statement_id"))
    ratio_name = Column(String(100), nullable=False)
    ratio_value = Column(DECIMAL(10, 4), nullable=False)
    industry_benchmark = Column(DECIMAL(10, 4))
    ratio_category = Column(String(50))

class QuarterlyRevenueBreakdown(Base):
    __tablename__ = "quarterly_revenue_breakdown"
    
    revenue_id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=False)
    fiscal_year = Column(Integer, nullable=False)
    fiscal_quarter = Column(Integer, nullable=False)
    segment_name = Column(String(100), nullable=False)
    revenue_usd = Column(DECIMAL(15, 2), nullable=False)
    yoy_growth_percent = Column(DECIMAL(5, 2))
    segment_margin_percent = Column(DECIMAL(5, 2))

class RiskDisclosure(Base):
    __tablename__ = "risk_disclosures"
    
    risk_id = Column(Integer, primary_key=True, index=True)
    statement_id = Column(Integer, ForeignKey("financial_statements.statement_id"))
    risk_category = Column(String(100), nullable=False)
    risk_title = Column(String(255), nullable=False)
    risk_description = Column(Text)
    severity_level = Column(String(20))
    first_disclosed_date = Column(Date)