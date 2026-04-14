# Здесь будет логика сравнения эталона и кода

from typing import Dict, Any, List
from models import RequirementsDocument


class Comparator:
    def __init__(self, requirements: RequirementsDocument, code_state: Dict[str, Any]):
        self.requirements = requirements
        self.code_state = code_state
        self.report = []

        self.type_mapping = {
            "uuid": "UUID",
            "string": "str",
            "integer": "int",
            "boolean": "bool",
        }

    def compare(self) -> List[str]:
        """Entrypoint method"""
        self._compare_models()
        self._compare_endpoints()
        return self.report

    def _compare_models(self):
        """Function that compares requirements for data models with their realization"""
        extracted_models_dict = {
            m["target_class"]: m for m in self.code_state.get("extracted_models", [])
        }

        for req_model in self.requirements.models:
            if req_model.entity_name not in extracted_models_dict:
                self.report.append(
                    f"[ERROR] Entity '{req_model.entity_name}' is described in requirements but not presented in code"
                )
                continue

            actual_model = extracted_models_dict[req_model.entity_name]
            actual_fields_dict = {f["name"]: f for f in actual_model["fields"]}

            for req_field in req_model.fields:
                if req_field.name not in actual_fields_dict:
                    self.report.append(
                        f"[ERROR] Entity '{req_model.entity_name}' lacks field '{req_field.name}' that is described in requirements"
                    )
                    continue

                actual_field = actual_fields_dict[req_field.name]
                expected_type = self.type_mapping.get(req_field.type, req_field.type)

                if actual_field["python_type"] != expected_type:
                    self.report.append(
                        f"[ERROR] Wrong field type for '{req_field.name}' in '{req_model.entity_name}'"
                        f"Expected: {expected_type}"
                        f"Actual: {actual_field['python_type']}"
                    )

    def _compare_endpoints(self):
        """Function that compares requirements for endpoints with their realization"""
        extracted_endpoints_dict = {
            f"{e['method']} {e['path']}": e
            for e in self.code_state.get("extracted_endpoints", [])
        }

        for req_endpoint in self.requirements.endpoints:
            endpoint_key = f"{req_endpoint.method.upper()} {req_endpoint.path}"

            if endpoint_key not in extracted_endpoints_dict:
                self.report.append(
                    f"[ERROR] Endpoint '{endpoint_key}' is described in requirements but not implemented"
                )
                continue

            actual_endpoint = extracted_endpoints_dict[endpoint_key]

            if (
                not actual_endpoint["docstring"]
                or req_endpoint.business_intent not in actual_endpoint["docstring"]
            ):
                self.report.append(
                    f"[ERROR] Business intent '{req_endpoint.business_intent}' is not presented in '{endpoint_key}' docstring"
                )

            actual_args_dict = {
                arg["name"]: arg for arg in actual_endpoint["request_args"]
            }

            # TODO: Currently gathering all of parameters in a single dict. Need to split into query and body parameters
            all_req_params = (
                req_endpoint.request.query_params + req_endpoint.request.body_params
            )

            for req_param in all_req_params:
                if req_param.name not in actual_args_dict:
                    self.report.append(
                        f"[ERROR] Endpoint '{endpoint_key}' lacks parameter '{req_param.name}'"
                    )
                    continue

                actual_param = actual_args_dict[req_param.name]
                expected_type = self.type_mapping.get(req_param.type, req_param.type)

                if actual_param["python_type"] != expected_type:
                    self.report.append(
                        f"[ERROR] Wrong parameter type for '{req_param.name}' in '{endpoint_key}'. "
                        f"Expected: {expected_type}, Actual: {actual_param['python_type']}"
                    )
