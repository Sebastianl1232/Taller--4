# Árbol sintáctico en ASCII

Este proyecto implementa un parser por descenso recursivo para la gramática:

```
S → id = E
E → E + T | E - T | T
T → T * F | T / F | F
F → (E) | id | num
```

Genera un árbol sintáctico en ASCII con nodos `S`, `E`, `T`, `F` y hojas para tokens (`id`, `num`, `simbolos`).

## Requisitos
- Python 3.8+

## Uso rápido

Interactivo (el script pide la expresión por consola si no pasas `-e`):

```powershell
python "arbol_sintac.py"
```

También puedes pasar la expresión por parámetro:

```powershell
python "arbol_sintac.py" -e "z = a * (b + c) - d"
```

Salida de ejemplo:

```
                                            S
                                            |
                                           ++
                                         id = E
                                            |
                                    +---------+-+
                                  id:z          E
                                                |
                                                +
                                              E - T       
                                                |
                                            +--+------+  
                                            E         T  
                                            |         |  
                                            +         +  
                                            T         F  
                                            |         |  
                                            +         ++ 
                                          T * F      id:d
                                            |
                                        +----+--+
                                        T       F
                                        |       |
                                        +       +
                                        F      (E)        
                                        |       |
                                        ++      +
                                       id:a     E
                                                |
                                                +
                                              E + T       
                                                |
                                              +--+-+       
                                              E    T       
                                              |    |
                                              +    +
                                              T    F
                                              |    |
                                              +    ++
                                              F   id:c
                                              |
                                              ++
                                             id:b
```

Puedes forzar el modo solo expresión `E` (sin asignación) con:

```powershell
python "arbol_sintac.py" -e "a*(b+c)-d" --solo-expresion
```

Si no usas `--solo-expresion`, el script autodetecta: si la cadena contiene `=`, parsea como `S → id = E`; de lo contrario, interpreta como `E`.

## Notas
- La impresión ASCII usa conectores ``|--``, ```--`` y relleno ``|   `` para mostrar la jerarquía.
- La gramática es equivalente a la dada, evitando la recursión por la izquierda en la implementación, pero manteniendo los nodos `E -> E op T` y `T -> T op F` al reconstruir el árbol para asemejar el estilo teórico.

---