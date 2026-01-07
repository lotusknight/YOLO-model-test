"""
Example: Using YOLO Hyperparameter Data in Your Backend
========================================================

This example demonstrates how to integrate the extracted YOLO hyperparameters
into your model training platform backend.
"""

import json
from pathlib import Path


class YOLOParameterValidator:
    """Validator for YOLO training parameters"""
    
    def __init__(self, yolo_version='v8'):
        """Load hyperparameter definitions for specified YOLO version"""
        version_map = {
            'v5': 'yolov5_hyperparameters.json',
            'v8': 'yolov8_hyperparameters.json',
            'v10': 'yolov10_hyperparameters.json'
        }
        
        json_file = Path(__file__).parent / 'output' / version_map[yolo_version]
        with open(json_file, 'r') as f:
            self.config = json.load(f)
        
        self.params = self.config['all_parameters']
        self.version = yolo_version
    
    def validate_parameter(self, name, value):
        """Validate a single parameter"""
        if name not in self.params:
            return False, f"Unknown parameter: {name}"
        
        param = self.params[name]
        
        # Type validation
        if param['type'] == 'int':
            if not isinstance(value, int):
                return False, f"{name} must be an integer"
        elif param['type'] == 'float':
            if not isinstance(value, (int, float)):
                return False, f"{name} must be a number"
        elif param['type'] == 'bool':
            if not isinstance(value, bool):
                return False, f"{name} must be boolean"
        elif param['type'] == 'choice':
            if value not in param['choices']:
                return False, f"{name} must be one of {param['choices']}"
        
        # Range validation
        if param['min'] is not None and value < param['min']:
            return False, f"{name} must be >= {param['min']}"
        if param['max'] is not None and value > param['max']:
            return False, f"{name} must be <= {param['max']}"
        
        return True, "Valid"
    
    def validate_config(self, config_dict):
        """Validate a complete configuration dictionary"""
        errors = []
        
        for name, value in config_dict.items():
            valid, message = self.validate_parameter(name, value)
            if not valid:
                errors.append(message)
        
        return len(errors) == 0, errors
    
    def get_defaults(self, category=None):
        """Get default values for parameters"""
        if category:
            params = self.config['categories'].get(category, {})
        else:
            params = self.params
        
        return {name: info['default'] for name, info in params.items()}
    
    def get_parameter_info(self, name):
        """Get complete information about a parameter"""
        return self.params.get(name)
    
    def list_categories(self):
        """List all parameter categories"""
        return list(self.config['categories'].keys())
    
    def get_category_params(self, category):
        """Get all parameters in a category"""
        return self.config['categories'].get(category, {})


# Example 1: Validate user-provided training configuration
def example_validation():
    print("=" * 70)
    print("Example 1: Parameter Validation")
    print("=" * 70)
    
    validator = YOLOParameterValidator('v8')
    
    # User's training configuration
    user_config = {
        'epochs': 300,
        'batch': 32,
        'optimizer': 'Adam',
        'lr0': 0.001,
        'imgsz': 640,
        'mosaic': 0.8
    }
    
    print("\nValidating configuration:")
    for param, value in user_config.items():
        valid, message = validator.validate_parameter(param, value)
        status = "✓" if valid else "✗"
        print(f"  {status} {param} = {value}: {message}")
    
    # Try invalid values
    print("\nTesting invalid values:")
    test_invalid = [
        ('epochs', -10),      # Below minimum
        ('optimizer', 'InvalidOpt'),  # Not in choices
        ('lr0', 2.0),         # Above maximum
    ]
    
    for param, value in test_invalid:
        valid, message = validator.validate_parameter(param, value)
        print(f"  ✗ {param} = {value}: {message}")


# Example 2: Generate form fields for UI
def example_form_generation():
    print("\n" + "=" * 70)
    print("Example 2: Dynamic Form Generation")
    print("=" * 70)
    
    validator = YOLOParameterValidator('v8')
    
    # Get training parameters
    training_params = validator.get_category_params('training')
    
    print("\nTraining Configuration Form Fields:\n")
    
    for name, info in list(training_params.items())[:5]:  # Show first 5
        print(f"Field: {name}")
        print(f"  Type: {info['type']}")
        print(f"  Default: {info['default']}")
        if info['description']:
            print(f"  Description: {info['description']}")
        if info['choices']:
            print(f"  Options: {info['choices']}")
        if info['min'] is not None or info['max'] is not None:
            print(f"  Range: [{info['min']}, {info['max']}]")
        print()


# Example 3: Compare parameters across versions
def example_version_comparison():
    print("=" * 70)
    print("Example 3: Cross-Version Comparison")
    print("=" * 70)
    
    # Load comparison data
    with open('output/hyperparameters_comparison.json', 'r') as f:
        comparison = json.load(f)
    
    print("\nParameter Evolution:")
    print(f"  Common across all versions: {comparison['summary']['common_across_all']}")
    print(f"  YOLOv5 unique:              {comparison['summary']['unique_to_v5']}")
    print(f"  YOLOv8 unique:              {comparison['summary']['unique_to_v8']}")
    print(f"  YOLOv10 unique:             {comparison['summary']['unique_to_v10']}")
    
    # Show optimizer evolution
    print("\nOptimizer parameter evolution:")
    if 'optimizer' in comparison['common_parameters']:
        opt = comparison['common_parameters']['optimizer']
        for version in ['yolov5', 'yolov8', 'yolov10']:
            if version in opt:
                v = opt[version]
                print(f"\n  {version.upper()}:")
                print(f"    Default: {v['default']}")
                print(f"    Choices: {', '.join(v['choices'])}")


# Example 4: Get recommended configurations
def example_configuration_presets():
    print("\n" + "=" * 70)
    print("Example 4: Configuration Presets")
    print("=" * 70)
    
    validator = YOLOParameterValidator('v8')
    
    # Create different training presets
    presets = {
        'quick_test': {
            'epochs': 10,
            'batch': 16,
            'imgsz': 640,
            'optimizer': 'Adam',
            'lr0': 0.001,
        },
        'production': {
            'epochs': 300,
            'batch': 32,
            'imgsz': 1280,
            'optimizer': 'AdamW',
            'lr0': 0.001,
            'patience': 50,
        }
    }
    
    print("\nAvailable Training Presets:\n")
    
    for preset_name, config in presets.items():
        print(f"{preset_name.upper()}:")
        valid, errors = validator.validate_config(config)
        
        if valid:
            print("  ✓ Valid configuration")
            for param, value in config.items():
                info = validator.get_parameter_info(param)
                print(f"    - {param}: {value} ({info['description'][:50]}...)")
        else:
            print("  ✗ Invalid configuration:")
            for error in errors:
                print(f"    - {error}")
        print()


# Example 5: API endpoint example
def example_api_endpoint():
    print("=" * 70)
    print("Example 5: API Endpoint Integration")
    print("=" * 70)
    
    # Simulated Flask/FastAPI endpoint
    print("\nPseudo-code for API endpoint:\n")
    
    code = '''
from flask import Flask, request, jsonify

app = Flask(__name__)
validator = YOLOParameterValidator('v8')

@app.route('/api/train', methods=['POST'])
def start_training():
    """Start YOLO model training with validated parameters"""
    
    # Get user configuration
    user_config = request.json.get('config', {})
    
    # Validate parameters
    valid, errors = validator.validate_config(user_config)
    
    if not valid:
        return jsonify({
            'status': 'error',
            'errors': errors
        }), 400
    
    # Merge with defaults
    full_config = validator.get_defaults()
    full_config.update(user_config)
    
    # Start training job (pseudo-code)
    job_id = start_training_job(full_config)
    
    return jsonify({
        'status': 'success',
        'job_id': job_id,
        'config': full_config
    })

@app.route('/api/parameters', methods=['GET'])
def get_parameters():
    """Get available parameters with metadata"""
    
    category = request.args.get('category')
    
    if category:
        params = validator.get_category_params(category)
    else:
        params = validator.params
    
    return jsonify({
        'version': validator.version,
        'parameters': params,
        'categories': validator.list_categories()
    })
    '''
    
    print(code)


if __name__ == '__main__':
    # Run all examples
    example_validation()
    example_form_generation()
    example_version_comparison()
    example_configuration_presets()
    example_api_endpoint()
    
    print("\n" + "=" * 70)
    print("✓ All examples completed successfully!")
    print("=" * 70)

