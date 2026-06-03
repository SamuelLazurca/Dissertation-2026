import os

from tree_sitter import Language, Parser

from spec_parser import SpecParser

class Field:
    def __init__(self, field_type, name, visibility):
        self.field_type = field_type
        self.name = name
        self.visibility = visibility
        self.has_getter = visibility == "public"

    def __str__(self):
        return f"{self.visibility} {self.field_type} {self.name} (getter={self.has_getter})"

class FunctionParam:
    def __init__(self, param_type: str, param_name: str):
        self.param_type = param_type
        self.param_name = param_name

class SpecBlock:
    def __init__(self, func_name: str, params, specs: list[str]):
        self.func_name = func_name
        self.params = []

        if isinstance(params, str):
            if params.strip():
                param_list = params.split(',')
                for param in param_list:
                    param = param.strip()
                    if ' ' in param:
                        param_type, param_name = param.rsplit(' ', 1)
                        self.params.append(FunctionParam(param_type.strip(), param_name.strip()))
                    else:
                        self.params.append(FunctionParam(param.strip(), ''))
        else:
            self.params = list(params)

        self.specs = specs

class ContractSpec:
    def __init__(self, contract_name: str, blocks: list[SpecBlock], fields: list[Field]):
        self.contract_name = contract_name
        self.specs = blocks
        self.fields = fields

    # to string method for easy printing
    def __str__(self):
        return f"Contract: {self.contract_name}" \
                + "\nFields:\n" + "\n".join([f"  {str(field)}" for field in self.fields]) \
                + "\nSpecs:\n" + "\n".join([f"  Function: {block.func_name}({', '.join([f'{param.param_type} {param.param_name}' for param in block.params])})\n    " + "\n    ".join(block.specs) for block in self.specs])

class SpecExtractor:
    @staticmethod
    def _walk(node):
        yield node
        for child in node.children:
            yield from SpecExtractor._walk(child)

    @staticmethod
    def _text(source_bytes: bytes, node) -> str:
        return source_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")

    @staticmethod
    def _first_child(node, node_type: str):
        for child in node.children:
            if child.type == node_type:
                return child
        return None

    @staticmethod
    def _find_first_desc(node, node_type: str):
        for candidate in SpecExtractor._walk(node):
            if candidate.type == node_type:
                return candidate
        return None

    @staticmethod
    def _find_all_desc(node, node_type: str):
        return [candidate for candidate in SpecExtractor._walk(node) if candidate.type == node_type]

    @staticmethod
    def _load_solidity_language():
        try:
            import tree_sitter_solidity  # type: ignore

            if hasattr(tree_sitter_solidity, "language"):
                lang = tree_sitter_solidity.language()
                if isinstance(lang, Language):
                    return lang
                return Language(lang)

            if hasattr(tree_sitter_solidity, "LANGUAGE"):
                lang = tree_sitter_solidity.LANGUAGE
                if isinstance(lang, Language):
                    return lang
                return Language(lang)
        except ImportError:
            pass

        try:
            from tree_sitter_languages import get_language  # type: ignore

            return get_language("solidity")
        except ImportError as exc:
            raise ImportError(
                "No Solidity grammar found. Install tree-sitter-solidity "
                "or tree-sitter-languages."
            ) from exc

    @staticmethod
    def _build_parser():
        parser = Parser()
        language = SpecExtractor._load_solidity_language()

        if hasattr(parser, "set_language"):
            parser.set_language(language)
        else:
            parser.language = language

        return parser

    @staticmethod
    def _extract_contract_name(contract_node, source_bytes: bytes):
        name_node = SpecExtractor._first_child(contract_node, "identifier")
        if name_node:
            return SpecExtractor._text(source_bytes, name_node).strip()
        return None

    @staticmethod
    def _extract_visibility(var_node, source_bytes: bytes):
        visibility = "internal"
        for node in SpecExtractor._walk(var_node):
            token = SpecExtractor._text(source_bytes, node).strip()
            if token in {"public", "private", "internal"}:
                visibility = token
                break
        return visibility

    @staticmethod
    def _extract_field(var_node, source_bytes: bytes):
        # tree-sitter-solidity exposes fields directly on state_variable_declaration
        # as: type_name visibility identifier ;
        type_node = SpecExtractor._first_child(var_node, "type_name")
        name_node = SpecExtractor._first_child(var_node, "identifier")

        if not name_node:
            return None

        name = SpecExtractor._text(source_bytes, name_node).strip()
        field_type = SpecExtractor._text(source_bytes, type_node).strip() if type_node else ""

        if not field_type:
            return None

        visibility = SpecExtractor._extract_visibility(var_node, source_bytes)
        return Field(field_type, name, visibility)

    @staticmethod
    def _extract_param(param_node, source_bytes: bytes):
        param_text = SpecExtractor._text(source_bytes, param_node).strip()
        if not param_text:
            return None

        type_node = SpecExtractor._first_child(param_node, "type_name")
        name_node = SpecExtractor._first_child(param_node, "identifier")
        if not name_node:
            return FunctionParam(param_text, "")

        param_name = SpecExtractor._text(source_bytes, name_node).strip()
        param_type = SpecExtractor._text(source_bytes, type_node).strip() if type_node else ""

        if not param_type:
            return FunctionParam(param_text, "")

        return FunctionParam(param_type, param_name)

    @staticmethod
    def _extract_functions(contract_node, source_bytes: bytes):
        functions = []

        for node in SpecExtractor._walk(contract_node):
            if node.type != "function_definition":
                continue

            name_node = None
            if hasattr(node, "child_by_field_name"):
                name_node = node.child_by_field_name("name")
            if not name_node:
                name_node = SpecExtractor._first_child(node, "identifier")

            # constructors/fallbacks have no identifier and are ignored
            if not name_node:
                continue

            func_name = SpecExtractor._text(source_bytes, name_node).strip()
            params_node = None
            if hasattr(node, "child_by_field_name"):
                params_node = node.child_by_field_name("parameters")
            if not params_node:
                params_node = SpecExtractor._first_child(node, "parameter_list")

            params = []
            if params_node:
                param_nodes = SpecExtractor._find_all_desc(params_node, "parameter")
            else:
                param_nodes = [child for child in node.children if child.type == "parameter"]

            for param_node in param_nodes:
                param = SpecExtractor._extract_param(param_node, source_bytes)
                if param:
                    params.append(param)

            functions.append(
                {
                    "name": func_name,
                    "params": params,
                    "start": node.start_byte,
                    "end": node.end_byte,
                }
            )

        functions.sort(key=lambda fn: fn["start"])
        return functions

    @staticmethod
    def _extract_spec_comments(contract_node, source_bytes: bytes):
        comments = []

        for node in SpecExtractor._walk(contract_node):
            if node.type not in {"comment", "block_comment"}:
                continue

            text = SpecExtractor._text(source_bytes, node).strip()
            if not text.startswith("/*"):
                continue
            if "@spec" not in text:
                continue

            comments.append(
                {"start": node.start_byte, "end": node.end_byte, "text": text}
            )

        comments.sort(key=lambda comment: comment["end"])
        return comments

    @staticmethod
    def _clean_spec_comment(raw_comment: str):
        lines = raw_comment.splitlines()
        cleaned = []

        for line in lines:
            item = line.strip()
            if item.startswith("/*"):
                item = item[2:].strip()
            if item.endswith("*/"):
                item = item[:-2].strip()
            item = item.lstrip("*").strip()
            cleaned.append(item)

        start_index = None
        for idx, item in enumerate(cleaned):
            if "@spec" in item:
                start_index = idx + 1
                break

        if start_index is None:
            return ""

        body_lines = [line for line in cleaned[start_index:] if line]
        return "\n".join(body_lines)

    @staticmethod
    def _split_statements(spec_body: str):
        statements = []
        current = []
        in_string = False
        escaped = False

        for char in spec_body:
            current.append(char)

            if char == "\\" and in_string and not escaped:
                escaped = True
                continue

            if char == '"' and not escaped:
                in_string = not in_string

            if char == ";" and not in_string:
                statement = "".join(current).strip()
                if statement:
                    statements.append(statement)
                current = []

            escaped = False

        return statements

    @staticmethod
    def _extract_specs(spec_body: str, spec_parser: SpecParser):
        specs = []

        for statement in SpecExtractor._split_statements(spec_body):
            try:
                parsed = spec_parser.parse(statement)
            except Exception:
                continue

            if not parsed:
                continue

            parsed_stmt = parsed[0] if isinstance(parsed, list) else parsed
            stmt_type = type(parsed_stmt).__name__
            if stmt_type in {"Requires", "Ensures", "Invariant"}:
                specs.append(statement)

        return specs

    def extract(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        source_bytes = code.encode("utf-8")

        solidity_parser = SpecExtractor._build_parser()
        tree = solidity_parser.parse(source_bytes)
        root = tree.root_node

        contracts = [
            node
            for node in SpecExtractor._walk(root)
            if node.type in {"contract_definition", "contract_declaration"}
        ]

        if not contracts:
            return ContractSpec(None, [], [])

        contract_node = contracts[0]
        contract_name = SpecExtractor._extract_contract_name(contract_node, source_bytes)

        fields = []
        for var_node in SpecExtractor._find_all_desc(
            contract_node, "state_variable_declaration"
        ):
            field = SpecExtractor._extract_field(var_node, source_bytes)
            if field:
                fields.append(field)

        functions = SpecExtractor._extract_functions(contract_node, source_bytes)
        comments = SpecExtractor._extract_spec_comments(contract_node, source_bytes)

        grammar_path = os.path.join(os.path.dirname(__file__), "grammar.lark")
        spec_parser = SpecParser(grammar_path)

        spec_list = []
        previous_function_end = contract_node.start_byte
        comment_idx = 0

        for func in functions:
            candidates = []
            while comment_idx < len(comments) and comments[comment_idx]["end"] <= func["start"]:
                comment = comments[comment_idx]
                if comment["end"] > previous_function_end:
                    candidates.append(comment)
                comment_idx += 1

            if candidates:
                comment_body = SpecExtractor._clean_spec_comment(candidates[-1]["text"])
                specs = SpecExtractor._extract_specs(comment_body, spec_parser)
                if specs:
                    spec_list.append(SpecBlock(func["name"], func["params"], specs))

            previous_function_end = func["end"]

        return ContractSpec(contract_name, spec_list, fields)

        