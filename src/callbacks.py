"""
Callback Functions for AI Finance Manager
Provides event-driven architecture for better modularity and tracking
"""
from typing import Callable, Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
import json
from src.logging_config import get_logger
from src.callback_storage import callback_storage

logger = get_logger(__name__)


class CallbackManager:
    """Centralized callback management system"""
    
    def __init__(self):
        self.callbacks: Dict[str, List[Callable]] = {
            'on_task_start': [],
            'on_task_complete': [],
            'on_task_error': [],
            'on_agent_start': [],
            'on_agent_complete': [],
            'on_agent_error': [],
            'on_chat_message': [],
            'on_chat_response': [],
            'on_analysis_start': [],
            'on_analysis_complete': [],
            'on_a2a_request': [],
            'on_a2a_response': [],
            'on_session_save': [],
            'on_session_load': [],
            'on_error': [],
        }
        
        # Callback history storage
        self.callback_history: List[Dict[str, Any]] = []
        
        # Create callbacks directory
        self.callbacks_dir = Path("callbacks")
        self.callbacks_dir.mkdir(exist_ok=True)
        
    def register(self, event_name: str, callback: Callable):
        """Register a callback for an event"""
        if event_name in self.callbacks:
            self.callbacks[event_name].append(callback)
            logger.debug(f"Registered callback for event: {event_name}")
        else:
            logger.warning(f"Unknown event: {event_name}")
    
    def trigger(self, event_name: str, **kwargs):
        """Trigger all callbacks for an event"""
        # Record callback event
        event_record = {
            'event_name': event_name,
            'timestamp': datetime.now().isoformat(),
            'data': {k: str(v)[:200] if len(str(v)) > 200 else v for k, v in kwargs.items()}
        }
        self.callback_history.append(event_record)
        
        if event_name in self.callbacks:
            for callback in self.callbacks[event_name]:
                try:
                    callback(**kwargs)
                except Exception as e:
                    logger.error(f"Callback error for {event_name}: {e}")
        else:
            logger.warning(f"No callbacks registered for event: {event_name}")
    
    def save_callbacks_to_file(self, filename: str = None):
        """Save callback history to JSON file"""
        if filename is None:
            filename = f"callback_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = self.callbacks_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'total_events': len(self.callback_history),
                    'saved_at': datetime.now().isoformat(),
                    'events': self.callback_history
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Saved {len(self.callback_history)} callback events to {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving callbacks to file: {e}")
            return None
    
    def get_callback_summary(self) -> Dict[str, int]:
        """Get summary of callback events"""
        summary = {}
        for event in self.callback_history:
            event_name = event['event_name']
            summary[event_name] = summary.get(event_name, 0) + 1
        return summary
    
    def clear_history(self):
        """Clear callback history"""
        self.callback_history = []
        logger.info("Callback history cleared")
    
    def unregister(self, event_name: str, callback: Callable):
        """Remove a specific callback"""
        if event_name in self.callbacks and callback in self.callbacks[event_name]:
            self.callbacks[event_name].remove(callback)
            logger.debug(f"Unregistered callback for event: {event_name}")


# Global callback manager instance
callback_manager = CallbackManager()


# ============================================================================
# TASK CALLBACKS
# ============================================================================

def on_task_start_logger(agent_name: str, task_description: str, **kwargs):
    """Log when a task starts"""
    logger.info(f"🚀 Task started: {agent_name} - {task_description[:50]}...")
    callback_storage.add_event('on_task_start', agent_name=agent_name, task_description=task_description)


def on_task_complete_logger(agent_name: str, task_output: str, duration: float = None, **kwargs):
    """Log when a task completes"""
    duration_str = f" ({duration:.2f}s)" if duration else ""
    logger.info(f"✅ Task completed: {agent_name}{duration_str}")
    logger.debug(f"Output preview: {task_output[:100]}...")
    callback_storage.add_event('on_task_complete', agent_name=agent_name, duration=duration, output_preview=task_output[:200])


def on_task_error_logger(agent_name: str, error: Exception, **kwargs):
    """Log when a task encounters an error"""
    logger.error(f"❌ Task error in {agent_name}: {error}")
    callback_storage.add_event('on_task_error', agent_name=agent_name, error=str(error))


# ============================================================================
# AGENT CALLBACKS
# ============================================================================

def on_agent_start_logger(agent_name: str, input_data: str, **kwargs):
    """Log when an agent starts processing"""
    logger.info(f"🤖 Agent started: {agent_name}")
    logger.debug(f"Input data preview: {input_data[:100]}...")


def on_agent_complete_logger(agent_name: str, output_data: str, **kwargs):
    """Log when an agent completes processing"""
    logger.info(f"✨ Agent completed: {agent_name}")
    logger.debug(f"Output preview: {output_data[:100]}...")
    callback_storage.add_event('on_agent_complete', agent_name=agent_name, output_preview=output_data[:200])


def on_agent_error_logger(agent_name: str, error: Exception, **kwargs):
    """Log agent errors"""
    logger.error(f"⚠️ Agent error in {agent_name}: {error}")
    callback_storage.add_event('on_agent_error', agent_name=agent_name, error=str(error))


# ============================================================================
# CHAT CALLBACKS
# ============================================================================

def on_chat_message_logger(user_id: str, message: str, **kwargs):
    """Log user chat messages"""
    logger.info(f"💬 User message: {message[:50]}...")
    callback_storage.add_event('on_chat_message', user_id=user_id, message=message)


def on_chat_response_logger(response: str, model: str = "gemini", **kwargs):
    """Log AI chat responses"""
    logger.info(f"🤖 AI response ({model}): {response[:50]}...")
    callback_storage.add_event('on_chat_response', model=model, response=response)


def on_chat_save(session_id: str, chat_history: List[Dict], **kwargs):
    """Save chat session after each message"""
    try:
        session_dir = Path("sessions")
        session_dir.mkdir(exist_ok=True)
        
        session_file = session_dir / f"chat_session_{session_id}.json"
        
        session_data = {
            "session_id": session_id,
            "chat_history": chat_history,
            "created_at": kwargs.get('created_at', datetime.now().isoformat()),
            "last_updated": datetime.now().isoformat()
        }
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)
        
        logger.debug(f"💾 Chat session saved: {session_id}")
        callback_storage.add_event('on_session_save', session_id=session_id, message_count=len(chat_history))
        
    except Exception as e:
        logger.error(f"Error saving chat session: {e}")


# ============================================================================
# ANALYSIS CALLBACKS
# ============================================================================

def on_analysis_start_logger(num_transactions: int, **kwargs):
    """Log when financial analysis starts"""
    logger.info(f"📊 Starting analysis on {num_transactions} transactions")
    callback_storage.add_event('on_analysis_start', num_transactions=num_transactions)


def on_analysis_complete_logger(result: Dict[str, Any], duration: float = None, **kwargs):
    """Log when analysis completes"""
    duration_str = f" in {duration:.2f}s" if duration else ""
    logger.info(f"🎉 Analysis completed{duration_str}")
    
    # Log summary
    if 'adk_coordination' in result and result['adk_coordination']:
        logger.info("✅ A2A coordination successful")
    else:
        logger.info("ℹ️ Analysis completed without A2A coordination")
    
    callback_storage.add_event('on_analysis_complete', duration=duration, a2a_coordination=result.get('adk_coordination', False))


def on_analysis_progress(step: str, progress: float, message: str = "", **kwargs):
    """Track analysis progress"""
    logger.info(f"⏳ Progress {progress:.0%}: {step} - {message}")


# ============================================================================
# A2A CALLBACKS
# ============================================================================

def on_a2a_request_logger(agent_name: str, endpoint: str, payload: Dict, **kwargs):
    """Log A2A requests"""
    logger.info(f"📤 A2A request to {endpoint} from {agent_name}")
    logger.debug(f"Payload preview: {str(payload)[:100]}...")
    callback_storage.add_event('on_a2a_request', agent_name=agent_name, endpoint=endpoint, payload_preview=str(payload)[:200])


def on_a2a_response_logger(agent_name: str, response: str, status_code: int = 200, **kwargs):
    """Log A2A responses"""
    status_emoji = "✅" if status_code == 200 else "❌"
    logger.info(f"{status_emoji} A2A response from {agent_name} (status: {status_code})")
    logger.debug(f"Response preview: {response[:100]}...")
    callback_storage.add_event('on_a2a_response', agent_name=agent_name, status_code=status_code, response_preview=response[:200])
    """Log A2A responses"""
    status_emoji = "✅" if status_code == 200 else "❌"
    logger.info(f"📥 {status_emoji} A2A response for {agent_name} (status: {status_code})")
    logger.debug(f"Response preview: {response[:100]}...")


def on_a2a_coordination_complete(
    categorizer_feedback: str,
    budgeter_feedback: str,
    advisor_feedback: str,
    strategic_synthesis: str,
    **kwargs
):
    """Log complete A2A coordination results"""
    logger.info("🔗 A2A Coordination Complete")
    logger.info(f"  - Categorizer feedback: {len(categorizer_feedback)} chars")
    logger.info(f"  - Budgeter feedback: {len(budgeter_feedback)} chars")
    logger.info(f"  - Advisor feedback: {len(advisor_feedback)} chars")
    logger.info(f"  - Strategic synthesis: {len(strategic_synthesis)} chars")


# ============================================================================
# SESSION CALLBACKS
# ============================================================================

def on_session_save_logger(session_id: str, **kwargs):
    """Log session saves"""
    logger.info(f"💾 Session saved: {session_id}")


def on_session_load_logger(session_id: str, messages_count: int = 0, **kwargs):
    """Log session loads"""
    logger.info(f"📂 Session loaded: {session_id} ({messages_count} messages)")


# ============================================================================
# ERROR CALLBACKS
# ============================================================================

def on_error_logger(error: Exception, context: str = "", **kwargs):
    """Log general errors"""
    logger.error(f"🚨 Error in {context}: {error}")


def on_error_notify(error: Exception, context: str = "", **kwargs):
    """Send error notifications (placeholder for future implementation)"""
    # Future: Send email, Slack notification, etc.
    logger.warning(f"Error notification: {context} - {error}")


# ============================================================================
# ANALYTICS CALLBACKS (Future Enhancement)
# ============================================================================

def on_user_action_analytics(action_type: str, details: Dict, **kwargs):
    """Track user actions for analytics"""
    logger.debug(f"📈 Analytics: {action_type} - {details}")


def on_performance_metrics(metric_name: str, value: float, **kwargs):
    """Track performance metrics"""
    logger.debug(f"⚡ Metric: {metric_name} = {value}")


# ============================================================================
# REGISTRATION HELPERS
# ============================================================================

def register_default_callbacks():
    """Register all default callbacks"""
    
    # Task callbacks
    callback_manager.register('on_task_start', on_task_start_logger)
    callback_manager.register('on_task_complete', on_task_complete_logger)
    callback_manager.register('on_task_error', on_task_error_logger)
    
    # Agent callbacks
    callback_manager.register('on_agent_start', on_agent_start_logger)
    callback_manager.register('on_agent_complete', on_agent_complete_logger)
    callback_manager.register('on_agent_error', on_agent_error_logger)
    
    # Chat callbacks
    callback_manager.register('on_chat_message', on_chat_message_logger)
    callback_manager.register('on_chat_response', on_chat_response_logger)
    callback_manager.register('on_chat_message', on_chat_save)  # Auto-save
    
    # Analysis callbacks
    callback_manager.register('on_analysis_start', on_analysis_start_logger)
    callback_manager.register('on_analysis_complete', on_analysis_complete_logger)
    
    # A2A callbacks
    callback_manager.register('on_a2a_request', on_a2a_request_logger)
    callback_manager.register('on_a2a_response', on_a2a_response_logger)
    
    # Session callbacks
    callback_manager.register('on_session_save', on_session_save_logger)
    callback_manager.register('on_session_load', on_session_load_logger)
    
    # Error callbacks
    callback_manager.register('on_error', on_error_logger)
    
    logger.info("✅ Default callbacks registered")


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def trigger_task_start(agent_name: str, task_description: str):
    """Trigger task start event"""
    callback_manager.trigger('on_task_start', agent_name=agent_name, task_description=task_description)


def trigger_task_complete(agent_name: str, task_output: str, duration: float = None):
    """Trigger task complete event"""
    callback_manager.trigger('on_task_complete', agent_name=agent_name, task_output=task_output, duration=duration)


def trigger_chat_message(user_id: str, message: str, session_id: str, chat_history: List[Dict], created_at: str = None):
    """Trigger chat message event (with auto-save)"""
    callback_manager.trigger('on_chat_message', 
                           user_id=user_id, 
                           message=message,
                           session_id=session_id,
                           chat_history=chat_history,
                           created_at=created_at or datetime.now().isoformat())


def trigger_chat_response(response: str, model: str, session_id: str, chat_history: List[Dict]):
    """Trigger chat response event"""
    callback_manager.trigger('on_chat_response', 
                           response=response, 
                           model=model,
                           session_id=session_id,
                           chat_history=chat_history)


def trigger_analysis_start(num_transactions: int):
    """Trigger analysis start event"""
    callback_manager.trigger('on_analysis_start', num_transactions=num_transactions)


def trigger_analysis_complete(result: Dict[str, Any], duration: float = None):
    """Trigger analysis complete event"""
    callback_manager.trigger('on_analysis_complete', result=result, duration=duration)


def trigger_a2a_request(agent_name: str, endpoint: str, payload: Dict):
    """Trigger A2A request event"""
    callback_manager.trigger('on_a2a_request', agent_name=agent_name, endpoint=endpoint, payload=payload)


def trigger_a2a_response(agent_name: str, response: str, status_code: int = 200):
    """Trigger A2A response event"""
    callback_manager.trigger('on_a2a_response', agent_name=agent_name, response=response, status_code=status_code)


def trigger_error(error: Exception, context: str = ""):
    """Trigger error event"""
    callback_manager.trigger('on_error', error=error, context=context)


# Auto-register default callbacks on import
register_default_callbacks()
