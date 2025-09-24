from __future__ import annotations
import argparse
import re
from dataclasses import dataclass
import shutil
from typing import List, Optional, Tuple

TokenType = str

@dataclass
class Token:
    type: TokenType
    value: str
    pos: int  # índice en la cadena

    def __repr__(self) -> str:
        return f"Token({self.type!r}, {self.value!r}, pos={self.pos})"

# Tipos de token
TT_ID = "ID"
TT_NUM = "NUM"
TT_PLUS = "+"
TT_MINUS = "-"
TT_MUL = "*"
TT_DIV = "/"
TT_LPAREN = "("
TT_RPAREN = ")"
TT_ASSIGN = "="
TT_EOF = "EOF"

_ID_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_NUM_RE = re.compile(r"(?:\d+\.\d+|\d+)")
_WS_RE = re.compile(r"\s+")

class Lexer:
    def __init__(self, text: str) -> None:
        self.text = text
        self.i = 0
        self.n = len(text)

    def _match(self, regex: re.Pattern[str]) -> Optional[str]:
        m = regex.match(self.text, self.i)
        if m:
            s = m.group(0)
            self.i = m.end()
            return s
        return None

    def next_token(self) -> Token:
        # Saltar espacios
        ws = self._match(_WS_RE)
        if ws is not None:
            # consumir todos los espacios consecutivos
            pass

        if self.i >= self.n:
            return Token(TT_EOF, "", self.i)

        ch = self.text[self.i]
        start = self.i

        # Identificador
        s = self._match(_ID_RE)
        if s is not None:
            return Token(TT_ID, s, start)

        # Número (entero o decimal sencillo)
        s = self._match(_NUM_RE)
        if s is not None:
            return Token(TT_NUM, s, start)

        # Símbolos individuales
        self.i += 1
        if ch == '+':
            return Token(TT_PLUS, ch, start)
        if ch == '-':
            return Token(TT_MINUS, ch, start)
        if ch == '*':
            return Token(TT_MUL, ch, start)
        if ch == '/':
            return Token(TT_DIV, ch, start)
        if ch == '(':
            return Token(TT_LPAREN, ch, start)
        if ch == ')':
            return Token(TT_RPAREN, ch, start)
        if ch == '=':
            return Token(TT_ASSIGN, ch, start)

        raise SyntaxError(f"Carácter inesperado {ch!r} en posición {start}")

    def tokenize(self) -> List[Token]:
        tokens: List[Token] = []
        t = self.next_token()
        while t.type != TT_EOF:
            tokens.append(t)
            t = self.next_token()
        tokens.append(t)  # EOF
        return tokens

# ---------------------------
# ÁRBOL SINTÁCTICO
# ---------------------------

@dataclass
class Node:
    label: str
    value: Optional[str] = None
    children: List['Node'] = None

    def __post_init__(self) -> None:
        if self.children is None:
            self.children = []

    def add(self, child: 'Node') -> 'Node':
        self.children.append(child)
        return self

    def pretty_left(self, charset: str = 'ascii') -> str:
        lines: List[str] = []
        # Elegir caracteres
        if charset == 'unicode':
            branch_mid, branch_last, pipe, space = '├── ', '└── ', '│   ', '    '
        else:
            branch_mid, branch_last, pipe, space = '|-- ', '`-- ', '|   ', '    '
        self._pretty_left(lines, prefix="", is_last=True, chars=(branch_mid, branch_last, pipe, space))
        return "\n".join(lines)

    def _pretty_left(self, out: List[str], prefix: str, is_last: bool, chars: Tuple[str, str, str, str]) -> None:
        branch_mid, branch_last, pipe, space = chars
        connector = branch_last if is_last else branch_mid
        label = self.label if self.value is None else f"{self.label}:{self.value}"
        out.append(prefix + connector + label)
        if self.children:
            next_prefix = prefix + (space if is_last else pipe)
            for i, c in enumerate(self.children):
                c._pretty_left(out, next_prefix, i == len(self.children) - 1, chars)

    # --- Representación centrada en ASCII ---
    def pretty_centered(self) -> str:
        lines, _, _ = self._render_centered()
        return "\n".join(lines)

    def _render_centered(self) -> Tuple[List[str], int, int]:
        """
        Retorna (líneas, ancho, centro) de este subárbol.
        - líneas: lista de strings
        - ancho: caracteres de ancho total del bloque
        - centro: índice (0-based) del centro del nodo raíz dentro del bloque
        """
        label = self.label if self.value is None else f"{self.label}:{self.value}"
        label_len = len(label)

        if not self.children:
            return [label], label_len, label_len // 2

        # Renderizar hijos
        child_blocks: List[Tuple[List[str], int, int]] = [child._render_centered() for child in self.children]
        child_widths = [w for (_, w, __) in child_blocks]
        child_centers = [c for (_, __, c) in child_blocks]
        child_heights = [len(lines) for (lines, _, __) in child_blocks]
        max_h = max(child_heights)

        # Normalizar alturas (rellenar con espacios)
        norm_blocks: List[Tuple[List[str], int, int]] = []
        for (lines, w, c), h in zip(child_blocks, child_heights):
            if h < max_h:
                lines = lines + [" " * w] * (max_h - h)
            norm_blocks.append((lines, w, c))

        # Construir la primera fila de hijos (juntos con un espacio entre bloques)
        gap = 1
        width_children = sum(w for (_, w, __) in norm_blocks) + gap * (len(norm_blocks) - 1)

        # Determinar desplazamientos x de cada bloque hijo
        offsets: List[int] = []
        x = 0
        for (_, w, __) in norm_blocks:
            offsets.append(x)
            x += w + gap
        # Posiciones de centros de hijos en el bloque de hijos
        child_centers_abs = [off + c for off, (_, __, c) in zip(offsets, norm_blocks)]

        # Ancho final será al menos el mayor entre etiqueta y hijos
        width = max(label_len, width_children)

        # Si etiqueta es más ancha, centrar la línea de hijos dentro de ese ancho
        pad_left_children = 0
        if width_children < width:
            pad_left_children = (width - width_children) // 2
        # Si hijos son más anchos, centrar la etiqueta
        pad_left_label = 0
        if label_len < width:
            pad_left_label = (width - label_len) // 2

        # Centro del padre en el bloque
        parent_center = pad_left_label + (label_len // 2)
        # Actualizar centros absolutos de hijos con padding izquierdo de hijos
        child_centers_abs = [pad_left_children + c for c in child_centers_abs]

        # Línea 1: etiqueta centrada
        line_label = " " * pad_left_label + label + " " * (width - pad_left_label - label_len)

        # Línea 2: barra vertical desde el padre
        line_parent = [" "] * width
        line_parent[parent_center] = "|"
        line_parent = "".join(line_parent)

        # Línea 3: conectores horizontales a los hijos
        line_conn = [" "] * width
        if child_centers_abs:
            min_c = min(child_centers_abs)
            max_c = max(child_centers_abs)
            # trazo horizontal
            for i in range(min_c, max_c + 1):
                line_conn[i] = "-"
            # poner cruces en cada hijo
            for c in child_centers_abs:
                line_conn[c] = "+"
            # unir con el centro del padre
            line_conn[parent_center] = "+"
        line_conn = "".join(line_conn)

        # Cuerpo: concatenación horizontal de líneas de hijos con gaps y padding izquierdo
        child_lines: List[str] = []
        for row in range(max_h):
            row_str_parts = []
            for idx, (lines, w, __) in enumerate(norm_blocks):
                row_str_parts.append(lines[row])
                if idx < len(norm_blocks) - 1:
                    row_str_parts.append(" " * gap)
            row_join = "".join(row_str_parts)
            child_lines.append(" " * pad_left_children + row_join + " " * (width - pad_left_children - len(row_join)))

        lines = [line_label, line_parent, line_conn] + child_lines
        return lines, width, parent_center

# ---------------------------
# PARSER (descenso recursivo con precedencia)
# ---------------------------

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    # Utilidades
    def _peek(self) -> Token:
        return self.tokens[self.pos]

    def _eat(self, expected: TokenType) -> Token:
        tok = self._peek()
        if tok.type == expected:
            self.pos += 1
            return tok
        raise SyntaxError(
            f"Se esperaba token {expected!r} pero se encontró {tok.type!r} en pos {tok.pos}"
        )

    # Gramática
    # S -> id = E
    def parse_S(self) -> Node:
        root = Node('S')
        id_tok = self._eat(TT_ID)
        self._eat(TT_ASSIGN)
        e_node = self.parse_E()
        # Nodo de producción compacto: "id = E"
        prod = Node('id = E')
        prod.add(Node('id', id_tok.value))
        prod.add(e_node)
        root.add(prod)
        return root

    # E -> E + T | E - T | T
    # Implementación no recursiva izquierda: E := T ((+|-) T)*
    def parse_E(self) -> Node:
        # Primero T
        t_node = self.parse_T()
        e_left = Node('E').add(t_node)  # base: E -> T
        # Cadenas de + o -
        while self._peek().type in (TT_PLUS, TT_MINUS):
            op = self._peek().type
            self._eat(op)
            t_right = self.parse_T()
            # Nodo de producción compacto: "E + T" o "E - T"
            new_e = Node('E')
            prod = Node(f"E {op} T")
            prod.add(e_left)
            prod.add(t_right)
            new_e.add(prod)
            e_left = new_e
        return e_left

    # T -> T * F | T / F | F
    # Implementación: T := F ((*|/) F)*
    def parse_T(self) -> Node:
        f_node = self.parse_F()
        t_left = Node('T').add(f_node)  # base: T -> F
        while self._peek().type in (TT_MUL, TT_DIV):
            op = self._peek().type
            self._eat(op)
            f_right = self.parse_F()
            # Nodo compacto: "T * F" o "T / F"
            new_t = Node('T')
            prod = Node(f"T {op} F")
            prod.add(t_left)
            prod.add(f_right)
            new_t.add(prod)
            t_left = new_t
        return t_left

    # F -> (E) | id | num
    def parse_F(self) -> Node:
        tok = self._peek()
        if tok.type == TT_LPAREN:
            self._eat(TT_LPAREN)
            e = self.parse_E()
            self._eat(TT_RPAREN)
            # Nodo compacto: "(E)"
            prod = Node('(E)')
            prod.add(e)
            return Node('F').add(prod)
        if tok.type == TT_ID:
            id_tok = self._eat(TT_ID)
            return Node('F').add(Node('id', id_tok.value))
        if tok.type == TT_NUM:
            num_tok = self._eat(TT_NUM)
            return Node('F').add(Node('num', num_tok.value))
        raise SyntaxError(f"Se esperaba '(', id o num en pos {tok.pos}, se encontró {tok.type}")

# ---------------------------
# CLI y utilidades
# ---------------------------

def parse_expression(text: str, assignment_required: bool = True) -> Node:
    lexer = Lexer(text)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    if assignment_required:
        root = parser.parse_S()
    else:
        root = parser.parse_E()
    # Validar EOF consumido
    if parser._peek().type != TT_EOF:
        extra = parser._peek()
        raise SyntaxError(f"Entrada no consumida a partir de pos {extra.pos}: {extra.value!r}")
    return root


def main() -> None:
    ap = argparse.ArgumentParser(description="Parser de expresiones y generador de árbol sintáctico ASCII")
    ap.add_argument('-e', '--expr', help='Expresión a parsear. Si se omite, se pedirá por consola.')
    ap.add_argument('--solo-expresion', action='store_true', help='Parsear como E (sin asignación S→id=E)')
    ap.add_argument('--layout', choices=['centered', 'left'], default='centered', help='Estilo de impresión: centered (por defecto) o left')
    ap.add_argument('--charset', choices=['ascii', 'unicode'], default='unicode', help='Caracteres para ramas: unicode (por defecto) o ascii (solo layout left)')
    ap.add_argument('--align', choices=['left', 'center'], default='center', help='Alinear el bloque completo del árbol en la terminal')
    args = ap.parse_args()

    # Si no se pasa -e, pedirla por consola
    expr = args.expr
    if not expr:
        try:
            expr = input("Ingresa la expresión (por ejemplo: z = a * (b + c) - d): ").strip()
        except EOFError:
            expr = ""
    if not expr:
        print("No se proporcionó ninguna expresión.")
        return
    try:
        # Modo de parseo: si se pasa --solo-expresion, forzar E.
        # Si no, autodetectar: si contiene '=', parsear S; en caso contrario, E.
        if args.solo_expresion:
            assignment_required = False
        else:
            assignment_required = ('=' in expr)
        tree = parse_expression(expr, assignment_required=assignment_required)

        # Generar según layout
        if args.layout == 'centered':
            output = tree.pretty_centered()
        else:
            output = tree.pretty_left(charset=args.charset)

        # Alinear bloque si se solicita
        if args.align == 'center':
            cols = shutil.get_terminal_size((80, 20)).columns
            lines = output.splitlines()
            max_len = max((len(line) for line in lines), default=0)
            pad = max(0, (cols - max_len) // 2)
            if pad:
                output = "\n".join((' ' * pad) + line for line in lines)

        print(output)
    except SyntaxError as e:
        print(f"Error sintáctico: {e}")


if __name__ == '__main__':
    main()
