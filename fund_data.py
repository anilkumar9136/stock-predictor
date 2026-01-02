"""
Curated database of top Indian mutual funds
Data includes historical returns, expense ratios, and fund details
"""

from typing import List, Dict

# Top Indian Mutual Funds Database
MUTUAL_FUNDS = {
    'equity_large_cap': [
        {
            'id': 'sbi_bluechip',
            'name': 'SBI Bluechip Fund',
            'category': 'Large Cap',
            'sub_category': 'Equity',
            'risk': 'Moderate',
            'returns_1y': 15.2,
            'returns_3y': 18.5,
            'returns_5y': 16.8,
            'expense_ratio': 0.65,
            'min_sip': 500,
            'aum': 35000,  # in crores
            'fund_manager': 'R. Srinivasan'
        },
        {
            'id': 'hdfc_top_100',
            'name': 'HDFC Top 100 Fund',
            'category': 'Large Cap',
            'sub_category': 'Equity',
            'risk': 'Moderate',
            'returns_1y': 14.8,
            'returns_3y': 17.9,
            'returns_5y': 16.2,
            'expense_ratio': 0.72,
            'min_sip': 500,
            'aum': 28000,
            'fund_manager': 'Chirag Setalvad'
        },
        {
            'id': 'icici_bluechip',
            'name': 'ICICI Prudential Bluechip Fund',
            'category': 'Large Cap',
            'sub_category': 'Equity',
            'risk': 'Moderate',
            'returns_1y': 16.1,
            'returns_3y': 19.2,
            'returns_5y': 17.5,
            'expense_ratio': 0.68,
            'min_sip': 100,
            'aum': 42000,
            'fund_manager': 'Ihab Dalwai'
        },
        {
            'id': 'axis_bluechip',
            'name': 'Axis Bluechip Fund',
            'category': 'Large Cap',
            'sub_category': 'Equity',
            'risk': 'Moderate',
            'returns_1y': 15.5,
            'returns_3y': 18.8,
            'returns_5y': 17.1,
            'expense_ratio': 0.58,
            'min_sip': 500,
            'aum': 31000,
            'fund_manager': 'Shreyash Devalkar'
        },
    ],
    
    'equity_mid_cap': [
        {
            'id': 'axis_midcap',
            'name': 'Axis Midcap Fund',
            'category': 'Mid Cap',
            'sub_category': 'Equity',
            'risk': 'High',
            'returns_1y': 22.5,
            'returns_3y': 25.8,
            'returns_5y': 21.2,
            'expense_ratio': 0.75,
            'min_sip': 500,
            'aum': 18000,
            'fund_manager': 'Shreyash Devalkar'
        },
        {
            'id': 'hdfc_mid_cap',
            'name': 'HDFC Mid-Cap Opportunities Fund',
            'category': 'Mid Cap',
            'sub_category': 'Equity',
            'risk': 'High',
            'returns_1y': 21.8,
            'returns_3y': 24.5,
            'returns_5y': 20.5,
            'expense_ratio': 0.82,
            'min_sip': 300,
            'aum': 52000,
            'fund_manager': 'Chirag Setalvad'
        },
    ],
    
    'debt': [
        {
            'id': 'hdfc_corporate_bond',
            'name': 'HDFC Corporate Bond Fund',
            'category': 'Corporate Bond',
            'sub_category': 'Debt',
            'risk': 'Low',
            'returns_1y': 7.2,
            'returns_3y': 7.8,
            'returns_5y': 8.1,
            'expense_ratio': 0.42,
            'min_sip': 100,
            'aum': 22000,
            'fund_manager': 'Anil Bamboli'
        },
        {
            'id': 'icici_bond',
            'name': 'ICICI Prudential Bond Fund',
            'category': 'Corporate Bond',
            'sub_category': 'Debt',
            'risk': 'Low',
            'returns_1y': 6.9,
            'returns_3y': 7.5,
            'returns_5y': 7.9,
            'expense_ratio': 0.48,
            'min_sip': 100,
            'aum': 15000,
            'fund_manager': 'Manish Banthia'
        },
        {
            'id': 'sbi_magnum_income',
            'name': 'SBI Magnum Income Fund',
            'category': 'Medium Duration',
            'sub_category': 'Debt',
            'risk': 'Low',
            'returns_1y': 7.5,
            'returns_3y': 8.2,
            'returns_5y': 8.5,
            'expense_ratio': 0.55,
            'min_sip': 500,
            'aum': 8500,
            'fund_manager': 'Dinesh Ahuja'
        },
    ],
    
    'hybrid': [
        {
            'id': 'hdfc_balanced_advantage',
            'name': 'HDFC Balanced Advantage Fund',
            'category': 'Balanced Hybrid',
            'sub_category': 'Hybrid',
            'risk': 'Moderate',
            'returns_1y': 12.5,
            'returns_3y': 14.8,
            'returns_5y': 13.5,
            'expense_ratio': 0.68,
            'min_sip': 100,
            'aum': 58000,
            'fund_manager': 'Prashant Jain'
        },
        {
            'id': 'sbi_equity_hybrid',
            'name': 'SBI Equity Hybrid Fund',
            'category': 'Aggressive Hybrid',
            'sub_category': 'Hybrid',
            'risk': 'Moderate',
            'returns_1y': 13.2,
            'returns_3y': 15.5,
            'returns_5y': 14.1,
            'expense_ratio': 0.72,
            'min_sip': 500,
            'aum': 24000,
            'fund_manager': 'R. Srinivasan'
        },
        {
            'id': 'icici_prudential_equity_hybrid',
            'name': 'ICICI Prudential Equity & Debt Fund',
            'category': 'Aggressive Hybrid',
            'sub_category': 'Hybrid',
            'risk': 'Moderate',
            'returns_1y': 12.8,
            'returns_3y': 15.2,
            'returns_5y': 13.8,
            'expense_ratio': 0.75,
            'min_sip': 100,
            'aum': 32000,
            'fund_manager': 'Manish Banthia'
        },
    ],
    
    'index': [
        {
            'id': 'hdfc_index_nifty50',
            'name': 'HDFC Index Fund - Nifty 50 Plan',
            'category': 'Index Fund',
            'sub_category': 'Equity',
            'risk': 'Moderate',
            'returns_1y': 14.2,
            'returns_3y': 16.5,
            'returns_5y': 15.8,
            'expense_ratio': 0.20,
            'min_sip': 100,
            'aum': 12000,
            'fund_manager': 'Passive Fund'
        },
        {
            'id': 'sbi_nifty_index',
            'name': 'SBI Nifty Index Fund',
            'category': 'Index Fund',
            'sub_category': 'Equity',
            'risk': 'Moderate',
            'returns_1y': 14.0,
            'returns_3y': 16.3,
            'returns_5y': 15.6,
            'expense_ratio': 0.22,
            'min_sip': 500,
            'aum': 8000,
            'fund_manager': 'Passive Fund'
        },
    ]
}


def get_all_funds() -> List[Dict]:
    """Get all mutual funds as a flat list"""
    all_funds = []
    for category_funds in MUTUAL_FUNDS.values():
        all_funds.extend(category_funds)
    return all_funds


def get_funds_by_risk(risk_profile: str, horizon: str) -> List[Dict]:
    """
    Get funds suitable for a given risk profile and investment horizon
    
    Args:
        risk_profile: 'Conservative', 'Moderate', or 'Aggressive'
        horizon: 'Short', 'Medium', or 'Long'
    
    Returns:
        List of suitable funds
    """
    all_funds = get_all_funds()
    suitable_funds = []
    
    for fund in all_funds:
        # Risk-based filtering
        if risk_profile == 'Conservative':
            if fund['risk'] in ['Low', 'Moderate'] and fund['sub_category'] in ['Debt', 'Hybrid']:
                suitable_funds.append(fund)
        
        elif risk_profile == 'Moderate':
            if fund['risk'] in ['Low', 'Moderate']:
                suitable_funds.append(fund)
        
        elif risk_profile == 'Aggressive':
            if fund['sub_category'] in ['Equity', 'Hybrid']:
                suitable_funds.append(fund)
    
    return suitable_funds


def get_fund_by_id(fund_id: str) -> Dict:
    """Get a specific fund by ID"""
    all_funds = get_all_funds()
    for fund in all_funds:
        if fund['id'] == fund_id:
            return fund
    return None


if __name__ == "__main__":
    # Test the database
    print(f"Total funds in database: {len(get_all_funds())}")
    print(f"\nConservative funds: {len(get_funds_by_risk('Conservative', 'Long'))}")
    print(f"Moderate funds: {len(get_funds_by_risk('Moderate', 'Medium'))}")
    print(f"Aggressive funds: {len(get_funds_by_risk('Aggressive', 'Long'))}")
