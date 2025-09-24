# Parte 3: Evaluación y Discusión

## 1. ¿Por qué son importantes las gramáticas libres de contexto (GLC) en un compilador?
Resumen breve:
- Describen formalmente la estructura del lenguaje (bloques, expresiones, sentencias) de forma jerárquica.
- Permiten construir parsers eficientes (LL, LR, LALR) con detección temprana de errores sintácticos.
- Separan la sintaxis de la semántica, facilitando un diseño modular del compilador.
- Reducen ambigüedades al controlar precedencia y asociatividad de operadores.
- Sirven como contrato público: distintas herramientas (compiladores, analizadores, IDEs) pueden interoperar si comparten la misma gramática.

Idea clave: Sin una GLC bien definida, el análisis sintáctico sería ad-hoc, frágil y difícil de mantener.

## 2. ¿Cómo ayuda un árbol sintáctico (AST / parse tree)?
El árbol sintáctico convierte la secuencia lineal de tokens en una estructura que el compilador puede recorrer. Aporta:
- Organización: agrupa subexpresiones y sentencias según la gramática.
- Base para análisis semántico: tipos, alcance de variables, uso correcto de identificadores.
- Punto de partida para optimizaciones (propagación de constantes, eliminación de código muerto, simplificación de expresiones).
- Referencias precisas a posiciones del código para mensajes de error claros.
- Facilita la generación de código o transformación a una representación intermedia (IR).

Distinción mínima:
- Parse Tree (árbol concreto): refleja todas las reglas de la gramática.
- AST (árbol abstracto): elimina detalles sintácticos irrelevantes (paréntesis redundantes, palabras clave estructurales) y conserva solo lo semántico.

Ejemplo rápido (expresión `3 + 4 * 2`):

---
