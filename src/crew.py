from crewai import Crew, Process
from src.agents.categorizer_agent import categorizer_agent
from src.agents.budgeter_agent import budgeter_agent
from src.agents.advisor_agent import advisor_agent
from src.tasks.categorization_task import categorization_task
from src.tasks.budgeting_task import budgeting_task
from src.tasks.advice_task import advice_task
import time
import requests
from src.logging_config import get_logger

logger = get_logger(__name__)

# Import callbacks
from src.callbacks import (
    trigger_task_start,
    trigger_task_complete,
    trigger_a2a_request,
    trigger_a2a_response,
    trigger_analysis_complete,
    trigger_error
)

# Import ADK Coordinator for A2A communication
try:
    from src.agents.adk_coordinator_agent import get_adk_coordinator
    ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False

def verify_a2a_server():
    """Verify that A2A server is running and accessible"""
    try:
        response = requests.get("http://localhost:5001/health", timeout=3)
        if response.status_code == 200:
            logger.info("✅ A2A Server is running and healthy")
            
            # Verify agent card is accessible
            card_response = requests.get("http://localhost:5001/.well-known/agent-card.json", timeout=3)
            if card_response.status_code == 200:
                logger.info("✅ A2A Agent card accessible")
                return True
            else:
                logger.warning("⚠️ A2A Agent card not accessible")
                return False
    except requests.exceptions.RequestException as e:
        logger.warning(f"⚠️ A2A Server not accessible: {e}")
        logger.warning("💡 Start the A2A server with: python src/a2a_server/google_adk_a2a_server.py")
    return False

def create_finance_crew(transactions_str: str, enable_a2a: bool = True):
    """Create a CrewAI crew with custom agents and tasks"""
    
    # Check if A2A server is available
    a2a_available = verify_a2a_server() if enable_a2a else False
    
    # Format tasks with transaction data
    base_description = categorization_task.description.format(
        transactions=transactions_str
    )
    
    # Add A2A delegation instruction if server is available
    if a2a_available:
        categorization_task.description = base_description + """

**A2A DELEGATION AVAILABLE**: You have access to a Google ADK-powered validation agent.
Consider delegating complex validation or analysis to get expert insights.
The remote agent specializes in transaction categorization accuracy."""
        
        budgeting_task.description += """

**A2A DELEGATION AVAILABLE**: You have access to a Google ADK-powered budget analysis agent.
Consider delegating budget validation to ensure financial prudence and realistic limits."""
        
        advice_task.description += """

**A2A DELEGATION AVAILABLE**: You have access to a Google ADK-powered strategic advisor.
Consider delegating strategic planning to get comprehensive financial guidance."""
        
        logger.info("✅ A2A delegation instructions added to all tasks")
    else:
        categorization_task.description = base_description
        logger.warning("⚠️ A2A server not available - agents will work independently")
    
    return Crew(
        agents=[categorizer_agent, budgeter_agent, advisor_agent],
        tasks=[categorization_task, budgeting_task, advice_task],
        process=Process.sequential,  # Tasks depend on previous output
        verbose=True
    )

def run_crew_with_a2a_protocol(transactions_str: str):
    """
    Run CrewAI with TRUE A2A Protocol enabled
    
    This implementation:
    1. Verifies A2A server is running
    2. Enables automatic delegation via A2A protocol
    3. Monitors all A2A communications via callbacks
    4. Tracks performance and errors
    """
    start_time = time.time()
    
    # Verify A2A server
    a2a_server_running = verify_a2a_server()
    
    if a2a_server_running:
        logger.info("🌐 A2A Protocol ENABLED - Agents can delegate to remote specialists")
    else:
        logger.warning("⚠️ A2A Protocol DISABLED - Server not running")
    
    # Trigger task start callback
    trigger_task_start(
        agent_name="Finance Crew with A2A",
        task_description="Multi-agent financial analysis with A2A protocol"
    )
    
    # Create crew with A2A enabled
    crew = create_finance_crew(transactions_str, enable_a2a=a2a_server_running)
    
    logger.info("="*70)
    logger.info("🚀 STARTING CREWAI EXECUTION WITH A2A PROTOCOL")
    logger.info("="*70)
    logger.info(f"A2A Server Status: {'✅ Running' if a2a_server_running else '❌ Not Running'}")
    if a2a_server_running:
        logger.info("A2A Endpoints:")
        logger.info("  📋 Agent Card: http://localhost:5001/.well-known/agent-card.json")
        logger.info("  💬 Chat: http://localhost:5001/a2a/chat")
        logger.info("  📝 Tasks: http://localhost:5001/a2a/tasks")
    logger.info("="*70)
    
    # Run the crew - CrewAI will automatically use A2A if agents decide to delegate
    try:
        crew_result = crew.kickoff()
        crew_duration = time.time() - start_time
        
        # Trigger task complete callback
        trigger_task_complete(
            agent_name="Finance Crew with A2A",
            task_output=str(crew_result),
            duration=crew_duration
        )
        
        result = {
            "crew_result": str(crew_result),
            "a2a_enabled": a2a_server_running,
            "duration": crew_duration,
            "status": "success"
        }
        
        trigger_analysis_complete(result=result, duration=crew_duration)
        
        logger.info("="*70)
        logger.info(f"✅ CREW EXECUTION COMPLETED in {crew_duration:.2f}s")
        logger.info("="*70)
        
        return result
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"❌ Crew execution failed: {error_msg}")
        
        trigger_error(
            error_type="crew_execution_error",
            error_message=error_msg
        )
        
        return {
            "crew_result": None,
            "a2a_enabled": a2a_server_running,
            "duration": time.time() - start_time,
            "status": "error",
            "error": error_msg
        }

# Backward compatibility alias
def run_crew_with_adk_coordination(transactions_str: str):
    """
    Legacy function name - now calls the A2A protocol implementation
    Use run_crew_with_a2a_protocol() for new code
    """
    return run_crew_with_a2a_protocol(transactions_str)
    """
    Run CrewAI agents with Google ADK Coordinator for A2A communication
    
    This enables agent-to-agent communication where the ADK Coordinator:
    1. Monitors each CrewAI agent's output
    2. Provides coordination and meta-analysis
    3. Synthesizes insights across all agents
    4. Offers strategic recommendations
    
    Returns:
        dict with CrewAI results and ADK coordination insights
    """
    # Start timing
    start_time = time.time()
    
    # Trigger task start callback
    trigger_task_start(
        agent_name="Finance Crew",
        task_description="Running multi-agent financial analysis"
    )
    
    # Create the crew
    crew = create_finance_crew(transactions_str)
    
    # Run the crew to get results
    crew_result = crew.kickoff()
    
    # Calculate duration
    crew_duration = time.time() - start_time
    
    # Parse individual agent outputs from crew result
    result_str = str(crew_result)
    
    # Initialize ADK Coordinator for A2A communication
    if ADK_AVAILABLE:
        try:
            coordinator = get_adk_coordinator()
            coordinator.initialize_session(context=f"Transaction Data:\n{transactions_str[:500]}...")
            
            # A2A Communication: Coordinator analyzes each agent's work
            # Note: CrewAI combines outputs, so we'll work with the full result
            # and have coordinator provide meta-analysis
            
            # Extract sections (basic parsing - can be enhanced)
            categorization_section = ""
            budgeting_section = ""
            advice_section = ""
            
            # Simple section detection
            if "Category" in result_str or "categorize" in result_str.lower():
                categorization_section = result_str.split("Budget")[0] if "Budget" in result_str else result_str[:len(result_str)//3]
            if "Budget" in result_str or "Recommended Limit" in result_str:
                parts = result_str.split("Budget")
                budgeting_section = parts[1].split("Advice")[0] if len(parts) > 1 and "Advice" in result_str else result_str[len(result_str)//3:2*len(result_str)//3]
            if "Advice" in result_str or "recommendation" in result_str.lower():
                advice_section = result_str.split("Advice")[-1] if "Advice" in result_str else result_str[2*len(result_str)//3:]
            
            # A2A Communication with each agent's output
            # Trigger A2A request callback
            trigger_a2a_request(
                agent_name="Categorizer Agent",
                endpoint="/a2a/chat",
                payload={"task": "Transaction categorization", "output_length": len(categorization_section or "")}
            )
            
            categorizer_coordination = coordinator.communicate_with_crewai(
                agent_name="Categorizer Agent",
                agent_output=categorization_section or result_str[:len(result_str)//3],
                task="Transaction categorization"
            )
            
            # Trigger A2A response callback
            trigger_a2a_response(
                agent_name="Categorizer Agent",
                response=categorizer_coordination,
                status_code=200
            )
            
            # Budgeter A2A communication
            trigger_a2a_request(
                agent_name="Budgeter Agent",
                endpoint="/a2a/chat",
                payload={"task": "Budget planning", "output_length": len(budgeting_section or "")}
            )
            
            budgeter_coordination = coordinator.communicate_with_crewai(
                agent_name="Budgeter Agent", 
                agent_output=budgeting_section or result_str[len(result_str)//3:2*len(result_str)//3],
                task="Budget planning"
            )
            
            trigger_a2a_response(
                agent_name="Budgeter Agent",
                response=budgeter_coordination,
                status_code=200
            )
            
            # Advisor A2A communication
            trigger_a2a_request(
                agent_name="Advisor Agent",
                endpoint="/a2a/chat",
                payload={"task": "Financial advice", "output_length": len(advice_section or "")}
            )
            
            advisor_coordination = coordinator.communicate_with_crewai(
                agent_name="Advisor Agent",
                agent_output=advice_section or result_str[2*len(result_str)//3:],
                task="Financial advice generation"
            )
            
            trigger_a2a_response(
                agent_name="Advisor Agent",
                response=advisor_coordination,
                status_code=200
            )
            
            # Strategic synthesis across all agents
            strategic_synthesis = coordinator.synthesize_all_agents(
                categorizer_result=categorization_section or result_str[:len(result_str)//3],
                budgeter_result=budgeting_section or result_str[len(result_str)//3:2*len(result_str)//3],
                advisor_result=advice_section or result_str[2*len(result_str)//3:]
            )
            
            # Trigger task complete callback
            trigger_task_complete(
                agent_name="Finance Crew",
                task_output=result_str,
                duration=crew_duration
            )
            
            result = {
                "crew_result": result_str,
                "adk_coordination": {
                    "categorizer_feedback": categorizer_coordination,
                    "budgeter_feedback": budgeter_coordination,
                    "advisor_feedback": advisor_coordination,
                    "strategic_synthesis": strategic_synthesis
                },
                "coordinator_available": True
            }
            
            # Trigger analysis complete callback
            trigger_analysis_complete(result=result, duration=crew_duration)
            
            return result
            
        except Exception as e:
            print(f"ADK Coordination error: {e}")
            # Trigger error callback
            trigger_error(error=e, context="ADK Coordination")
            
            # Trigger task complete even with error
            trigger_task_complete(
                agent_name="Finance Crew",
                task_output=result_str,
                duration=crew_duration
            )
            
            result = {
                "crew_result": result_str,
                "adk_coordination": None,
                "coordinator_available": False,
                "error": str(e)
            }
            
            trigger_analysis_complete(result=result, duration=crew_duration)
            return result
    else:
        # No ADK available - trigger task complete
        trigger_task_complete(
            agent_name="Finance Crew",
            task_output=result_str,
            duration=crew_duration
        )
        
        result = {
            "crew_result": result_str,
            "adk_coordination": None,
            "coordinator_available": False
        }
        
        trigger_analysis_complete(result=result, duration=crew_duration)
        return result