# Здесь будет обход AST-дерева

import ast
from typing import Dict, List, Any


class Parser(ast.NodeVisitor):
    def __init__(self):
        super().__init__()
        self.extracted_models: List[Dict[str, Any]] = []
        self.extracted_endpoints: List[Dict[str, Any]] = []

    # --- DATABASE MODELS PARSING ---
    def visit_ClassDef(self, node: ast.ClassDef):
        """This function is called when Parser finds any class in python file"""
        fields = []

        for item in node.body:
            if isinstance(
                item, ast.AnnAssign
            ):  # Searching for variable type annotation (i.e user_id: UUID)
                field_name = item.target.id if hasattr(item.target, "id") else None
                field_type = (
                    item.annotation.id if hasattr(item.annotation, "id") else "Unknown"
                )

                if field_name:
                    fields.append(
                        {
                            "name": field_name,
                            "python_type": field_type,
                            "is_nullable": False,  # TODO: Implement later
                        }
                    )

        self.extracted_models.append({"target_class": node.name, "fields": fields})

        self.generic_visit(node)  # Go further

    # --- ENDPOINTS PARSING ---
    def visit_FunctionDef(self, node: ast.FunctionDef):
        """This function is called when Parser finds any function in python file"""

        docstring = ast.get_docstring(node)
        request_args = []
        for arg in node.args.args:
            arg_name = arg.arg
            arg_type = (
                arg.annotation.id
                if hasattr(arg, "annotation") and hasattr(arg.annotation, "id")
                else "Unknown"
            )

            if arg_name not in ["self", "cls"]:
                request_args.append(
                    {
                        "name": arg_name,
                        "python_type": arg_type,
                        "is_optional": False,  # TODO: Implement later
                    }
                )

        endpoint_path = None
        endpoint_method = None

        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call):
                if isinstance(decorator.func, ast.Attribute):
                    if isinstance(decorator.func.value, ast.Name):
                        base_name = decorator.func.value.id
                        if base_name in ["router", "app"]:
                            endpoint_method = decorator.func.attr.upper()
                            if decorator.args and isinstance(
                                decorator.args[0], ast.Constant
                            ):
                                endpoint_path = decorator.args[0].value

        self.extracted_endpoints.append(
            {
                "target_function": node.name,
                "path": endpoint_path,
                "method": endpoint_method,
                "docstring": docstring or None,
                "request_args": request_args,
                "return_type": "Unknown",  # TODO: Implement later
            }
        )

        self.generic_visit(node)  # Go further


def parse_source_code(source_text: str) -> dict:
    """Entrypoint for Parser"""
    tree = ast.parse(source_text)
    parser = Parser()
    parser.visit(tree)

    return {
        "extracted_models": parser.extracted_models,
        "extracted_endpoints": parser.extracted_endpoints,
    }
