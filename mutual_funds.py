"""
Mutual Funds Calculator and Analysis Module
Provides SIP calculator, lump sum calculator, and fund recommendations
"""

import math
from typing import Dict, List, Tuple

class MutualFundsCalculator:
    """Calculator for mutual fund investments"""
    
    @staticmethod
    def calculate_sip(monthly_amount: float, years: int, expected_return_rate: float) -> Dict:
        """
        Calculate SIP (Systematic Investment Plan) returns
        
        Args:
            monthly_amount: Monthly investment amount in INR
            years: Investment period in years
            expected_return_rate: Expected annual return rate (e.g., 12 for 12%)
            
        Returns:
            Dictionary with investment details
        """
        months = years * 12
        monthly_rate = expected_return_rate / 12 / 100
        
        # SIP Future Value Formula: FV = P × ((1 + r)^n - 1) / r) × (1 + r)
        if monthly_rate == 0:
            future_value = monthly_amount * months
        else:
            future_value = monthly_amount * (
                ((math.pow(1 + monthly_rate, months) - 1) / monthly_rate) * (1 + monthly_rate)
            )
        
        total_invested = monthly_amount * months
        returns = future_value - total_invested
        
        return {
            'monthly_amount': monthly_amount,
            'years': years,
            'months': months,
            'expected_return_rate': expected_return_rate,
            'total_invested': round(total_invested, 2),
            'expected_returns': round(returns, 2),
            'future_value': round(future_value, 2)
        }
    
    @staticmethod
    def calculate_lumpsum(principal: float, years: int, expected_return_rate: float) -> Dict:
        """
        Calculate lump sum investment returns
        
        Args:
            principal: One-time investment amount in INR
            years: Investment period in years
            expected_return_rate: Expected annual return rate (e.g., 12 for 12%)
            
        Returns:
            Dictionary with investment details
        """
        # Compound Interest Formula: A = P(1 + r/n)^(nt)
        # For annual compounding: A = P(1 + r)^t
        rate = expected_return_rate / 100
        future_value = principal * math.pow(1 + rate, years)
        returns = future_value - principal
        
        return {
            'principal': principal,
            'years': years,
            'expected_return_rate': expected_return_rate,
            'total_invested': round(principal, 2),
            'expected_returns': round(returns, 2),
            'future_value': round(future_value, 2)
        }
    
    @staticmethod
    def get_fund_recommendations(
        risk_profile: str,
        goal: str,
        horizon: str,
        amount: float
    ) -> List[Dict]:
        """
        Get personalized mutual fund recommendations
        
        Args:
            risk_profile: 'Conservative', 'Moderate', or 'Aggressive'
            goal: Investment goal (e.g., 'Retirement', 'Wealth Creation')
            horizon: 'Short' (<3 years), 'Medium' (3-7 years), 'Long' (>7 years)
            amount: Investment amount
            
        Returns:
            List of recommended funds with scores
        """
        import sys
        import os
        # Add src to path if not already there
        src_path = os.path.dirname(os.path.abspath(__file__))
        if src_path not in sys.path:
            sys.path.append(src_path)
        
        from fund_data import get_funds_by_risk
        
        # Get funds matching risk profile
        suitable_funds = get_funds_by_risk(risk_profile, horizon)
        
        # Score and rank funds
        scored_funds = []
        for fund in suitable_funds:
            score = MutualFundsCalculator._calculate_fund_score(fund, risk_profile, horizon)
            fund_with_score = fund.copy()
            fund_with_score['score'] = score
            fund_with_score['recommendation_reason'] = MutualFundsCalculator._get_recommendation_reason(
                fund, risk_profile, goal, horizon
            )
            scored_funds.append(fund_with_score)
        
        # Sort by score and return top 5
        scored_funds.sort(key=lambda x: x['score'], reverse=True)
        return scored_funds[:5]
    
    @staticmethod
    def _calculate_fund_score(fund: Dict, risk_profile: str, horizon: str) -> float:
        """Calculate fund score based on multiple criteria"""
        score = 0.0
        
        # Historical returns (40% weight)
        if horizon == 'Long':
            returns_score = fund.get('returns_5y', 0) * 0.4
        elif horizon == 'Medium':
            returns_score = fund.get('returns_3y', 0) * 0.4
        else:
            returns_score = fund.get('returns_1y', 0) * 0.4
        score += returns_score
        
        # Expense ratio (20% weight) - lower is better
        expense_score = (2.0 - fund.get('expense_ratio', 1.0)) * 10 * 0.2
        score += max(0, expense_score)
        
        # Risk match (20% weight)
        risk_match_score = 0
        if risk_profile == 'Conservative' and fund.get('risk') == 'Low':
            risk_match_score = 20
        elif risk_profile == 'Moderate' and fund.get('risk') in ['Low', 'Moderate']:
            risk_match_score = 15
        elif risk_profile == 'Aggressive' and fund.get('risk') in ['Moderate', 'High']:
            risk_match_score = 20
        score += risk_match_score * 0.2
        
        # Fund size/stability (20% weight)
        aum_score = min(fund.get('aum', 1000), 10000) / 10000 * 20 * 0.2
        score += aum_score
        
        return round(score, 2)
    
    @staticmethod
    def optimize_portfolio(amount: float, risk_profile: str = 'Moderate') -> Dict:
        """
        Create optimized diversified portfolio for maximum ROI
        
        Args:
            amount: Total investment amount
            risk_profile: 'Conservative', 'Moderate', or 'Aggressive'
            
        Returns:
            Dictionary with portfolio allocation and expected returns
        """
        import sys
        import os
        src_path = os.path.dirname(os.path.abspath(__file__))
        if src_path not in sys.path:
            sys.path.append(src_path)
        
        from fund_data import get_all_funds
        
        # Define allocation strategy based on risk profile
        if risk_profile == 'Conservative':
            allocation_strategy = {
                'debt': 0.60,      # 60% in debt funds
                'hybrid': 0.30,    # 30% in hybrid funds
                'equity': 0.10     # 10% in equity funds
            }
            expected_return = 9.5  # Conservative expected return
        elif risk_profile == 'Aggressive':
            allocation_strategy = {
                'equity': 0.70,    # 70% in equity funds
                'hybrid': 0.20,    # 20% in hybrid funds
                'debt': 0.10       # 10% in debt funds
            }
            expected_return = 14.5  # Aggressive expected return
        else:  # Moderate
            allocation_strategy = {
                'equity': 0.50,    # 50% in equity funds
                'hybrid': 0.30,    # 30% in hybrid funds
                'debt': 0.20       # 20% in debt funds
            }
            expected_return = 12.0  # Moderate expected return
        
        # Get all funds and categorize
        all_funds = get_all_funds()
        
        # Select best funds from each category
        equity_funds = [f for f in all_funds if f['sub_category'] == 'Equity']
        debt_funds = [f for f in all_funds if f['sub_category'] == 'Debt']
        hybrid_funds = [f for f in all_funds if f['sub_category'] == 'Hybrid']
        
        # Sort by 5-year returns
        equity_funds.sort(key=lambda x: x.get('returns_5y', 0), reverse=True)
        debt_funds.sort(key=lambda x: x.get('returns_5y', 0), reverse=True)
        hybrid_funds.sort(key=lambda x: x.get('returns_5y', 0), reverse=True)
        
        # Build portfolio
        portfolio = []
        
        # Allocate to equity funds
        if allocation_strategy['equity'] > 0 and equity_funds:
            equity_amount = amount * allocation_strategy['equity']
            # Split equity allocation across top 2 funds
            num_equity = min(2, len(equity_funds))
            per_fund = equity_amount / num_equity
            for i in range(num_equity):
                fund = equity_funds[i].copy()
                fund['allocated_amount'] = round(per_fund, 2)
                fund['allocation_percent'] = round(allocation_strategy['equity'] / num_equity * 100, 1)
                portfolio.append(fund)
        
        # Allocate to hybrid funds
        if allocation_strategy['hybrid'] > 0 and hybrid_funds:
            hybrid_amount = amount * allocation_strategy['hybrid']
            # Use top hybrid fund
            fund = hybrid_funds[0].copy()
            fund['allocated_amount'] = round(hybrid_amount, 2)
            fund['allocation_percent'] = round(allocation_strategy['hybrid'] * 100, 1)
            portfolio.append(fund)
        
        # Allocate to debt funds
        if allocation_strategy['debt'] > 0 and debt_funds:
            debt_amount = amount * allocation_strategy['debt']
            # Use top debt fund
            fund = debt_funds[0].copy()
            fund['allocated_amount'] = round(debt_amount, 2)
            fund['allocation_percent'] = round(allocation_strategy['debt'] * 100, 1)
            portfolio.append(fund)
        
        # Calculate expected returns (5 years)
        future_value_5y = amount * math.pow(1 + expected_return/100, 5)
        expected_returns_5y = future_value_5y - amount
        
        # Calculate expected returns (10 years)
        future_value_10y = amount * math.pow(1 + expected_return/100, 10)
        expected_returns_10y = future_value_10y - amount
        
        return {
            'total_amount': amount,
            'risk_profile': risk_profile,
            'expected_annual_return': expected_return,
            'portfolio': portfolio,
            'num_funds': len(portfolio),
            'allocation_strategy': allocation_strategy,
            'projections': {
                '5_years': {
                    'future_value': round(future_value_5y, 2),
                    'returns': round(expected_returns_5y, 2),
                    'total_return_percent': round((expected_returns_5y / amount) * 100, 2)
                },
                '10_years': {
                    'future_value': round(future_value_10y, 2),
                    'returns': round(expected_returns_10y, 2),
                    'total_return_percent': round((expected_returns_10y / amount) * 100, 2)
                }
            }
        }
    
    @staticmethod
    def _get_recommendation_reason(fund: Dict, risk_profile: str, goal: str, horizon: str) -> str:
        """Generate recommendation reason"""
        reasons = []
        
        if horizon == 'Long' and fund.get('returns_5y', 0) > 12:
            reasons.append(f"Strong 5-year returns of {fund.get('returns_5y')}%")
        elif horizon == 'Medium' and fund.get('returns_3y', 0) > 12:
            reasons.append(f"Consistent 3-year returns of {fund.get('returns_3y')}%")
        
        if fund.get('expense_ratio', 1.0) < 1.0:
            reasons.append(f"Low expense ratio of {fund.get('expense_ratio')}%")
        
        if fund.get('risk') == 'Low' and risk_profile == 'Conservative':
            reasons.append("Matches your conservative risk profile")
        
        if fund.get('category') in ['Large Cap', 'Debt'] and goal == 'Retirement':
            reasons.append("Suitable for retirement planning")
        
        return "; ".join(reasons) if reasons else "Good overall performance"


if __name__ == "__main__":
    # Test SIP calculator
    print("SIP Calculator Test:")
    sip_result = MutualFundsCalculator.calculate_sip(5000, 10, 12)
    print(f"Monthly: ₹{sip_result['monthly_amount']:,.0f}")
    print(f"Total Invested: ₹{sip_result['total_invested']:,.0f}")
    print(f"Expected Returns: ₹{sip_result['expected_returns']:,.0f}")
    print(f"Future Value: ₹{sip_result['future_value']:,.0f}")
    
    print("\n" + "="*50 + "\n")
    
    # Test Lump Sum calculator
    print("Lump Sum Calculator Test:")
    lumpsum_result = MutualFundsCalculator.calculate_lumpsum(100000, 10, 12)
    print(f"Principal: ₹{lumpsum_result['principal']:,.0f}")
    print(f"Expected Returns: ₹{lumpsum_result['expected_returns']:,.0f}")
    print(f"Future Value: ₹{lumpsum_result['future_value']:,.0f}")
