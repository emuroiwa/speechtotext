"""
Configuration Module
Manages application settings and configuration
"""

import json
import os
import logging
from typing import Any, Dict, Optional


class Config:
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = config_file
        self.logger = logging.getLogger(__name__)
        
        self._config = self._load_default_config()
        self.load()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration values"""
        return {
            # Audio Settings
            'sample_rate': 16000,
            'channels': 1,
            'chunk_size': 1024,
            'audio_format': 'int16',
            'enhance_audio': True,
            
            # Recognition Settings
            'recognition_engine': 'google',
            'language': 'en-US',
            'api_key': '',
            'azure_key': '',
            'aws_access_key': '',
            'aws_secret_key': '',
            'aws_region': 'us-east-1',
            
            # Processing Settings
            'filter_profanity': False,
            'enable_timestamps': True,
            'enable_speaker_id': False,
            'confidence_threshold': 0.5,
            'silence_timeout': 2.0,
            
            # UI Settings
            'window_width': 800,
            'window_height': 600,
            'font_family': 'Consolas',
            'font_size': 11,
            'theme': 'default',
            
            # Export Settings
            'default_export_format': 'txt',
            'include_metadata': True,
            'auto_save': False,
            'auto_save_interval': 300,  # seconds
            
            # Advanced Settings
            'max_audio_buffer_size': 100,
            'processing_threads': 2,
            'enable_logging': True,
            'log_level': 'INFO',
            
            # Engine Specific Settings
            'google_enabled': True,
            'azure_enabled': False,
            'aws_enabled': False,
            'offline_enabled': False
        }
    
    def load(self) -> bool:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                
                # Merge with defaults
                self._config.update(file_config)
                self.logger.info(f"Configuration loaded from {self.config_file}")
                return True
            else:
                self.logger.info(f"Config file {self.config_file} not found, using defaults")
                self.save()  # Save default config
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            return False
    
    def save(self) -> bool:
        """Save current configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
            
            self.logger.info(f"Configuration saved to {self.config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value"""
        self._config[key] = value
        self.logger.debug(f"Config updated: {key} = {value}")
    
    def update(self, config_dict: Dict[str, Any]) -> None:
        """Update multiple configuration values"""
        self._config.update(config_dict)
        self.logger.debug(f"Config updated with {len(config_dict)} values")
    
    def reset_to_defaults(self) -> None:
        """Reset configuration to default values"""
        self._config = self._load_default_config()
        self.logger.info("Configuration reset to defaults")
    
    def validate(self) -> bool:
        """Validate current configuration"""
        try:
            # Validate audio settings
            if self.get('sample_rate') not in [8000, 16000, 22050, 44100, 48000]:
                self.logger.warning("Invalid sample rate, using default")
                self.set('sample_rate', 16000)
            
            if self.get('channels') not in [1, 2]:
                self.logger.warning("Invalid channels, using mono")
                self.set('channels', 1)
            
            if self.get('chunk_size') < 512 or self.get('chunk_size') > 8192:
                self.logger.warning("Invalid chunk size, using default")
                self.set('chunk_size', 1024)
            
            # Validate recognition settings
            valid_engines = ['google', 'azure', 'aws', 'offline']
            if self.get('recognition_engine') not in valid_engines:
                self.logger.warning("Invalid recognition engine, using google")
                self.set('recognition_engine', 'google')
            
            # Validate language code
            language = self.get('language', 'en-US')
            if len(language) < 2:
                self.logger.warning("Invalid language code, using en-US")
                self.set('language', 'en-US')
            
            return True
            
        except Exception as e:
            self.logger.error(f"Configuration validation failed: {e}")
            return False
    
    def get_audio_config(self) -> Dict[str, Any]:
        """Get audio-specific configuration"""
        return {
            'sample_rate': self.get('sample_rate'),
            'channels': self.get('channels'),
            'chunk_size': self.get('chunk_size'),
            'enhance_audio': self.get('enhance_audio')
        }
    
    def get_recognition_config(self) -> Dict[str, Any]:
        """Get recognition-specific configuration"""
        return {
            'recognition_engine': self.get('recognition_engine'),
            'language': self.get('language'),
            'api_key': self.get('api_key'),
            'azure_key': self.get('azure_key'),
            'filter_profanity': self.get('filter_profanity'),
            'confidence_threshold': self.get('confidence_threshold')
        }
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Get UI-specific configuration"""
        return {
            'window_width': self.get('window_width'),
            'window_height': self.get('window_height'),
            'font_family': self.get('font_family'),
            'font_size': self.get('font_size'),
            'theme': self.get('theme')
        }
    
    def export_config(self, filename: str) -> bool:
        """Export configuration to specified file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
            
            self.logger.info(f"Configuration exported to {filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to export configuration: {e}")
            return False
    
    def import_config(self, filename: str) -> bool:
        """Import configuration from specified file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            # Validate imported config
            defaults = self._load_default_config()
            for key in imported_config:
                if key in defaults:
                    self._config[key] = imported_config[key]
            
            self.logger.info(f"Configuration imported from {filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to import configuration: {e}")
            return False
    
    def setup_logging(self) -> None:
        """Setup logging based on configuration"""
        if not self.get('enable_logging', True):
            return
        
        log_level = getattr(logging, self.get('log_level', 'INFO').upper())
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('transcription.log'),
                logging.StreamHandler()
            ]
        )
        
        self.logger.info("Logging configured")
    
    def create_user_config_template(self) -> None:
        """Create a user-friendly configuration template"""
        template = {
            "// Audio Settings": {
                "sample_rate": "Audio sample rate (8000, 16000, 22050, 44100, 48000)",
                "channels": "Number of audio channels (1 for mono, 2 for stereo)",
                "chunk_size": "Audio buffer size (512-8192)",
                "enhance_audio": "Enable audio enhancement (true/false)"
            },
            "// Recognition Settings": {
                "recognition_engine": "Speech engine (google, azure, aws)",
                "language": "Language code (en-US, es-ES, fr-FR, etc.)",
                "api_key": "API key for selected engine",
                "filter_profanity": "Filter profanity from results (true/false)"
            },
            "// Actual Configuration": self._config
        }
        
        try:
            with open('config_template.json', 'w', encoding='utf-8') as f:
                json.dump(template, f, indent=4, ensure_ascii=False)
            
            self.logger.info("Configuration template created: config_template.json")
            
        except Exception as e:
            self.logger.error(f"Failed to create config template: {e}")
    
    def __str__(self) -> str:
        """String representation of configuration"""
        return json.dumps(self._config, indent=2)
    
    def __repr__(self) -> str:
        """Representation of configuration object"""
        return f"Config(file='{self.config_file}', keys={list(self._config.keys())})"


class ConfigManager:
    """Advanced configuration manager with profiles"""
    
    def __init__(self, config_dir: str = 'configs'):
        self.config_dir = config_dir
        self.logger = logging.getLogger(__name__)
        
        os.makedirs(config_dir, exist_ok=True)
        
        self.profiles = {}
        self.active_profile = 'default'
        
        self.load_all_profiles()
    
    def load_all_profiles(self) -> None:
        """Load all configuration profiles"""
        try:
            for filename in os.listdir(self.config_dir):
                if filename.endswith('.json'):
                    profile_name = filename[:-5]  # Remove .json extension
                    config_path = os.path.join(self.config_dir, filename)
                    
                    config = Config(config_path)
                    self.profiles[profile_name] = config
                    
            if 'default' not in self.profiles:
                self.profiles['default'] = Config(os.path.join(self.config_dir, 'default.json'))
                
        except Exception as e:
            self.logger.error(f"Failed to load profiles: {e}")
    
    def get_active_config(self) -> Config:
        """Get currently active configuration"""
        return self.profiles.get(self.active_profile, self.profiles['default'])
    
    def switch_profile(self, profile_name: str) -> bool:
        """Switch to specified profile"""
        if profile_name in self.profiles:
            self.active_profile = profile_name
            self.logger.info(f"Switched to profile: {profile_name}")
            return True
        else:
            self.logger.error(f"Profile not found: {profile_name}")
            return False
    
    def create_profile(self, profile_name: str, base_config: Optional[Config] = None) -> Config:
        """Create new configuration profile"""
        config_path = os.path.join(self.config_dir, f'{profile_name}.json')
        
        if base_config:
            new_config = Config(config_path)
            new_config.update(base_config._config)
        else:
            new_config = Config(config_path)
        
        new_config.save()
        self.profiles[profile_name] = new_config
        
        self.logger.info(f"Created profile: {profile_name}")
        return new_config
    
    def delete_profile(self, profile_name: str) -> bool:
        """Delete configuration profile"""
        if profile_name == 'default':
            self.logger.error("Cannot delete default profile")
            return False
        
        if profile_name in self.profiles:
            try:
                config_path = os.path.join(self.config_dir, f'{profile_name}.json')
                if os.path.exists(config_path):
                    os.remove(config_path)
                
                del self.profiles[profile_name]
                
                if self.active_profile == profile_name:
                    self.active_profile = 'default'
                
                self.logger.info(f"Deleted profile: {profile_name}")
                return True
                
            except Exception as e:
                self.logger.error(f"Failed to delete profile {profile_name}: {e}")
                return False
        
        return False
    
    def list_profiles(self) -> list:
        """Get list of available profiles"""
        return list(self.profiles.keys())


def test_config():
    """Test configuration functionality"""
    config = Config('test_config.json')
    
    print("Default configuration:")
    print(config)
    
    # Test setting and getting values
    config.set('test_key', 'test_value')
    print(f"Test value: {config.get('test_key')}")
    
    # Test validation
    config.validate()
    
    # Test save and load
    config.save()
    
    # Clean up
    if os.path.exists('test_config.json'):
        os.remove('test_config.json')
    
    print("Configuration test completed")


if __name__ == "__main__":
    test_config()