# AI Assistant Module for ETF Analytics Dashboard

import openai
from typing import Dict, List, Optional
import config


class AIAssistant:
    """AI-powered assistant for ETF analysis using OpenAI"""
    
    def __init__(self, api_key: str = config.OPENAI_API_KEY):
        self.api_key = api_key
        openai.api_key = api_key
        
    def get_etf_context(self, etf_data: Dict) -> str:
        """Prepare ETF context for AI"""
        try:
            info = etf_data.get('info', [{}])[0] if etf_data.get('info') else {}
            holdings = etf_data.get('holdings', [])
            sectors = etf_data.get('sector_weights', [])
            
            context = f"""
ETF Analysis Context:
- Name: {info.get('name', 'N/A')}
- Symbol: {info.get('symbol', 'N/A')}
- Expense Ratio: {info.get('expenseRatio', 0)}%
- Assets Under Management: ${info.get('assetsUnderManagement', 0) / 1e9:.2f}B
- Number of Holdings: {len(holdings)}
- Top Sector: {sectors[0]['sector'] if sectors else 'N/A'}
- Asset Class: {info.get('assetClass', 'N/A')}
- Inception Date: {info.get('inceptionDate', 'N/A')}
"""
            return context
        except Exception as e:
            return f"ETF: {etf_data.get('info', [{}])[0].get('symbol', 'Unknown')}"
    
    def ask_question(self, question: str, etf_data: Dict, conversation_history: List = None) -> str:
        """Ask AI a question about the ETF"""
        try:
            context = self.get_etf_context(etf_data)
            
            messages = [
                {
                    "role": "system",
                    "content": """You are an expert ETF analyst and financial advisor. 
                    Provide clear, concise, and actionable insights about ETFs. 
                    Use data to support your answers. Be professional but friendly.
                    Keep responses under 200 words unless asked for detailed analysis."""
                },
                {
                    "role": "user",
                    "content": f"{context}\n\nQuestion: {question}"
                }
            ]
            
            # Add conversation history if provided
            if conversation_history:
                messages = [messages[0]] + conversation_history + [messages[1]]
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",  
                messages=messages,
                max_tokens=300,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"AI Assistant Error: {str(e)}"
    
    def get_etf_summary(self, etf_data: Dict) -> str:
        """Get AI-generated summary of the ETF"""
        try:
            context = self.get_etf_context(etf_data)
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an ETF analyst. Provide a concise 3-sentence summary."
                    },
                    {
                        "role": "user",
                        "content": f"{context}\n\nProvide a brief summary of this ETF."
                    }
                ],
                max_tokens=150,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Unable to generate summary: {str(e)}"
    
    def get_investment_insights(self, etf_data: Dict) -> str:
        """Get AI-powered investment insights"""
        try:
            context = self.get_etf_context(etf_data)
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an investment advisor. Provide 3 key insights about this ETF."
                    },
                    {
                        "role": "user",
                        "content": f"{context}\n\nWhat are the key insights for investors?"
                    }
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Unable to generate insights: {str(e)}"
    
    def compare_etfs(self, question: str, etf_data: Dict) -> str:
        """Help compare this ETF with others"""
        try:
            context = self.get_etf_context(etf_data)
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an ETF comparison expert. Help users understand differences."
                    },
                    {
                        "role": "user",
                        "content": f"{context}\n\n{question}"
                    }
                ],
                max_tokens=250,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Unable to provide comparison: {str(e)}"
    
    def suggest_questions(self, etf_data: Dict) -> List[str]:
        """Suggest relevant questions users might want to ask"""
        try:
            info = etf_data.get('info', [{}])[0] if etf_data.get('info') else {}
            symbol = info.get('symbol', 'this ETF')
            
            suggestions = [
                f"What are the main risks of investing in {symbol}?",
                f"Is {symbol} suitable for long-term investing?",
                f"How does {symbol} compare to SPY?",
                f"What makes {symbol} unique?",
                f"Who should invest in {symbol}?",
                "What's the best way to use this ETF in my portfolio?"
            ]
            
            return suggestions
            
        except Exception:
            return [
                "What are the main risks of this ETF?",
                "Is this ETF suitable for beginners?",
                "How does this compare to similar ETFs?"
            ]


# Create singleton instance
ai_assistant = AIAssistant()

