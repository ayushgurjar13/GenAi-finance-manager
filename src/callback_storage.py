"""
Callback Storage and Analytics Module
Provides persistent storage for callback events with JSON and CSV export
"""
from typing import Dict, List, Any
from pathlib import Path
import json
import csv
from datetime import datetime
from src.logging_config import get_logger

logger = get_logger(__name__)


class CallbackStorage:
    """Persistent storage manager for callback events"""
    
    def __init__(self, storage_dir: str = "callbacks"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        # Create subdirectories for different storage types
        self.json_dir = self.storage_dir / "json"
        self.csv_dir = self.storage_dir / "csv"
        self.json_dir.mkdir(exist_ok=True)
        self.csv_dir.mkdir(exist_ok=True)
        
        # Main event log file
        self.main_log_file = self.storage_dir / "callback_events.json"
        self.events: List[Dict[str, Any]] = []
        
        # Load existing events if file exists
        self._load_existing_events()
    
    def _load_existing_events(self):
        """Load existing callback events from file"""
        if self.main_log_file.exists():
            try:
                with open(self.main_log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.events = data.get('events', [])
                logger.info(f"📂 Loaded {len(self.events)} existing callback events")
            except Exception as e:
                logger.error(f"Error loading existing events: {e}")
                self.events = []
    
    def add_event(self, event_name: str, **kwargs):
        """Add a callback event to storage"""
        event_record = {
            'event_name': event_name,
            'timestamp': datetime.now().isoformat(),
            'data': {k: str(v)[:500] if len(str(v)) > 500 else v for k, v in kwargs.items()}
        }
        
        self.events.append(event_record)
        
        # Auto-save every 5 events for more frequent updates
        if len(self.events) % 5 == 0:
            self.save_to_json()
        
        # Also save on specific important events
        if event_name in ['on_chat_message', 'on_chat_response', 'on_session_save']:
            self.save_to_json()
    
    def save_to_json(self, filename: str = None):
        """Save all callback events to JSON file"""
        if filename is None:
            filepath = self.main_log_file
        else:
            filepath = self.json_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'total_events': len(self.events),
                    'saved_at': datetime.now().isoformat(),
                    'events': self.events
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Saved {len(self.events)} callback events to {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving callbacks to JSON: {e}")
            return None
    
    def export_to_csv(self, filename: str = None):
        """Export callback events to CSV for analytics"""
        if filename is None:
            filename = f"callback_events_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = self.csv_dir / filename
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                if not self.events:
                    logger.warning("No events to export")
                    return None
                
                # Get all unique keys from all events
                fieldnames = ['event_name', 'timestamp']
                data_keys = set()
                for event in self.events:
                    data_keys.update(event.get('data', {}).keys())
                fieldnames.extend(sorted(data_keys))
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for event in self.events:
                    row = {
                        'event_name': event['event_name'],
                        'timestamp': event['timestamp']
                    }
                    row.update(event.get('data', {}))
                    writer.writerow(row)
            
            logger.info(f"📊 Exported {len(self.events)} events to CSV: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return None
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics of callback events"""
        summary = {
            'total_events': len(self.events),
            'event_types': {},
            'first_event': None,
            'last_event': None
        }
        
        if self.events:
            summary['first_event'] = self.events[0]['timestamp']
            summary['last_event'] = self.events[-1]['timestamp']
            
            for event in self.events:
                event_name = event['event_name']
                summary['event_types'][event_name] = summary['event_types'].get(event_name, 0) + 1
        
        return summary
    
    def get_events_by_type(self, event_name: str) -> List[Dict[str, Any]]:
        """Get all events of a specific type"""
        return [event for event in self.events if event['event_name'] == event_name]
    
    def get_events_since(self, since_timestamp: str) -> List[Dict[str, Any]]:
        """Get all events since a specific timestamp"""
        return [event for event in self.events if event['timestamp'] >= since_timestamp]
    
    def save_event_type_to_json(self, event_name: str):
        """Save all events of a specific type to separate JSON file"""
        events = self.get_events_by_type(event_name)
        
        if not events:
            logger.warning(f"No events found for type: {event_name}")
            return None
        
        filename = f"{event_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.json_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'event_type': event_name,
                    'total_events': len(events),
                    'saved_at': datetime.now().isoformat(),
                    'events': events
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Saved {len(events)} {event_name} events to {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error saving {event_name} events: {e}")
            return None
    
    def clear_events(self):
        """Clear all stored events"""
        self.events = []
        logger.info("🗑️ Cleared all callback events")
    
    def archive_events(self):
        """Archive current events to timestamped file and clear storage"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save to JSON archive
        json_archive = self.json_dir / f"archive_{timestamp}.json"
        self.save_to_json(str(json_archive.name))
        
        # Export to CSV archive
        csv_archive = f"archive_{timestamp}.csv"
        self.export_to_csv(csv_archive)
        
        # Clear current events
        self.clear_events()
        
        logger.info(f"📦 Archived events to {timestamp}")
        return {
            'json': str(json_archive),
            'csv': str(self.csv_dir / csv_archive)
        }


# Global callback storage instance
callback_storage = CallbackStorage()


# Enhanced callback functions with persistent storage
def save_chat_callback(message: str, role: str, session_path: str = None):
    """Save chat message callback with persistent storage"""
    callback_storage.add_event(
        'on_chat_message',
        message=message,
        role=role,
        session_path=session_path
    )
    logger.info(f"💬 [{role}] Chat message saved to storage")


def save_task_callback(task_name: str, status: str, duration: float = None, error: str = None):
    """Save task event callback with persistent storage"""
    event_data = {
        'task_name': task_name,
        'status': status
    }
    
    if duration is not None:
        event_data['duration'] = duration
    
    if error:
        event_data['error'] = error
    
    callback_storage.add_event(f'on_task_{status}', **event_data)
    logger.info(f"📋 Task {task_name} [{status}] saved to storage")


def save_a2a_callback(from_agent: str, to_agent: str, message: str, response: str = None):
    """Save agent-to-agent communication callback with persistent storage"""
    event_data = {
        'from_agent': from_agent,
        'to_agent': to_agent,
        'message': message
    }
    
    if response:
        event_data['response'] = response
        event_name = 'on_a2a_response'
    else:
        event_name = 'on_a2a_request'
    
    callback_storage.add_event(event_name, **event_data)
    logger.info(f"🔄 A2A {from_agent} → {to_agent} saved to storage")


def save_analysis_callback(analysis_type: str, result: Any, duration: float = None):
    """Save analysis event callback with persistent storage"""
    event_data = {
        'analysis_type': analysis_type,
        'result': str(result)[:500]  # Truncate long results
    }
    
    if duration is not None:
        event_data['duration'] = duration
    
    callback_storage.add_event('on_analysis_complete', **event_data)
    logger.info(f"📊 Analysis {analysis_type} saved to storage")


def get_callback_stats():
    """Get callback statistics"""
    return callback_storage.get_summary()


def export_callbacks_to_csv():
    """Export all callbacks to CSV file"""
    return callback_storage.export_to_csv()


def save_callbacks_to_json():
    """Save all callbacks to JSON file"""
    return callback_storage.save_to_json()


def archive_callbacks():
    """Archive current callbacks and clear storage"""
    return callback_storage.archive_events()
