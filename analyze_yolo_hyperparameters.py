#!/usr/bin/env python3
"""
YOLO Hyperparameter Analyzer
Extracts all hyperparameters from YOLOv5, YOLOv8, and YOLOv10 source code
with detailed metadata including types, defaults, ranges, and choices.
"""

import json
import yaml
import re
import ast
from pathlib import Path
from typing import Dict, List, Any, Optional, Union


class HyperparameterExtractor:
    """Extract hyperparameters from YOLO repositories"""

    def __init__(self, repo_path: Path):
        self.repo_path = Path(repo_path)
        self.params = {}

    def extract_from_yaml(self, yaml_path: Path) -> Dict[str, Any]:
        """Extract parameters from YAML configuration files"""
        with open(yaml_path, "r") as f:
            content = f.read()

        # Parse YAML
        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as e:
            print(f"Error parsing {yaml_path}: {e}")
            return {}

        # Extract comments for descriptions and ranges
        lines = content.split("\n")
        param_info = {}

        for line in lines:
            # Skip empty lines and section headers
            if not line.strip() or line.strip().startswith("#") and ":" not in line:
                continue

            # Parse line with format: key: value # (type) description
            if ":" in line and not line.strip().startswith("#"):
                parts = line.split("#", 1)
                key_value = parts[0].strip()
                comment = parts[1].strip() if len(parts) > 1 else ""

                if ":" in key_value:
                    key = key_value.split(":")[0].strip()
                    value_str = key_value.split(":", 1)[1].strip()

                    if key in data:
                        value = data[key]
                        param_info[key] = self._parse_param_metadata(
                            key, value, comment
                        )

        return param_info

    def _parse_param_metadata(
        self, key: str, value: Any, comment: str
    ) -> Dict[str, Any]:
        """Parse parameter metadata from value and comment"""
        metadata = {
            "name": key,
            "default": value,
            "type": self._infer_type(value, comment),
            "description": self._extract_description(comment),
            "min": None,
            "max": None,
            "choices": None,
            "required": False,
        }

        # Extract type from comment if present
        type_match = re.search(
            r"\((\w+(?:\s*\|\s*\w+)*(?:\s*\|\s*list\[\w+\])?)\)", comment
        )
        if type_match:
            type_str = type_match.group(1)
            metadata["type"] = self._normalize_type(type_str)

        # Extract range from comment (e.g., "range 0-1", "0-0.001", etc.)
        range_patterns = [
            r"range[:\s]+(\d+\.?\d*)\s*-\s*(\d+\.?\d*)",
            r"\((\d+\.?\d*)\s*-\s*(\d+\.?\d*)\)",
            r"(\d+\.?\d*)\s*-\s*(\d+\.?\d*)\s+typical",
        ]
        for pattern in range_patterns:
            range_match = re.search(pattern, comment)
            if range_match:
                metadata["min"] = float(range_match.group(1))
                metadata["max"] = float(range_match.group(2))
                break

        # Extract choices from comment
        choices_match = re.search(r"choices?[=:\s]+\[([^\]]+)\]", comment)
        if not choices_match:
            # Try to match "format: opt1|opt2|opt3" or "e.g. opt1|opt2|opt3" pattern first (more specific)
            pipe_match = re.search(
                r"(?:e\.g\.|format|choices?)[:\s,]+([a-z0-9_]+(?:\|[a-z0-9_]+){2,})",
                comment,
                re.IGNORECASE,
            )
            if pipe_match:
                choices_str = pipe_match.group(1)
                choices = [c.strip() for c in choices_str.split("|") if c.strip()]
                if choices and len(choices) > 1:
                    metadata["choices"] = choices
                    metadata["type"] = "choice"
            else:
                # Try to match "optimizer: SGD, Adam, or auto" pattern - capture everything including after 'or'
                colon_match = re.search(
                    r":\s*([A-Za-z0-9_]+(?:,\s*[A-Za-z0-9_]+)*(?:\s+or\s+[A-Za-z0-9_]+)?)",
                    comment,
                )
                if colon_match:
                    choices_str = colon_match.group(1)
                    # Split by comma and 'or'
                    parts = re.split(r",\s*|\s+or\s+", choices_str)
                    choices = [c.strip().strip("'\"") for c in parts if c.strip()]
                    # Filter out connector words that might have been captured
                    choices = [
                        c
                        for c in choices
                        if c.lower() not in ["or", "and"] and len(c) > 1
                    ]
                    if (
                        choices
                        and len(choices) > 1
                        and all(len(c) < 30 for c in choices)
                    ):
                        metadata["choices"] = choices
                        metadata["type"] = "choice"
                else:
                    # Try to match "i.e. option1, option2, option3" pattern
                    ie_match = re.search(r"i\.e\.\s+([^,\n]+(?:,\s*[^,\n]+)+)", comment)
                    if ie_match:
                        choices_str = ie_match.group(1)
                        # Clean up choices - split by comma
                        choices = [
                            c.strip().strip("'\"")
                            for c in choices_str.split(",")
                            if c.strip()
                        ]
                        # Filter out non-choice words
                        choices = [
                            c
                            for c in choices
                            if c and not c.startswith("(") and len(c) < 50
                        ]
                        if choices and len(choices) > 1:
                            metadata["choices"] = choices
                            metadata["type"] = "choice"
        else:
            choices_str = choices_match.group(1)
            # Clean up choices
            choices = [
                c.strip().strip("'\"")
                for c in re.split(r"[,\s]+", choices_str)
                if c.strip()
            ]
            if choices:
                metadata["choices"] = choices
                metadata["type"] = "choice" if len(choices) > 1 else metadata["type"]

        # Infer constraints from parameter name and value
        metadata = self._infer_constraints(key, value, metadata)

        # If parameter has choices and default is not in choices, add it
        if metadata["choices"] and metadata["default"]:
            if (
                isinstance(metadata["default"], str)
                and metadata["default"] not in metadata["choices"]
            ):
                # Only add if it looks like a valid choice (alphanumeric, reasonable length)
                if (
                    metadata["default"].replace("_", "").isalnum()
                    and len(metadata["default"]) < 30
                ):
                    metadata["choices"].append(metadata["default"])

        return metadata

    def _infer_type(self, value: Any, comment: str = "") -> str:
        """Infer parameter type from value"""
        if value is None:
            return "string"
        elif isinstance(value, bool):
            return "bool"
        elif isinstance(value, int):
            return "int"
        elif isinstance(value, float):
            return "float"
        elif isinstance(value, list):
            return "list"
        elif isinstance(value, str):
            # Check if it's a choice type from comment
            if "choices" in comment.lower() or "i.e." in comment:
                return "choice"
            return "string"
        else:
            return "string"

    def _normalize_type(self, type_str: str) -> str:
        """Normalize type string from comment"""
        type_str = type_str.lower().strip()

        if "|" in type_str:
            # Multiple types - pick the most specific one
            types = [t.strip() for t in type_str.split("|")]
            if "float" in types:
                return "float"
            elif "int" in types:
                return "int"
            elif "str" in types:
                return "string"
            elif "list" in types:
                return "list"
            return "string"

        type_map = {
            "int": "int",
            "float": "float",
            "bool": "bool",
            "str": "string",
            "list": "list",
            "dict": "dict",
        }

        for k, v in type_map.items():
            if k in type_str:
                return v

        return "string"

    def _extract_description(self, comment: str) -> str:
        """Extract description from comment"""
        # Remove type annotation
        desc = re.sub(r"\(\w+(?:\s*\|\s*\w+)*(?:\s*\|\s*list\[\w+\])?\)", "", comment)
        # Clean up
        desc = desc.strip().strip(",")
        return desc if desc else ""

    def _infer_constraints(self, key: str, value: Any, metadata: Dict) -> Dict:
        """Infer constraints based on parameter name and common patterns"""
        key_lower = key.lower()

        # Probability parameters (0-1 range)
        if any(word in key_lower for word in ["prob", "momentum", "fraction", "ratio"]):
            if metadata["min"] is None and metadata["max"] is None:
                metadata["min"] = 0.0
                metadata["max"] = 1.0

        # Learning rate parameters
        if "lr" in key_lower or "learning" in key_lower:
            if metadata["min"] is None:
                metadata["min"] = 0.0
            if metadata["max"] is None and "lrf" not in key_lower:
                metadata["max"] = 1.0

        # Epoch parameters
        if "epoch" in key_lower and isinstance(value, (int, float)):
            if metadata["min"] is None:
                metadata["min"] = 0

        # Batch size
        if "batch" in key_lower and "size" in key_lower:
            if metadata["min"] is None:
                metadata["min"] = 1

        # Image size
        if "img" in key_lower or "imgsz" in key_lower:
            if metadata["min"] is None:
                metadata["min"] = 32

        # Workers
        if "worker" in key_lower:
            if metadata["min"] is None:
                metadata["min"] = 0

        # Degrees (rotation, shear)
        if "degree" in key_lower or "shear" in key_lower:
            if metadata["min"] is None and metadata["max"] is None:
                metadata["min"] = -180.0
                metadata["max"] = 180.0

        # Perspective
        if "perspective" in key_lower:
            if metadata["min"] is None and metadata["max"] is None:
                metadata["min"] = 0.0
                metadata["max"] = 0.001

        return metadata

    def extract_from_argparse(self, py_file: Path) -> Dict[str, Any]:
        """Extract parameters from Python argparse definitions"""
        with open(py_file, "r") as f:
            content = f.read()

        # Find argparse section
        parser_pattern = r"parser\.add_argument\([^)]+\)"
        matches = re.finditer(parser_pattern, content, re.MULTILINE | re.DOTALL)

        params = {}
        for match in matches:
            param_str = match.group(0)
            param_info = self._parse_argparse_argument(param_str)
            if param_info:
                params[param_info["name"]] = param_info

        return params

    def _parse_argparse_argument(self, arg_str: str) -> Optional[Dict[str, Any]]:
        """Parse a single argparse add_argument call"""
        # Extract argument name
        name_match = re.search(r'["\']--([^"\']+)["\']', arg_str)
        if not name_match:
            return None

        name = name_match.group(1).replace("-", "_")

        # Extract default value
        default = None
        default_match = re.search(r"default\s*=\s*([^,\)]+)", arg_str)
        if default_match:
            default_str = default_match.group(1).strip()
            default = self._eval_default(default_str)

        # Extract type
        type_str = "string"
        type_match = re.search(r"type\s*=\s*(\w+)", arg_str)
        if type_match:
            type_str = type_match.group(1)
            if type_str == "int":
                type_str = "int"
            elif type_str == "float":
                type_str = "float"
            elif type_str == "str":
                type_str = "string"

        # Check for action='store_true' (boolean)
        if 'action="store_true"' in arg_str or "action='store_true'" in arg_str:
            type_str = "bool"
            default = False if default is None else default

        # Extract choices
        choices = None
        choices_match = re.search(r"choices\s*=\s*\[([^\]]+)\]", arg_str)
        if choices_match:
            choices_str = choices_match.group(1)
            choices = [c.strip().strip("\"'") for c in choices_str.split(",")]
            type_str = "choice"

        # Extract help text
        help_text = ""
        help_match = re.search(r'help\s*=\s*["\']([^"\']+)["\']', arg_str)
        if help_match:
            help_text = help_match.group(1)

        return {
            "name": name,
            "default": default,
            "type": type_str,
            "choices": choices,
            "description": help_text,
            "min": None,
            "max": None,
            "required": False,
        }

    def _eval_default(self, default_str: str) -> Any:
        """Safely evaluate default value string"""
        default_str = default_str.strip()

        # Handle common cases
        if default_str == "None":
            return None
        elif default_str == "True":
            return True
        elif default_str == "False":
            return False
        elif default_str == '""' or default_str == "''":
            return ""
        elif default_str.startswith('"') or default_str.startswith("'"):
            return default_str.strip("\"'")

        # Try to evaluate as number
        try:
            if "." in default_str:
                return float(default_str)
            else:
                return int(default_str)
        except ValueError:
            pass

        # Return as string if can't parse
        return default_str

    def categorize_parameters(
        self, params: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        """Categorize parameters by function"""
        categories = {
            "training": {},
            "optimizer": {},
            "model_architecture": {},
            "data_augmentation": {},
            "loss_functions": {},
            "validation": {},
            "inference": {},
            "export": {},
            "logging": {},
            "system": {},
            "other": {},
        }

        for name, info in params.items():
            name_lower = name.lower()

            # Training parameters
            if any(
                word in name_lower
                for word in [
                    "epoch",
                    "batch",
                    "resume",
                    "patience",
                    "save_period",
                    "pretrained",
                    "freeze",
                    "amp",
                    "compile",
                    "time",
                    "multi_scale",
                    "rect",
                    "cos_lr",
                    "close_mosaic",
                    "fraction",
                    "deterministic",
                    "seed",
                    "single_cls",
                ]
            ):
                categories["training"][name] = info

            # Optimizer parameters
            elif any(
                word in name_lower
                for word in ["lr", "momentum", "weight_decay", "warmup", "optimizer"]
            ):
                categories["optimizer"][name] = info

            # Data augmentation
            elif any(
                word in name_lower
                for word in [
                    "hsv",
                    "flip",
                    "mosaic",
                    "mixup",
                    "rotate",
                    "degree",
                    "translate",
                    "scale",
                    "shear",
                    "perspective",
                    "copy_paste",
                    "auto_augment",
                    "erasing",
                    "crop",
                    "bgr",
                    "augment",
                    "cutmix",
                ]
            ):
                categories["data_augmentation"][name] = info

            # Loss functions
            elif any(
                word in name_lower
                for word in [
                    "box",
                    "cls",
                    "obj",
                    "iou",
                    "dfl",
                    "pose",
                    "kobj",
                    "anchor",
                    "focal",
                    "label_smoothing",
                    "nbs",
                ]
            ):
                categories["loss_functions"][name] = info

            # Validation
            elif any(
                word in name_lower
                for word in [
                    "val",
                    "conf",
                    "max_det",
                    "split",
                    "save_json",
                    "save_hybrid",
                    "plots",
                ]
            ):
                categories["validation"][name] = info

            # Inference/Prediction
            elif any(
                word in name_lower
                for word in [
                    "source",
                    "vid_stride",
                    "stream",
                    "visualize",
                    "agnostic",
                    "retina",
                    "embed",
                    "classes",
                ]
            ):
                categories["inference"][name] = info

            # Export
            elif any(
                word in name_lower
                for word in [
                    "format",
                    "keras",
                    "optimize",
                    "int8",
                    "dynamic",
                    "simplify",
                    "opset",
                    "workspace",
                    "nms",
                ]
            ):
                categories["export"][name] = info

            # Logging/Visualization
            elif any(
                word in name_lower
                for word in [
                    "show",
                    "save_txt",
                    "save_conf",
                    "save_crop",
                    "save_frames",
                    "show_labels",
                    "show_conf",
                    "show_boxes",
                    "line_width",
                    "verbose",
                    "entity",
                    "upload",
                    "bbox",
                    "artifact",
                    "ndjson",
                    "project",
                    "name",
                    "exist_ok",
                ]
            ):
                categories["logging"][name] = info

            # Model architecture
            elif any(
                word in name_lower
                for word in [
                    "model",
                    "cfg",
                    "overlap_mask",
                    "mask_ratio",
                    "dropout",
                    "weights",
                ]
            ):
                categories["model_architecture"][name] = info

            # System
            elif any(
                word in name_lower
                for word in [
                    "device",
                    "workers",
                    "cache",
                    "half",
                    "dnn",
                    "profile",
                    "local_rank",
                ]
            ):
                categories["system"][name] = info

            # Task/Mode
            elif name_lower in ["task", "mode", "data", "imgsz"]:
                categories["training"][name] = info

            # Tracker
            elif "track" in name_lower:
                categories["inference"][name] = info

            else:
                categories["other"][name] = info

        # Remove empty categories
        return {k: v for k, v in categories.items() if v}


class YOLOv5Extractor(HyperparameterExtractor):
    """Extract hyperparameters from YOLOv5"""

    def extract_all(self) -> Dict[str, Any]:
        """Extract all hyperparameters from YOLOv5"""
        all_params = {}

        # Extract from hyperparameter YAML files
        hyp_dir = self.repo_path / "data" / "hyps"
        if hyp_dir.exists():
            for yaml_file in hyp_dir.glob("*.yaml"):
                params = self.extract_from_yaml(yaml_file)
                all_params.update(params)

        # Extract from train.py argparse
        train_file = self.repo_path / "train.py"
        if train_file.exists():
            train_params = self.extract_from_argparse(train_file)
            # Merge with existing params
            for name, info in train_params.items():
                if name not in all_params:
                    all_params[name] = info
                else:
                    # Update with argparse info if more detailed
                    if not all_params[name].get("description"):
                        all_params[name]["description"] = info.get("description", "")

        # Extract from val.py argparse
        val_file = self.repo_path / "val.py"
        if val_file.exists():
            val_params = self.extract_from_argparse(val_file)
            for name, info in val_params.items():
                if name not in all_params:
                    all_params[name] = info

        return all_params


class YOLOv8v10Extractor(HyperparameterExtractor):
    """Extract hyperparameters from YOLOv8/v10 (ultralytics format)"""

    def extract_all(self) -> Dict[str, Any]:
        """Extract all hyperparameters from YOLOv8/v10"""
        all_params = {}

        # Extract from default.yaml
        default_yaml = self.repo_path / "ultralytics" / "cfg" / "default.yaml"
        if default_yaml.exists():
            params = self.extract_from_yaml(default_yaml)
            all_params.update(params)

        return all_params


def categorize_by_mode(params: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Categorize parameters by YOLO mode (train, val, predict, export, track, benchmark)"""
    mode_params = {
        "train": {},
        "val": {},
        "predict": {},
        "export": {},
        "track": {},
        "benchmark": {},
        "common": {},  # Parameters used across multiple modes
    }

    for name, info in params.items():
        name_lower = name.lower()
        desc_lower = info.get("description", "").lower()
        modes = []

        # Determine which modes use this parameter
        # Training-specific
        if (
            any(
                word in name_lower
                for word in [
                    "epoch",
                    "optimizer",
                    "lr",
                    "momentum",
                    "weight_decay",
                    "warmup",
                    "cos_lr",
                    "resume",
                    "pretrained",
                    "freeze",
                    "amp",
                    "multi_scale",
                    "patience",
                    "close_mosaic",
                    "fraction",
                    "compile",
                ]
            )
            or any(
                word in name_lower
                for word in [
                    "hsv",
                    "flip",
                    "mosaic",
                    "mixup",
                    "rotate",
                    "degree",
                    "translate",
                    "scale",
                    "shear",
                    "perspective",
                    "copy_paste",
                    "auto_augment",
                    "erasing",
                    "crop",
                    "bgr",
                    "cutmix",
                ]
            )
            or any(
                word in name_lower
                for word in [
                    "box",
                    "cls",
                    "obj",
                    "dfl",
                    "pose",
                    "kobj",
                    "anchor",
                    "focal",
                    "label_smoothing",
                    "nbs",
                ]
            )
        ):
            modes.append("train")

        # Validation-specific
        if (
            any(
                word in name_lower
                for word in [
                    "val",
                    "conf",
                    "iou",
                    "max_det",
                    "save_json",
                    "save_hybrid",
                    "split",
                ]
            )
            or "val" in desc_lower
        ):
            modes.append("val")

        # Prediction/Inference-specific
        if (
            any(
                word in name_lower
                for word in [
                    "source",
                    "vid_stride",
                    "stream",
                    "visualize",
                    "agnostic",
                    "retina",
                    "embed",
                    "classes",
                    "show",
                    "save_txt",
                    "save_conf",
                    "save_crop",
                    "save_frames",
                    "show_labels",
                    "show_conf",
                    "show_boxes",
                    "line_width",
                ]
            )
            or "predict" in desc_lower
            or "inference" in desc_lower
        ):
            modes.append("predict")

        # Export-specific
        if (
            any(
                word in name_lower
                for word in [
                    "format",
                    "keras",
                    "optimize",
                    "int8",
                    "dynamic",
                    "simplify",
                    "opset",
                    "workspace",
                    "nms",
                ]
            )
            or "export" in desc_lower
        ):
            modes.append("export")

        # Tracking-specific
        if "track" in name_lower or "track" in desc_lower:
            modes.append("track")

        # Benchmark-specific
        if (
            "benchmark" in name_lower
            or "profile" in name_lower
            or "benchmark" in desc_lower
        ):
            modes.append("benchmark")

        # Parameters used in all or most modes
        if (
            name_lower
            in [
                "task",
                "mode",
                "model",
                "data",
                "imgsz",
                "batch",
                "device",
                "workers",
                "verbose",
                "seed",
                "deterministic",
                "project",
                "name",
                "exist_ok",
                "cache",
                "single_cls",
                "rect",
                "plots",
                "save",
                "save_period",
                "half",
                "dnn",
            ]
            or not modes
        ):  # If no specific mode identified, it's likely common
            modes.append("common")

        # Add to appropriate mode categories
        if len(modes) == 1:
            mode_params[modes[0]][name] = info
        else:
            # Parameter used in multiple modes - add to common
            mode_params["common"][name] = info

    return mode_params


def save_json(data: Dict, output_path: Path):
    """Save data as formatted JSON"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(data, f, indent=2, default=str)
    print(f"✓ Saved: {output_path}")


def generate_comparison(
    v5_data: Dict, v8_data: Dict, v10_data: Dict, output_path: Path
):
    """Generate comparison JSON across YOLO versions"""

    # Get all parameter names
    all_params = set()
    all_params.update(v5_data["all_parameters"].keys())
    all_params.update(v8_data["all_parameters"].keys())
    all_params.update(v10_data["all_parameters"].keys())

    common_params = {}
    version_specific = {
        "yolov5_only": [],
        "yolov8_only": [],
        "yolov10_only": [],
        "v5_v8_common": [],
        "v8_v10_common": [],
        "v5_v10_common": [],
    }

    for param in sorted(all_params):
        in_v5 = param in v5_data["all_parameters"]
        in_v8 = param in v8_data["all_parameters"]
        in_v10 = param in v10_data["all_parameters"]

        if in_v5 and in_v8 and in_v10:
            # Common across all versions
            common_params[param] = {
                "yolov5": v5_data["all_parameters"][param],
                "yolov8": v8_data["all_parameters"][param],
                "yolov10": v10_data["all_parameters"][param],
            }
        elif in_v5 and not in_v8 and not in_v10:
            version_specific["yolov5_only"].append(
                {"name": param, "info": v5_data["all_parameters"][param]}
            )
        elif not in_v5 and in_v8 and not in_v10:
            version_specific["yolov8_only"].append(
                {"name": param, "info": v8_data["all_parameters"][param]}
            )
        elif not in_v5 and not in_v8 and in_v10:
            version_specific["yolov10_only"].append(
                {"name": param, "info": v10_data["all_parameters"][param]}
            )
        elif in_v5 and in_v8 and not in_v10:
            version_specific["v5_v8_common"].append(
                {
                    "name": param,
                    "yolov5": v5_data["all_parameters"][param],
                    "yolov8": v8_data["all_parameters"][param],
                }
            )
        elif not in_v5 and in_v8 and in_v10:
            version_specific["v8_v10_common"].append(
                {
                    "name": param,
                    "yolov8": v8_data["all_parameters"][param],
                    "yolov10": v10_data["all_parameters"][param],
                }
            )
        elif in_v5 and not in_v8 and in_v10:
            version_specific["v5_v10_common"].append(
                {
                    "name": param,
                    "yolov5": v5_data["all_parameters"][param],
                    "yolov10": v10_data["all_parameters"][param],
                }
            )

    comparison = {
        "summary": {
            "total_params_v5": v5_data["total_parameters"],
            "total_params_v8": v8_data["total_parameters"],
            "total_params_v10": v10_data["total_parameters"],
            "common_across_all": len(common_params),
            "unique_to_v5": len(version_specific["yolov5_only"]),
            "unique_to_v8": len(version_specific["yolov8_only"]),
            "unique_to_v10": len(version_specific["yolov10_only"]),
        },
        "common_parameters": common_params,
        "version_specific": version_specific,
        "category_comparison": {
            "yolov5": {k: len(v) for k, v in v5_data["categories"].items()},
            "yolov8": {k: len(v) for k, v in v8_data["categories"].items()},
            "yolov10": {k: len(v) for k, v in v10_data["categories"].items()},
        },
    }

    save_json(comparison, output_path)


def main():
    """Main function to extract hyperparameters from all YOLO versions"""

    # Setup paths
    base_path = Path(__file__).parent
    output_dir = base_path / "output"
    output_by_mode_dir = base_path / "output_by_mode"
    output_dir.mkdir(exist_ok=True)
    output_by_mode_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("YOLO Hyperparameter Extraction Tool")
    print("=" * 60)

    # Extract YOLOv5
    print("\n[1/3] Extracting YOLOv5 hyperparameters...")
    v5_extractor = YOLOv5Extractor(base_path / "yolov5")
    v5_params = v5_extractor.extract_all()
    v5_categories = v5_extractor.categorize_parameters(v5_params)

    v5_data = {
        "version": "YOLOv5",
        "total_parameters": len(v5_params),
        "all_parameters": v5_params,
        "categories": v5_categories,
    }

    save_json(v5_data, output_dir / "yolov5_hyperparameters.json")
    print(f"  Found {len(v5_params)} parameters in {len(v5_categories)} categories")

    # Extract YOLOv8
    print("\n[2/3] Extracting YOLOv8 hyperparameters...")
    v8_extractor = YOLOv8v10Extractor(base_path / "ultralytics")
    v8_params = v8_extractor.extract_all()
    v8_categories = v8_extractor.categorize_parameters(v8_params)

    v8_data = {
        "version": "YOLOv8",
        "total_parameters": len(v8_params),
        "all_parameters": v8_params,
        "categories": v8_categories,
    }

    save_json(v8_data, output_dir / "yolov8_hyperparameters.json")
    print(f"  Found {len(v8_params)} parameters in {len(v8_categories)} categories")

    # Extract YOLOv10
    print("\n[3/3] Extracting YOLOv10 hyperparameters...")
    v10_extractor = YOLOv8v10Extractor(base_path / "yolov10")
    v10_params = v10_extractor.extract_all()
    v10_categories = v10_extractor.categorize_parameters(v10_params)

    v10_data = {
        "version": "YOLOv10",
        "total_parameters": len(v10_params),
        "all_parameters": v10_params,
        "categories": v10_categories,
    }

    save_json(v10_data, output_dir / "yolov10_hyperparameters.json")
    print(f"  Found {len(v10_params)} parameters in {len(v10_categories)} categories")

    # Generate comparison
    print("\n[4/6] Generating comparison analysis...")
    generate_comparison(
        v5_data, v8_data, v10_data, output_dir / "hyperparameters_comparison.json"
    )

    # Generate mode-based organization
    print("\n[5/6] Organizing parameters by mode...")

    # YOLOv5 by mode
    v5_by_mode = categorize_by_mode(v5_params)
    v5_mode_data = {
        "version": "YOLOv5",
        "modes": {
            mode: {"count": len(params), "parameters": params}
            for mode, params in v5_by_mode.items()
            if params
        },
    }
    save_json(v5_mode_data, output_by_mode_dir / "yolov5_by_mode.json")

    # YOLOv8 by mode
    v8_by_mode = categorize_by_mode(v8_params)
    v8_mode_data = {
        "version": "YOLOv8",
        "modes": {
            mode: {"count": len(params), "parameters": params}
            for mode, params in v8_by_mode.items()
            if params
        },
    }
    save_json(v8_mode_data, output_by_mode_dir / "yolov8_by_mode.json")

    # YOLOv10 by mode
    v10_by_mode = categorize_by_mode(v10_params)
    v10_mode_data = {
        "version": "YOLOv10",
        "modes": {
            mode: {"count": len(params), "parameters": params}
            for mode, params in v10_by_mode.items()
            if params
        },
    }
    save_json(v10_mode_data, output_by_mode_dir / "yolov10_by_mode.json")

    # Generate individual mode files for easy API access
    print("\n[6/6] Generating individual mode files...")
    for version_name, mode_data in [
        ("yolov5", v5_by_mode),
        ("yolov8", v8_by_mode),
        ("yolov10", v10_by_mode),
    ]:
        version_dir = output_by_mode_dir / version_name
        version_dir.mkdir(exist_ok=True)

        for mode, params in mode_data.items():
            if params:
                mode_file_data = {
                    "mode": mode,
                    "parameter_count": len(params),
                    "parameters": params,
                }
                save_json(mode_file_data, version_dir / f"{mode}.json")

    print("\n" + "=" * 60)
    print("✓ Extraction complete!")
    print(f"  Output directory: {output_dir}")
    print(f"  Mode-based output: {output_by_mode_dir}")
    print("=" * 60)

    # Print summary
    print("\nSummary:")
    print(f"  YOLOv5:  {v5_data['total_parameters']} parameters")
    print(f"  YOLOv8:  {v8_data['total_parameters']} parameters")
    print(f"  YOLOv10: {v10_data['total_parameters']} parameters")

    print("\nMode-based organization (YOLOv8 example):")
    for mode, params in v8_by_mode.items():
        if params:
            print(f"  {mode:10s} {len(params):3d} parameters")


if __name__ == "__main__":
    main()
