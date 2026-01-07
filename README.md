# YOLO Hyperparameter Analysis

Comprehensive analysis of hyperparameters for YOLOv5, YOLOv8, and YOLOv10 model training platforms.

## Overview

This project extracts and analyzes all hyperparameters from the official YOLO repositories (v5, v8, v10) with detailed metadata including:
- Parameter types (int, float, bool, string, choice)
- Default values
- Valid ranges (min/max)
- Available choices for categorical parameters
- Descriptions
- Categorization by function

## Results Summary

- **YOLOv5**: 83 parameters across 9 categories
- **YOLOv8**: 105 parameters across 11 categories
- **YOLOv10**: 106 parameters across 11 categories

### Parameter Categories

1. **Training**: epochs, batch size, patience, resume, etc.
2. **Optimizer**: learning rates, momentum, weight decay, optimizer type
3. **Model Architecture**: model paths, dropout, mask settings
4. **Data Augmentation**: HSV, flip, mosaic, mixup, rotation, etc.
5. **Loss Functions**: box, cls, dfl, pose loss gains
6. **Validation**: confidence threshold, IoU, max detections
7. **Inference**: source, augmentation, class filtering
8. **Export**: format options, optimization settings
9. **Logging**: save options, visualization settings
10. **System**: device, workers, cache settings

## Directory Structure

```
.
├── yolov5/                      # YOLOv5 repository
├── ultralytics/                 # YOLOv8 repository
├── yolov10/                     # YOLOv10 repository
├── output/                      # Generated JSON files (by category)
│   ├── yolov5_hyperparameters.json
│   ├── yolov8_hyperparameters.json
│   ├── yolov10_hyperparameters.json
│   └── hyperparameters_comparison.json
├── output_by_mode/              # Parameters organized by YOLO mode
│   ├── yolov5/
│   │   ├── train.json           # Training mode parameters
│   │   ├── val.json             # Validation mode parameters
│   │   ├── predict.json         # Prediction/inference mode parameters
│   │   └── common.json          # Common parameters across modes
│   ├── yolov8/
│   │   ├── train.json
│   │   ├── val.json
│   │   ├── predict.json
│   │   ├── export.json          # Export mode parameters
│   │   ├── track.json           # Tracking mode parameters
│   │   ├── benchmark.json       # Benchmark mode parameters
│   │   └── common.json
│   ├── yolov10/
│   │   ├── train.json
│   │   ├── val.json
│   │   ├── predict.json
│   │   ├── export.json
│   │   ├── track.json
│   │   ├── benchmark.json
│   │   └── common.json
│   ├── yolov5_by_mode.json      # All modes in one file
│   ├── yolov8_by_mode.json
│   └── yolov10_by_mode.json
├── analyze_yolo_hyperparameters.py
├── requirements.txt
└── README.md
```

## Installation

```bash
pip install -r requirements.txt
```

No additional dependencies required - the analysis script uses Python standard library plus PyYAML.

## Usage

### Run the Analysis

```bash
python3 analyze_yolo_hyperparameters.py
```

This will:
1. Extract hyperparameters from YOLOv5 source code
2. Extract hyperparameters from YOLOv8 source code
3. Extract hyperparameters from YOLOv10 source code
4. Generate comparison analysis across versions
5. **Organize parameters by mode (train, val, predict, export, track, benchmark)**
6. Save all results to `output/` and `output_by_mode/` directories

### Output Files

#### Individual Version Files

Each version file (`yolov5_hyperparameters.json`, etc.) contains:

```json
{
  "version": "YOLOv8",
  "total_parameters": 105,
  "all_parameters": {
    "epochs": {
      "name": "epochs",
      "default": 100,
      "type": "int",
      "description": "number of epochs to train for",
      "min": 0,
      "max": null,
      "choices": null,
      "required": false
    },
    "optimizer": {
      "name": "optimizer",
      "default": "auto",
      "type": "choice",
      "description": "optimizer: SGD, Adam, Adamax, AdamW, NAdam, RAdam, RMSProp, or auto",
      "min": null,
      "max": null,
      "choices": ["SGD", "Adam", "Adamax", "AdamW", "NAdam", "RAdam", "RMSProp", "auto"],
      "required": false
    }
  },
  "categories": {
    "training": { ... },
    "optimizer": { ... },
    ...
  }
}
```

#### Mode-Based Files (NEW!)

Files in `output_by_mode/` are organized by YOLO mode for easier API integration:

**Individual Mode Files** (e.g., `output_by_mode/yolov8/train.json`):
```json
{
  "mode": "train",
  "parameter_count": 40,
  "parameters": {
    "epochs": { ... },
    "lr0": { ... },
    "optimizer": { ... },
    ...
  }
}
```

**All Modes in One File** (e.g., `output_by_mode/yolov8_by_mode.json`):
```json
{
  "version": "YOLOv8",
  "modes": {
    "train": {
      "count": 40,
      "parameters": { ... }
    },
    "val": {
      "count": 5,
      "parameters": { ... }
    },
    "predict": {
      "count": 13,
      "parameters": { ... }
    },
    ...
  }
}
```

**Available Modes:**
- **train**: Training-specific parameters (epochs, optimizer, augmentation, loss functions)
- **val**: Validation parameters (confidence thresholds, IoU, metrics)
- **predict**: Inference/prediction parameters (source, visualization, filtering)
- **export**: Model export parameters (formats, optimization)
- **track**: Object tracking parameters
- **benchmark**: Performance benchmarking parameters
- **common**: Parameters used across multiple modes (device, batch, model, etc.)

#### Comparison File

`hyperparameters_comparison.json` contains:

```json
{
  "summary": {
    "total_params_v5": 83,
    "total_params_v8": 105,
    "total_params_v10": 106,
    "common_across_all": 51,
    "unique_to_v5": 30,
    "unique_to_v8": 3,
    "unique_to_v10": 2
  },
  "common_parameters": { ... },
  "version_specific": {
    "yolov5_only": [...],
    "yolov8_only": [...],
    "yolov10_only": [...],
    ...
  },
  "category_comparison": { ... }
}
```

## Use Cases for Backend Integration

### 1. Mode-Specific API Endpoints (NEW!)

```python
import json
from pathlib import Path

class YOLOModeValidator:
    """Validator for specific YOLO modes"""
    
    def __init__(self, version='v8', mode='train'):
        """Load parameters for specific mode"""
        mode_file = Path(f'output_by_mode/yolo{version}/{mode}.json')
        with open(mode_file) as f:
            self.config = json.load(f)
        
        self.mode = mode
        self.version = version
        self.params = self.config['parameters']
    
    def validate(self, user_params):
        """Validate parameters for this specific mode"""
        errors = []
        for name, value in user_params.items():
            if name not in self.params:
                errors.append(f"Parameter '{name}' not valid for {self.mode} mode")
        return len(errors) == 0, errors
    
    def get_defaults(self):
        """Get default configuration for this mode"""
        return {name: info['default'] for name, info in self.params.items()}

# Example: Training endpoint
@app.route('/api/yolo/v8/train', methods=['POST'])
def train_yolov8():
    validator = YOLOModeValidator('v8', 'train')
    user_config = request.json
    
    valid, errors = validator.validate(user_config)
    if not valid:
        return jsonify({'errors': errors}), 400
    
    config = validator.get_defaults()
    config.update(user_config)
    return start_training(config)

# Example: Inference endpoint
@app.route('/api/yolo/v8/predict', methods=['POST'])
def predict_yolov8():
    validator = YOLOModeValidator('v8', 'predict')
    # ... similar validation
```

### 2. API Request Validation

```python
import json

# Load hyperparameters
with open('output/yolov8_hyperparameters.json') as f:
    yolov8_params = json.load(f)

def validate_training_params(user_params):
    """Validate user-provided training parameters"""
    for param_name, param_value in user_params.items():
        if param_name not in yolov8_params['all_parameters']:
            raise ValueError(f"Unknown parameter: {param_name}")
        
        param_info = yolov8_params['all_parameters'][param_name]
        
        # Type validation
        if param_info['type'] == 'int' and not isinstance(param_value, int):
            raise TypeError(f"{param_name} must be int")
        
        # Range validation
        if param_info['min'] is not None and param_value < param_info['min']:
            raise ValueError(f"{param_name} must be >= {param_info['min']}")
        if param_info['max'] is not None and param_value > param_info['max']:
            raise ValueError(f"{param_name} must be <= {param_info['max']}")
        
        # Choice validation
        if param_info['choices'] and param_value not in param_info['choices']:
            raise ValueError(f"{param_name} must be one of {param_info['choices']}")
```

### 2. Form Generation for Training UI

```python
def generate_form_fields():
    """Generate UI form fields with proper constraints"""
    with open('output/yolov8_hyperparameters.json') as f:
        params = json.load(f)
    
    form_fields = []
    
    for category, params_dict in params['categories'].items():
        for param_name, param_info in params_dict.items():
            field = {
                'name': param_name,
                'label': param_name.replace('_', ' ').title(),
                'type': param_info['type'],
                'default': param_info['default'],
                'description': param_info['description'],
                'required': param_info['required']
            }
            
            if param_info['type'] == 'choice':
                field['options'] = param_info['choices']
            elif param_info['type'] in ['int', 'float']:
                field['min'] = param_info['min']
                field['max'] = param_info['max']
            
            form_fields.append(field)
    
    return form_fields
```

### 3. Auto-completion / Suggestions

```python
def get_parameter_suggestions(partial_name):
    """Get parameter suggestions for autocomplete"""
    with open('output/yolov8_hyperparameters.json') as f:
        params = json.load(f)
    
    suggestions = []
    for param_name, param_info in params['all_parameters'].items():
        if partial_name.lower() in param_name.lower():
            suggestions.append({
                'name': param_name,
                'description': param_info['description'],
                'default': param_info['default']
            })
    
    return suggestions
```

### 4. Documentation Generation

```python
def generate_api_docs():
    """Generate API documentation with parameter details"""
    with open('output/yolov8_hyperparameters.json') as f:
        params = json.load(f)
    
    docs = []
    for category, params_dict in params['categories'].items():
        docs.append(f"\n## {category.replace('_', ' ').title()}\n")
        
        for param_name, param_info in params_dict.items():
            docs.append(f"\n### `{param_name}`\n")
            docs.append(f"- **Type**: {param_info['type']}\n")
            docs.append(f"- **Default**: `{param_info['default']}`\n")
            
            if param_info['description']:
                docs.append(f"- **Description**: {param_info['description']}\n")
            
            if param_info['choices']:
                docs.append(f"- **Choices**: {', '.join(map(str, param_info['choices']))}\n")
            
            if param_info['min'] is not None or param_info['max'] is not None:
                min_val = param_info['min'] if param_info['min'] is not None else '−∞'
                max_val = param_info['max'] if param_info['max'] is not None else '∞'
                docs.append(f"- **Range**: [{min_val}, {max_val}]\n")
    
    return ''.join(docs)
```

## Key Findings

### Common Parameters Across All Versions (51 parameters)

Parameters like `epochs`, `batch`, `lr0`, `momentum`, `optimizer`, augmentation settings, etc. are consistent across all three YOLO versions.

### Version-Specific Changes

- **YOLOv5 unique (30 params)**: Includes parameters specific to the older architecture
- **YOLOv8 new features (3 params)**: Added parameters for new capabilities
- **YOLOv10 enhancements (2 params)**: Latest optimizations and features

### Evolution Highlights

1. **Optimizer Choices**: YOLOv5 supports 3 optimizers, while v8/v10 support 8 (including NAdam, RAdam, RMSProp)
2. **Export Formats**: Expanded from basic formats to 16+ export options
3. **Augmentation**: More sophisticated augmentation strategies in newer versions
4. **Default Values**: Some defaults changed between versions (e.g., epochs: 300 in v5 → 100 in v8/v10)

## Parameter Metadata Fields

Each parameter includes:

| Field | Description | Example |
|-------|-------------|---------|
| `name` | Parameter name | "epochs" |
| `type` | Data type | "int", "float", "bool", "string", "choice" |
| `default` | Default value | 100 |
| `min` | Minimum value (numeric types) | 1 |
| `max` | Maximum value (numeric types) | null (unbounded) |
| `choices` | Valid options (choice type) | ["SGD", "Adam", "auto"] |
| `description` | Human-readable description | "number of epochs to train for" |
| `required` | Whether parameter is mandatory | false |

## Extraction Methodology

The analysis script:

1. **Parses YAML configurations**: Extracts default values and inline comments
2. **Analyzes argparse definitions**: Captures command-line argument specifications
3. **Extracts validation logic**: Identifies constraints from source code
4. **Infers constraints**: Applies heuristics for common parameter patterns
5. **Categorizes parameters**: Groups by functional area for easier navigation

## Contributing

To update the analysis after YOLO updates:

1. Pull latest changes in the YOLO repositories:
   ```bash
   cd yolov5 && git pull origin master && cd ..
   cd ultralytics && git pull origin main && cd ..
   cd yolov10 && git pull origin main && cd ..
   ```

2. Re-run the analysis:
   ```bash
   python3 analyze_yolo_hyperparameters.py
   ```

## License

This analysis tool is provided for research and integration purposes. Please refer to the individual YOLO repositories for their respective licenses:

- YOLOv5: AGPL-3.0
- YOLOv8: AGPL-3.0
- YOLOv10: AGPL-3.0

## References

- [YOLOv5 Repository](https://github.com/ultralytics/yolov5)
- [YOLOv8 Repository](https://github.com/ultralytics/ultralytics)
- [YOLOv10 Repository](https://github.com/THU-MIG/yolov10)

## Contact

For questions about integrating this data into your training platform backend, refer to the use case examples above or examine the generated JSON files for the complete parameter specifications.

