"""
AI Agent - Intelligent Router and Executor
Routes queries to appropriate tools and synthesizes responses
"""
import json
from typing import Dict, List, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from config import GOOGLE_API_KEY, LLM_MODEL, TEMPERATURE
from tool_rag import GlobalMartRAG
from tool_calculator import Calculator
from tool_wikipedia import WikipediaSearch


class AIAgent:
    """Intelligent agent that routes queries to appropriate tools"""
    
    def __init__(self):
        """Initialize the agent with all tools and LLM"""
        # Initialize LLM
        self.llm = ChatGoogleGenerativeAI(
            model=LLM_MODEL,
            google_api_key=GOOGLE_API_KEY,
            temperature=TEMPERATURE
        )
        
        # Initialize tools
        self.rag_tool = GlobalMartRAG()
        self.calc_tool = Calculator()
        self.wiki_tool = WikipediaSearch()
        
        # Tool definitions
        self.tools = {
            "globalmart_rag": {
                "name": "GlobalMart RAG",
                "description": "Use this for questions about GlobalMart policies, services, shipping, returns, customer service, payment methods, store hours, warranties, or any company-specific information.",
                "function": self.rag_tool.query
            },
            "calculator": {
                "name": "Calculator",
                "description": "Use this for mathematical calculations, arithmetic operations, percentages, or any numerical computations.",
                "function": self.calc_tool.query
            },
            "wikipedia": {
                "name": "Wikipedia Search",
                "description": "Use this for general knowledge questions, facts about people, places, concepts, historical events, or any information not specific to GlobalMart.",
                "function": self.wiki_tool.query
            }
        }
        
        print("✓ AI Agent initialized with all tools")
    
    def _create_router_prompt(self, query: str) -> str:
        """Create prompt for the router LLM"""
        tools_description = "\n".join([
            f"- {tool_id}: {tool['description']}"
            for tool_id, tool in self.tools.items()
        ])
        
        prompt = f"""You are an intelligent agent router. Analyze the user's query and determine which tool(s) to use.

Available Tools:
{tools_description}

User Query: {query}

Instructions:
1. Analyze what the query is asking for
2. Determine if it needs one or multiple tools
3. For each tool needed, specify what to ask it

Respond in JSON format with this structure:
{{
    "analysis": "Brief analysis of the query",
    "tool_calls": [
        {{
            "tool": "tool_id",
            "input": "specific question or expression for this tool",
            "reasoning": "why this tool is needed"
        }}
    ]
}}

Important:
- Use "globalmart_rag" for company-specific questions
- Use "calculator" for any math calculations
- Use "wikipedia" for general knowledge
- You can use multiple tools if the query needs information from different sources
- Be specific with the input for each tool

Respond with ONLY the JSON, no additional text."""

        return prompt
    
    def _route_query(self, query: str) -> Dict[str, Any]:
        """
        Route the query to appropriate tools using LLM
        
        Args:
            query: User's question
            
        Returns:
            Dictionary with tool routing decisions
        """
        prompt = self._create_router_prompt(query)
        
        try:
            response = self.llm.invoke(prompt)
            
            # Extract JSON from response
            content = response.content
            
            # Find JSON in the response
            start_idx = content.find('{')
            end_idx = content.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = content[start_idx:end_idx]
                routing_decision = json.loads(json_str)
                return routing_decision
            else:
                raise ValueError("No valid JSON found in response")
                
        except Exception as e:
            print(f"Routing error: {e}")
            # Fallback: try to determine tool from keywords
            return self._fallback_routing(query)
    
    def _fallback_routing(self, query: str) -> Dict[str, Any]:
        """Fallback routing based on keywords"""
        query_lower = query.lower()
        
        tool_calls = []
        
        # Check for calculation keywords
        calc_keywords = ['calculate', 'compute', '+', '-', '*', '/', 'percent', '%', 'sum', 'total']
        if any(keyword in query_lower for keyword in calc_keywords):
            tool_calls.append({
                "tool": "calculator",
                "input": query,
                "reasoning": "Query contains mathematical operations"
            })
        
        # Check for GlobalMart keywords
        gm_keywords = ['globalmart', 'shipping', 'return', 'policy', 'customer service', 'payment', 'store hours']
        if any(keyword in query_lower for keyword in gm_keywords):
            tool_calls.append({
                "tool": "globalmart_rag",
                "input": query,
                "reasoning": "Query is about GlobalMart"
            })
        
        # Default to Wikipedia for general questions
        if not tool_calls:
            tool_calls.append({
                "tool": "wikipedia",
                "input": query,
                "reasoning": "General knowledge question"
            })
        
        return {
            "analysis": "Fallback routing based on keywords",
            "tool_calls": tool_calls
        }
    
    def _execute_tools(self, routing_decision: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Execute the tools based on routing decision
        
        Args:
            routing_decision: Dictionary with tool routing information
            
        Returns:
            List of tool execution results
        """
        results = []
        
        for tool_call in routing_decision.get("tool_calls", []):
            tool_id = tool_call.get("tool")
            tool_input = tool_call.get("input")
            reasoning = tool_call.get("reasoning", "")
            
            if tool_id in self.tools:
                try:
                    # Execute the tool
                    tool_function = self.tools[tool_id]["function"]
                    result = tool_function(tool_input)
                    
                    results.append({
                        "tool": self.tools[tool_id]["name"],
                        "reasoning": reasoning,
                        "result": result
                    })
                except Exception as e:
                    results.append({
                        "tool": self.tools[tool_id]["name"],
                        "reasoning": reasoning,
                        "result": f"Error executing tool: {str(e)}"
                    })
        
        return results
    
    def _synthesize_response(self, query: str, tool_results: List[Dict[str, str]]) -> str:
        """
        Synthesize final response from tool results
        
        Args:
            query: Original user query
            tool_results: Results from tool execution
            
        Returns:
            Final synthesized response
        """
        # Format tool results
        results_text = "\n\n".join([
            f"From {result['tool']}:\n{result['result']}"
            for result in tool_results
        ])
        
        synthesis_prompt = f"""You are a helpful AI assistant. The user asked a question, and we gathered information from various tools.

User Question: {query}

Information Gathered:
{results_text}

Instructions:
1. Synthesize the information into a clear, coherent answer
2. Directly answer the user's question
3. Use information from all relevant tool results
4. Be concise but complete
5. If multiple tools were used, integrate their results smoothly
6. Maintain a friendly, professional tone

Provide your synthesized answer:"""

        try:
            response = self.llm.invoke(synthesis_prompt)
            return response.content
        except Exception as e:
            # Fallback: return raw results
            return f"Here's what I found:\n\n{results_text}"
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """
        Main method to process a user query
        
        Args:
            query: User's question
            
        Returns:
            Dictionary with routing info, tool results, and final answer
        """
        print(f"\n{'='*60}")
        print(f"Processing Query: {query}")
        print(f"{'='*60}\n")
        
        # Step 1: Route the query
        print("Step 1: Routing query to appropriate tools...")
        routing_decision = self._route_query(query)
        print(f"Analysis: {routing_decision.get('analysis', 'N/A')}")
        print(f"Tools selected: {len(routing_decision.get('tool_calls', []))}")
        
        # Step 2: Execute tools
        print("\nStep 2: Executing tools...")
        tool_results = self._execute_tools(routing_decision)
        
        for result in tool_results:
            print(f"✓ {result['tool']}: {result['reasoning']}")
        
        # Step 3: Synthesize response
        print("\nStep 3: Synthesizing final response...")
        final_answer = self._synthesize_response(query, tool_results)
        
        return {
            "query": query,
            "routing": routing_decision,
            "tool_results": tool_results,
            "final_answer": final_answer
        }


def test_agent():
    """Test the AI Agent with various queries"""
    agent = AIAgent()
    
    test_queries = [
        "What is GlobalMart's return policy?",
        "Calculate 15% of 250",
        "What is artificial intelligence?",
        "What is the shipping cost for an order of $75 at GlobalMart, and how long will it take?",
        "Who invented Python and when? Also calculate how many years ago that was (current year 2024)."
    ]
    
    print("\n" + "="*60)
    print("TESTING AI AGENT")
    print("="*60 + "\n")
    
    for query in test_queries:
        result = agent.process_query(query)
        print(f"\n{'='*60}")
        print("FINAL ANSWER:")
        print(f"{'='*60}")
        print(result['final_answer'])
        print(f"\n{'='*60}\n")


if __name__ == "__main__":
    test_agent()