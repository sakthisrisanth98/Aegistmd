"""
AegisMTD Event Pipeline
Central event processing: Detect  Classify  Score  Respond  Store  Visualize
"""

import threading
import queue
import time
from typing import Dict, Any, Optional
from datetime import datetime

from config import Config
from database.models import Database

class EventPipeline:
    """Central event processing pipeline"""
    
    def __init__(self, database: Database, mode_controller):
        self.db = database
        self.mode_controller = mode_controller
        self.event_queue = queue.Queue()
        self.processing_thread = None
        self.running = False
        
        # Pipeline components (will be injected)
        self.detector = None
        self.classifier = None
        self.risk_engine = None
        self.response_orchestrator = None
        self.geoip_service = None
        
        print(" Event Pipeline initialized")
    
    def set_components(self, detector=None, classifier=None, risk_engine=None,
                      response_orchestrator=None, geoip_service=None):
        """Inject pipeline components"""
        self.detector = detector
        self.classifier = classifier
        self.risk_engine = risk_engine
        self.response_orchestrator = response_orchestrator
        self.geoip_service = geoip_service
        print(" Pipeline components configured")
    
    def start(self):
        """Start the event processing pipeline"""
        if not self.running:
            self.running = True
            self.processing_thread = threading.Thread(target=self._process_events, daemon=True)
            self.processing_thread.start()
            print(" Event Pipeline started")
    
    def stop(self):
        """Stop the event processing pipeline"""
        self.running = False
        if self.processing_thread:
            self.processing_thread.join(timeout=5)
        print(" Event Pipeline stopped")
    
    def ingest_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """UNIFIED method to process ALL events (demo, real, honeypot)"""
        try:
            # Validate event has required fields
            if not self._validate_event(event):
                return {'success': False, 'error': 'Invalid event data'}
            
            # Determine event source and mode
            event_source = event.get('source', 'unknown')
            current_mode = self.mode_controller.get_current_mode()
            
            # STRICT mode validation
            if not self._validate_event_for_mode(event_source, current_mode):
                return {'success': False, 'error': f'Event source {event_source} not allowed in {current_mode} mode'}
            
            # Set event mode for database storage
            if event_source in ['simulator', 'demo']:
                event['mode'] = 'demo'
            elif event_source in ['honeypot', 'deception']:
                event['mode'] = 'honeypot'
            else:
                event['mode'] = 'real'
            
            # Process through unified pipeline
            processed_event = self._process_through_pipeline(event)
            
            # Store in database
            event_id = self._store_event(processed_event)
            
            # Execute response
            self._execute_response(processed_event)
            
            return {
                'success': True,
                'event_id': event_id,
                'mode': processed_event['mode'],
                'risk_score': processed_event.get('risk_score', 0)
            }
            
        except Exception as e:
            print(f"Event processing error: {e}")
            return {'success': False, 'error': str(e)}
    
    def _validate_event_for_mode(self, event_source: str, current_mode: str) -> bool:
        """STRICT validation - event source must match current mode"""
        if current_mode == 'demo':
            return event_source in ['simulator', 'demo']
        elif current_mode == 'real':
            return event_source in ['real', 'honeypot', 'deception', 'detection']
        return False
    
    def _process_through_pipeline(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Process event through: detect → classify → score → respond"""
        
        # 1. GeoIP enrichment
        if self.geoip_service:
            geo_data = self.geoip_service.lookup(event['source_ip'])
            event['geo_data'] = geo_data
        
        # 2. Detection analysis
        if self.detector:
            detection_result = self.detector.analyze(event)
            event.update(detection_result)
            
            # Convert evidence list to string if needed
            if 'evidence' in event and isinstance(event['evidence'], list):
                event['evidence'] = '; '.join(event['evidence'])
        
        # 3. Threat classification
        if self.classifier:
            classification = self.classifier.classify(event)
            event.update(classification)
        else:
            # Fallback classification
            event['attack_type'] = event.get('event_type', 'unknown')
            event['severity'] = self._determine_basic_severity(event)
        
        # 4. Risk scoring
        if self.risk_engine:
            risk_score = self.risk_engine.calculate_risk(event)
            event['risk_score'] = risk_score
        else:
            event['risk_score'] = self._calculate_basic_risk(event)
        
        # 5. Add processing timestamp
        event['processed_at'] = datetime.now().isoformat()
        
        return event
    
    def _validate_event(self, event: Dict[str, Any]) -> bool:
        """Validate event structure"""
        required_fields = ['source_ip', 'event_type', 'source']
        return all(field in event for field in required_fields)
    
    def _process_events(self):
        """Main event processing loop"""
        print(" Event processing loop started")
        
        while self.running:
            try:
                # Get event from queue (with timeout)
                event = self.event_queue.get(timeout=1.0)
                self._process_single_event(event)
                self.event_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f" Event processing error: {e}")
    
    def _process_single_event(self, event: Dict[str, Any]):
        """Process a single event through the pipeline"""
        try:
            print(f" Processing event: {event.get('event_type')} from {event.get('source_ip')}")
            
            # Step 1: Detection (if needed)
            if self.detector and event.get('source') == 'raw':
                detection_result = self.detector.analyze(event)
                event.update(detection_result)
            
            # Step 2: Classification
            if self.classifier:
                classification = self.classifier.classify(event)
                event.update(classification)
            else:
                # Basic classification fallback
                event['attack_type'] = event.get('event_type', 'unknown')
                event['severity'] = self._determine_basic_severity(event)
            
            # Step 3: Risk Scoring
            if self.risk_engine:
                risk_score = self.risk_engine.calculate_risk(event)
                event['risk_score'] = risk_score
            else:
                # Basic risk scoring fallback
                event['risk_score'] = self._calculate_basic_risk(event)
            
            # Step 4: GeoIP Lookup
            if self.geoip_service:
                geo_data = self.geoip_service.lookup(event['source_ip'])
                event['geo_data'] = geo_data
            
            # Step 5: Response Decision
            if self.response_orchestrator:
                response = self.response_orchestrator.decide_response(event)
                event['response'] = response
            
            # Step 6: Store Event
            self._store_event(event)
            
            # Step 7: Log Activity
            self._log_activity(event)
            
            print(f" Event processed: {event['attack_type']} (Risk: {event['risk_score']})")
            
        except Exception as e:
            print(f" Single event processing error: {e}")
    
    def _determine_basic_severity(self, event: Dict[str, Any]) -> str:
        """Basic severity determination"""
        event_type = event.get('event_type', '').lower()
        
        if any(term in event_type for term in ['sql', 'injection', 'xss']):
            return 'HIGH'
        elif any(term in event_type for term in ['brute', 'force', 'credential']):
            return 'HIGH'
        elif any(term in event_type for term in ['scan', 'probe', 'recon']):
            return 'MEDIUM'
        elif 'honeypot' in event_type:
            return 'HIGH'
        else:
            return 'LOW'
    
    def _calculate_basic_risk(self, event: Dict[str, Any]) -> int:
        """Basic risk calculation"""
        attack_type = event.get('attack_type', '')
        severity = event.get('severity', 'LOW')
        
        base_score = Config.RISK_WEIGHTS.get(attack_type, 3)
        
        severity_multiplier = {
            'LOW': 1.0,
            'MEDIUM': 1.5,
            'HIGH': 2.0,
            'CRITICAL': 2.5
        }.get(severity, 1.0)
        
        return min(int(base_score * severity_multiplier * 10), 100)
    
    def _store_event(self, event: Dict[str, Any]) -> int:
        """Store processed event in database with STRICT mode filtering"""
        try:
            # Use the mode set during processing
            mode = event.get('mode', 'real')
            
            # Store as attack
            attack_id = self.db.log_attack(
                mode=mode,
                source_ip=event['source_ip'],
                source_port=event.get('source_port'),
                destination=event.get('destination'),
                attack_type=event.get('attack_type', event.get('event_type', 'unknown')),
                severity=event.get('severity', 'MEDIUM'),
                risk_score=event.get('risk_score', 50),
                evidence=event.get('evidence', 'Suspicious activity detected'),
                geo_data=event.get('geo_data')
            )
            
            # Store honeypot session if applicable
            if mode == 'honeypot' or event.get('event_type') == 'honeypot_interaction':
                self.db.log_honeypot_session(
                    source_ip=event['source_ip'],
                    session_type=event.get('session_type', 'web'),
                    username=event.get('attempted_username'),
                    password=event.get('attempted_password'),
                    commands=event.get('commands'),
                    paths=event.get('requested_paths')
                )
            
            return attack_id
            
        except Exception as e:
            print(f"Event storage error: {e}")
            return 0
    
    def _execute_response(self, event: Dict[str, Any]):
        """Execute response actions based on event"""
        try:
            if self.response_orchestrator:
                response = self.response_orchestrator.decide_response(event)
                
                # Handle blocking
                if response.get('action') == 'block':
                    self.db.block_ip(
                        ip=event['source_ip'],
                        reason=f"{event.get('attack_type', 'suspicious_activity')} - Risk: {event.get('risk_score', 0)}",
                        block_type='temporary'
                    )
                    print(f"Blocked IP {event['source_ip']} due to {event.get('attack_type')}")
                
        except Exception as e:
            print(f"Error executing response: {e}")
    
    def get_pipeline_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics"""
        return {
            'running': self.running,
            'queue_size': self.event_queue.qsize(),
            'components_loaded': {
                'detector': self.detector is not None,
                'classifier': self.classifier is not None,
                'risk_engine': self.risk_engine is not None,
                'response_orchestrator': self.response_orchestrator is not None,
                'geoip_service': self.geoip_service is not None
            }
        }