#!/usr/bin/env python3
"""
Installation Test Script
Quick test to verify all components are working correctly
"""

import sys
import time
import traceback
from typing import Dict, Any


def test_imports() -> Dict[str, Any]:
    """Test all required imports"""
    print("Testing imports...")
    results = {}
    
    # Core Python modules
    try:
        import tkinter as tk
        import threading
        import queue
        import json
        import os
        results['tkinter'] = True
        print("✅ Core Python modules")
    except ImportError as e:
        results['tkinter'] = False
        print(f"❌ Core Python modules: {e}")
    
    # NumPy
    try:
        import numpy as np
        results['numpy'] = True
        print("✅ NumPy")
    except ImportError as e:
        results['numpy'] = False
        print(f"❌ NumPy: {e}")
    
    # PyAudio
    try:
        import pyaudio
        results['pyaudio'] = True
        print("✅ PyAudio")
    except ImportError as e:
        results['pyaudio'] = False
        print(f"❌ PyAudio: {e}")
    
    # SpeechRecognition
    try:
        import speech_recognition as sr
        results['speech_recognition'] = True
        print("✅ SpeechRecognition")
    except ImportError as e:
        results['speech_recognition'] = False
        print(f"❌ SpeechRecognition: {e}")
    
    # Optional dependencies
    try:
        import requests
        results['requests'] = True
        print("✅ Requests")
    except ImportError as e:
        results['requests'] = False
        print(f"❌ Requests: {e}")
    
    return results


def test_our_modules() -> Dict[str, Any]:
    """Test our custom modules"""
    print("\nTesting custom modules...")
    results = {}
    
    # Config module
    try:
        from config import Config
        config = Config()
        results['config'] = True
        print("✅ Config module")
    except Exception as e:
        results['config'] = False
        print(f"❌ Config module: {e}")
    
    # Audio capture module
    try:
        from audio_capture import AudioCapture
        if 'config' in results and results['config']:
            audio_capture = AudioCapture(config)
            results['audio_capture'] = True
            print("✅ Audio capture module")
        else:
            results['audio_capture'] = False
            print("❌ Audio capture module: Config required")
    except Exception as e:
        results['audio_capture'] = False
        print(f"❌ Audio capture module: {e}")
    
    # Speech recognition module
    try:
        from speech_recognition_module import SpeechRecognizer
        if 'config' in results and results['config']:
            speech_recognizer = SpeechRecognizer(config)
            results['speech_recognition_module'] = True
            print("✅ Speech recognition module")
        else:
            results['speech_recognition_module'] = False
            print("❌ Speech recognition module: Config required")
    except Exception as e:
        results['speech_recognition_module'] = False
        print(f"❌ Speech recognition module: {e}")
    
    return results


def test_audio_devices() -> Dict[str, Any]:
    """Test audio device detection"""
    print("\nTesting audio devices...")
    results = {}
    
    try:
        import pyaudio
        pa = pyaudio.PyAudio()
        
        device_count = pa.get_device_count()
        input_devices = []
        output_devices = []
        
        for i in range(device_count):
            device_info = pa.get_device_info_by_index(i)
            if device_info['maxInputChannels'] > 0:
                input_devices.append(device_info['name'])
            if device_info['maxOutputChannels'] > 0:
                output_devices.append(device_info['name'])
        
        pa.terminate()
        
        results['total_devices'] = device_count
        results['input_devices'] = len(input_devices)
        results['output_devices'] = len(output_devices)
        results['device_detection'] = True
        
        print(f"✅ Found {device_count} total audio devices")
        print(f"   📺 {len(input_devices)} input devices")
        print(f"   🔊 {len(output_devices)} output devices")
        
        if input_devices:
            print("   Input devices:")
            for i, device in enumerate(input_devices[:3]):  # Show first 3
                print(f"     {i+1}. {device}")
        
    except Exception as e:
        results['device_detection'] = False
        print(f"❌ Audio device detection failed: {e}")
    
    return results


def test_config_system() -> Dict[str, Any]:
    """Test configuration system"""
    print("\nTesting configuration system...")
    results = {}
    
    try:
        from config import Config
        
        # Test config creation
        config = Config('test_config.json')
        results['config_creation'] = True
        
        # Test setting and getting values
        config.set('test_key', 'test_value')
        value = config.get('test_key')
        results['config_operations'] = (value == 'test_value')
        
        # Test validation
        validation_result = config.validate()
        results['config_validation'] = validation_result
        
        # Test save and load
        save_result = config.save()
        results['config_save'] = save_result
        
        # Cleanup
        import os
        if os.path.exists('test_config.json'):
            os.remove('test_config.json')
        
        if all([results['config_creation'], results['config_operations'], 
                results['config_validation'], results['config_save']]):
            print("✅ Configuration system working correctly")
            results['config_system'] = True
        else:
            print("❌ Configuration system has issues")
            results['config_system'] = False
        
    except Exception as e:
        results['config_system'] = False
        print(f"❌ Configuration system test failed: {e}")
    
    return results


def test_gui_creation() -> Dict[str, Any]:
    """Test GUI creation (without displaying)"""
    print("\nTesting GUI creation...")
    results = {}
    
    try:
        import tkinter as tk
        from tkinter import ttk
        
        # Create a test window
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Test basic widgets
        test_frame = ttk.Frame(root)
        test_label = ttk.Label(test_frame, text="Test")
        test_button = ttk.Button(test_frame, text="Test Button")
        test_entry = ttk.Entry(test_frame)
        
        # Test text widget
        import tkinter.scrolledtext as scrolledtext
        test_text = scrolledtext.ScrolledText(test_frame, height=5)
        
        root.destroy()
        
        results['gui_creation'] = True
        print("✅ GUI components can be created")
        
    except Exception as e:
        results['gui_creation'] = False
        print(f"❌ GUI creation failed: {e}")
    
    return results


def test_threading() -> Dict[str, Any]:
    """Test threading functionality"""
    print("\nTesting threading...")
    results = {}
    
    try:
        import threading
        import queue
        import time
        
        test_queue = queue.Queue()
        test_result = {'success': False}
        
        def test_thread():
            time.sleep(0.1)
            test_queue.put("Thread test successful")
            test_result['success'] = True
        
        thread = threading.Thread(target=test_thread, daemon=True)
        thread.start()
        thread.join(timeout=1.0)
        
        if test_result['success'] and not test_queue.empty():
            message = test_queue.get()
            results['threading'] = True
            print("✅ Threading system working")
        else:
            results['threading'] = False
            print("❌ Threading test failed")
        
    except Exception as e:
        results['threading'] = False
        print(f"❌ Threading test failed: {e}")
    
    return results


def test_file_operations() -> Dict[str, Any]:
    """Test file I/O operations"""
    print("\nTesting file operations...")
    results = {}
    
    try:
        import json
        import os
        
        # Test JSON operations
        test_data = {'test': 'data', 'number': 123}
        test_file = 'test_file.json'
        
        # Write test
        with open(test_file, 'w') as f:
            json.dump(test_data, f)
        
        # Read test
        with open(test_file, 'r') as f:
            loaded_data = json.load(f)
        
        # Verify
        if loaded_data == test_data:
            results['file_operations'] = True
            print("✅ File operations working")
        else:
            results['file_operations'] = False
            print("❌ File data mismatch")
        
        # Cleanup
        if os.path.exists(test_file):
            os.remove(test_file)
        
    except Exception as e:
        results['file_operations'] = False
        print(f"❌ File operations failed: {e}")
    
    return results


def run_comprehensive_test():
    """Run all tests and provide summary"""
    print("🧪 REAL-TIME TRANSCRIPTION - INSTALLATION TEST")
    print("=" * 60)
    
    all_results = {}
    
    test_functions = [
        ("Import Tests", test_imports),
        ("Custom Module Tests", test_our_modules),
        ("Audio Device Tests", test_audio_devices),
        ("Configuration Tests", test_config_system),
        ("GUI Creation Tests", test_gui_creation),
        ("Threading Tests", test_threading),
        ("File Operation Tests", test_file_operations),
    ]
    
    for test_name, test_func in test_functions:
        print(f"\n📋 {test_name}")
        print("-" * 40)
        try:
            results = test_func()
            all_results[test_name] = results
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            traceback.print_exc()
            all_results[test_name] = {'exception': str(e)}
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    critical_tests = [
        'Import Tests',
        'Custom Module Tests',
        'Audio Device Tests'
    ]
    
    critical_passed = 0
    total_critical = len(critical_tests)
    
    for test_name, results in all_results.items():
        if isinstance(results, dict) and 'exception' not in results:
            passed_count = sum(1 for v in results.values() if v is True)
            total_count = len(results)
            
            if total_count > 0:
                percentage = (passed_count / total_count) * 100
                status = "✅ PASS" if percentage >= 80 else "⚠️  PARTIAL" if percentage >= 50 else "❌ FAIL"
                print(f"{test_name:.<30} {status} ({passed_count}/{total_count})")
                
                if test_name in critical_tests and percentage >= 80:
                    critical_passed += 1
            else:
                print(f"{test_name:.<30} ❓ NO TESTS")
        else:
            print(f"{test_name:.<30} ❌ ERROR")
    
    print("\n" + "=" * 60)
    
    if critical_passed == total_critical:
        print("🎉 INSTALLATION SUCCESSFUL!")
        print("All critical components are working correctly.")
        print("You can now run 'python main.py' to start the application.")
    elif critical_passed >= 2:
        print("⚠️  PARTIAL SUCCESS")
        print("Most components are working, but some issues were detected.")
        print("The application might work with limited functionality.")
    else:
        print("❌ INSTALLATION ISSUES DETECTED")
        print("Critical components are not working correctly.")
        print("Please resolve the issues before running the application.")
    
    print("\n💡 Troubleshooting tips:")
    print("- Ensure all dependencies are installed: pip install -r requirements.txt")
    print("- Check system audio drivers and permissions")
    print("- Run setup.py if you haven't already")


def quick_test():
    """Quick test of essential functionality"""
    print("⚡ Quick Installation Test")
    print("-" * 30)
    
    essential_imports = ['tkinter', 'numpy', 'pyaudio', 'speech_recognition']
    passed = 0
    
    for module in essential_imports:
        try:
            if module == 'tkinter':
                import tkinter
            elif module == 'numpy':
                import numpy
            elif module == 'pyaudio':
                import pyaudio
            elif module == 'speech_recognition':
                import speech_recognition
            
            print(f"✅ {module}")
            passed += 1
        except ImportError:
            print(f"❌ {module}")
    
    if passed == len(essential_imports):
        print("\n🎉 Quick test PASSED! Ready to run the application.")
    else:
        print(f"\n⚠️  Quick test PARTIAL ({passed}/{len(essential_imports)})")
        print("Run 'python test_installation.py --full' for detailed analysis")


def main():
    """Main test function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help":
            print("Installation Test Script")
            print("Usage: python test_installation.py [options]")
            print("Options:")
            print("  --help    Show this help message")
            print("  --full    Run comprehensive tests (default)")
            print("  --quick   Run quick essential tests only")
            return
        
        if sys.argv[1] == "--quick":
            quick_test()
            return
    
    run_comprehensive_test()


if __name__ == "__main__":
    main()